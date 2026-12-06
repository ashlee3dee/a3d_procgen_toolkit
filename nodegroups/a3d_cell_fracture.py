from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


def note(value, label):
    value.node.label = label
    return value


def plane_axes(normal):
    reference = (normal.z.abs() < 0.9).switch.vector(
        (0.0, 1.0, 0.0), (0.0, 0.0, 1.0))
    u = reference.cross(normal).normalize()
    return u, normal.cross(u).normalize()


def box(center, u, v, w, size_u, size_v, size_w):
    position = g.Position().o.position
    return g.SetPosition(geometry=g.Cube(), position=(
        center + u * (position.x * size_u) + v * (position.y * size_v)
        + w * (position.z * size_w)))


def mesh_and_sites(geometry):
    components = g.SeparateComponents(geometry=g.RealizeInstances(geometry=geometry))
    return g.JoinGeometry(geometry=(
        g.MeshToPoints(mesh=components.o.mesh), components.o.point_cloud,
        g.CurveToPoints(curve=components.o.curve, mode="EVALUATED")))


class A3DCellFracture(CustomGeometryGroup):
    _name = "A3D_Cell Fracture"
    _color_tag = "GEOMETRY"
    _tree_properties = {"description": "Cuts a closed manifold mesh into explicit Voronoi cells defined by supplied sites. Preserves the source exterior without voxel remeshing. Sites can be point clouds, mesh vertices or evaluated curves, including realized instances. Duplicate sites are merged. Empty sites return no pieces. Cost grows quadratically with site count; start with tens of sites.", "default_group_node_width": 240, "node_tool_idname": "geometry.a3d_cell_fracture", "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        mesh = tree.inputs.geometry("Mesh", description="Closed manifold mesh to fracture; instances are realized. Surface attributes are preserved by mesh booleans")
        sites = tree.inputs.geometry("Points", description="Cell sites from point clouds, mesh vertices or evaluated curve points. Resample drawn strokes upstream to control density. Instances are realized")
        gap = tree.inputs.float("Gap", 0.0, min_value=0.0, subtype="DISTANCE", force_non_field=True, description="Distance removed between adjacent cells, measured perpendicular to each bisector")
        tolerance = tree.inputs.float("Merge Distance", 0.00001, min_value=0.0000001, subtype="DISTANCE", force_non_field=True, description="Merge sites closer than this distance; Source Index refers to the resulting merged site order")
        out = tree.outputs.geometry("Instances", description="One instance per nonempty seed cell, possibly containing disconnected mesh islands. Origins remain in source coordinates")
        piece_id = tree.outputs.integer("Piece ID", description="Unique cell ID on the instance domain; equal to Source Index. IDs can have gaps when cells miss the source")
        source_id = tree.outputs.integer("Source Index", description="Merged site index on the instance domain and on faces after realizing instances")
        interior = tree.outputs.boolean("Interior", description="Face selection for newly cut interior surfaces; evaluate after Realize Instances")

        with g.Frame("1. Prepare source mesh and unique cell sites"):
            source = g.StoreNamedAttribute.face.boolean(
                geometry=g.RealizeInstances(geometry=mesh),
                name=".a3d_fracture_interior", value=False)
            points = g.MergeByDistance(geometry=g.PointsToVertices(
                points=mesh_and_sites(sites)), distance=tolerance)
            count = g.DomainSize(geometry=points).o.point_count
            bounds = g.BoundingBox(geometry=g.JoinGeometry(geometry=(source, points)))
            # Four diagonals cover every source point from every bisector.
            reach = (bounds.o.max - bounds.o.min).length().max(0.0001) * 4.0
            source_bounds = g.BoundingBox(geometry=source)
            padded_size = source_bounds.o.max - source_bounds.o.min + g.CombineXYZ(
                x=reach * 0.01, y=reach * 0.01, z=reach * 0.01).o.vector
            initial_cell = g.SetPosition(geometry=g.Cube(size=padded_size),
                offset=(source_bounds.o.min + source_bounds.o.max) * 0.5)
            initial_cell = g.StoreNamedAttribute.face.boolean(geometry=initial_cell,
                name=".a3d_fracture_interior", value=True)
            cells = g.ForEachGeometryElementZone(geometry=points, domain="POINT")
            site = cells.items.vector(g.Position(), "Cell Site")

        with g.Frame("2. Clip each cell against every competing site"):
            repeat = g.RepeatZone(count)
            cell = repeat.items.geometry(initial_cell, "Cell")
            with g.Frame("Bisector: keep positions nearer the current site"):
                other = g.SampleIndex.point.vector(points, g.Position(), repeat.iteration).o.value
                delta = other - site.output
                normal = delta.normalize()
                midpoint = (other + site.output) * 0.5 - normal * (gap * 0.5)
                u, v = plane_axes(normal)
                cutter = box(midpoint - normal * (reach * 0.5),
                             u, v, normal, reach * 2.0, reach * 2.0, reach)
                marked = g.StoreNamedAttribute.face.boolean(
                    geometry=cutter, name=".a3d_fracture_interior", value=True)
            with g.Frame("Skip self; intersect with the inward half-space"):
                clipped = note(g.MeshBoolean.intersect(
                    (cell.current, marked), solver="EXACT"), "Keep Nearer Half")
                valid = (repeat.iteration != cells.index) & (delta.length() > 0.0)
                valid.switch.geometry(cell.current, clipped) >> cell.next

        with g.Frame("3. Intersect source once with each convex cell"):
            # Repeated clipping touches convex cells only. Nonconvex source
            # geometry participates in one final boolean per cell.
            cut_cell = cells.generated_items.geometry(note(g.MeshBoolean.intersect(
                (source, cell.result), solver="EXACT"), "Cut Source with Cell"), "Cell Mesh")
            ids = cells.generated_items.integer(cells.index, "Source Index", domain="FACE")

        with g.Frame("4. Capture interior faces and instance each cell"):
            capture = g.CaptureAttribute.face(geometry=cut_cell.output)
            cut = capture.items.boolean(g.NamedAttribute.boolean(
                ".a3d_fracture_interior").o.attribute, "Interior")
            clean = g.RemoveNamedAttribute(geometry=capture.o.geometry,
                                          name=".a3d_fracture_interior")
            pieces = g.SplitToInstances.face(geometry=clean, group_id=ids.output)
            pieces.o.instances >> out
            pieces.o.group_id >> piece_id
            pieces.o.group_id >> source_id
            cut.output >> interior
