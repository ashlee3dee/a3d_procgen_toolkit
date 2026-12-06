from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from .a3d_collect_planar_outlines import A3DCollectPlanarOutlines
from .a3d_cell_fracture import A3DCellFracture, mesh_and_sites, note


class A3D2DCellFracture(CustomGeometryGroup):
    _name = "A3D_2D Cell Fracture"
    _color_tag = "GEOMETRY"
    _tree_properties = {
        "description": "Fractures a closed XY boundary into point-defined Voronoi cells. Concave outlines, disconnected outlines and holes use even-odd filling, independent of winding. Reuses Cell Fracture on an internal normalized prism and returns curves and filled faces at Z = 0. Z and input attributes are discarded. Each merged site has one Cell ID even when its clipped region is disconnected. Empty sites return empty geometry. Cost grows quadratically with site count; start with tens of sites. Features below roughly 1e-7 of the boundary span may collapse.",
        "default_group_node_width": 240,
    }

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        boundary = tree.inputs.geometry("Boundary", description="Closed curves or mesh boundary edges. Instances are realized and smooth curves evaluated. XY is used; Z and attributes are discarded. Nested loops form holes by even-odd filling; overlapping loops cancel")
        sites = tree.inputs.geometry("Points", description="Voronoi sites from point clouds, mesh vertices or evaluated curves, including instances. Z is ignored before merging. Outside sites are allowed; resample strokes upstream to control site spacing")
        gap = tree.inputs.float("Gap", 0.0, min_value=0.0, subtype="DISTANCE", force_non_field=True, description="Distance removed between neighboring cells, measured perpendicular to the bisector. Does not inset the input boundary")
        merge_distance = tree.inputs.float("Merge Distance", 0.00001, min_value=0.0, subtype="DISTANCE", force_non_field=True, description="Merge sites within this XY distance. Cell ID refers to merged site order; sites differing only in Z are duplicates")
        curves = tree.outputs.geometry("Curves", description="Closed polygon boundaries at Z = 0. Holes remain separate loops; fill all loops sharing a Cell ID together to retain holes. Winding is not guaranteed")
        faces = tree.outputs.geometry("Faces", description="Filled cell mesh at Z = 0 with upward normals. Concavities and holes follow Boundary. Adjacent cells retain separate vertices even when Gap is zero")
        cell_id = tree.outputs.integer("Cell ID", description="Merged site index on Faces and Curves, including their points. IDs may have gaps when sites produce no region; disconnected regions of the same site share the ID")

        with g.Frame("1. Collect evaluated outlines and flatten point sites"):
            outlines = A3DCollectPlanarOutlines(Geometry=boundary,
                **{"Polygonize Curves": True}).o.curves
            points = mesh_and_sites(sites)
            p = g.Position().o.position
            flat_points = g.SetPosition(geometry=points,
                position=g.CombineXYZ(x=p.x, y=p.y))

        with g.Frame("2. Normalize XY using the boundary bounds"):
            bounds = g.BoundingBox(geometry=outlines)
            origin = (bounds.o.min + bounds.o.max) * 0.5
            span = bounds.o.max - bounds.o.min
            scale = span.x.max(span.y).max(0.0000001)
            normalized_boundary = g.SetPosition(geometry=outlines,
                position=(g.Position().o.position - origin) / scale)
            normalized_points = g.SetPosition(geometry=flat_points,
                position=(g.Position().o.position - origin) / scale)

        with g.Frame("3. Build closed prism; even-odd fill retains holes"):
            floor = g.FlipFaces(mesh=g.FillCurve(curve=normalized_boundary),
                selection=g.Normal().o.normal.z < 0.0)
            has_fill = note(g.DomainSize(geometry=floor).o.face_count > 0,
                            "Boundary Has Filled Area?")
            sides_and_top = g.ExtrudeMesh(mesh=floor,
                offset=(0.0, 0.0, 1.0), individual=False)
            solid = g.MergeByDistance(geometry=g.JoinGeometry(geometry=(
                sides_and_top, g.FlipFaces(mesh=floor))), distance=0.0000001)

        with g.Frame("4. Reuse Cell Fracture with coplanar point sites"):
            fractured = A3DCellFracture(Mesh=solid, Points=normalized_points,
                Gap=gap.max(0.0) / scale,
                **{"Merge Distance": merge_distance.max(0.0) / scale})
            captured = g.CaptureAttribute.instance(geometry=fractured.o.instances)
            ids = captured.items.integer(fractured.o.source_index, "Cell ID")
            realized = g.RealizeInstances(geometry=captured.o.geometry)

        with g.Frame("5. Extract top faces and restore original XY size"):
            top = g.DeleteGeometry.face(geometry=has_fill.switch.geometry(true=realized),
                selection=note(g.Normal().o.normal.z < 0.5, "Not a Top Face?"))
            p = g.Position().o.position
            restored = g.SetPosition(geometry=top,
                position=g.CombineXYZ(x=p.x * scale + origin.x,
                                      y=p.y * scale + origin.y))
            # Point-domain capture survives Mesh to Curve, including hole loops.
            capture_points = g.CaptureAttribute.point(geometry=restored)
            public_ids = capture_points.items.integer(ids.output, "Cell ID")
            capture_points.o.geometry >> faces
            g.MeshToCurve(mesh=capture_points.o.geometry,
                selection=g.EdgeNeighbors().o.face_count == 1) >> curves
            public_ids.output >> cell_id
