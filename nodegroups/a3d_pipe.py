import math
from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup

# Resampled points this close to an input control point count as the input's joints.
JOINT_TOLERANCE = 1e-5
# Corners turning less than this stay unfilleted (straight runs, samples of smooth curves).
MIN_FILLET_TURN = math.radians(0.5)
# Inner walls never shrink below this fraction of the outer radius.
MIN_INNER_RATIO = 0.01
# Profile and path factors below this are the start of a seam.
SEAM_EPSILON = 1e-6
# Relative float tolerances for coplanar sheets and tiny boolean fragments.
SHEET_VOLUME_EPSILON = 1e-6
FRAGMENT_VOLUME_EPSILON = 1e-8
# Collapse only Boolean edges below this fraction of the smallest pipe radius.
JUNCTION_WELD_RATIO = 1e-5

# Helper attributes; all are removed by the "_pipe_*" wildcard at the end.
JOINT = "_pipe_joint"
SMOOTH = "_pipe_smooth"
CORNER = "_pipe_corner"
END = "_pipe_end"
CAP = "_pipe_cap"
FREE_END = "_pipe_free_end"
RATIO = "_pipe_inner_ratio"
V = "_pipe_v"
LENGTH = "_pipe_length"
LAST = "_pipe_last"
CENTER = "_pipe_center"
RADIUS = "_pipe_radius"
U = "_pipe_u"
PROFILE = "_pipe_profile"
PROFILE_LAST = "_pipe_profile_last"
CAP_FACE = "_pipe_cap_face"
INNER = "_pipe_inner"
COLLAR = "_pipe_collar"
COLLAR_ID = "_pipe_collar_id"
UV = "_pipe_uv"
SPOT = "_pipe_spot"
SITE_S = "_pipe_site_s"
SITE_CURVE = "_pipe_site_curve"
RUN_S = "_pipe_run_s"
RUN_LENGTH = "_pipe_run_length"
RUN_PIECES = "_pipe_run_pieces"
SURFACE_NORMAL = "_pipe_surface_normal"
RUN = "_pipe_run"


def note(value, label):
    value.node.label = label
    return value


def attr_f(name):
    return g.NamedAttribute.float(name).o.attribute


def attr_i(name):
    return g.NamedAttribute.integer(name).o.attribute


def attr_b(name):
    return g.NamedAttribute.boolean(name).o.attribute


def attr_v(name):
    return g.NamedAttribute.vector(name).o.attribute


def same_corner_as(offset):
    """Is the neighbouring point a copy of the same input corner (one fillet arc)?"""
    neighbour = g.OffsetPointInCurve(offset=offset)
    same = g.Compare.integer.equal(attr_i(CORNER).point.at(neighbour.o.point_index), attr_i(CORNER)).o.result
    return note(neighbour.o.is_valid_offset & same, "Same Arc?")


def turns_sharply():
    previous = g.OffsetPointInCurve(offset=-1)
    following = g.OffsetPointInCurve(offset=1)
    incoming = g.Position().o.position - g.Position().o.position.point.at(previous.o.point_index)
    outgoing = g.Position().o.position.point.at(following.o.point_index) - g.Position().o.position
    bend = incoming.normalize().dot(outgoing.normalize()) < math.cos(MIN_FILLET_TURN)
    return note(previous.o.is_valid_offset & following.o.is_valid_offset & bend, "Corner?")


def open_start():
    return note(~g.IsSplineCyclic().o.cyclic & g.EndpointSelection(start_size=1, end_size=0).o.selection, "Open Start?")


def open_end():
    return note(~g.IsSplineCyclic().o.cyclic & g.EndpointSelection(start_size=0, end_size=1).o.selection, "Open End?")


def store_end_flags(curve, capped):
    """END: +1 at open starts, -1 at open ends. CAP: 1 where that end keeps its cap."""
    with g.Frame("Signed end flag; caps average to +-1, walls never do"):
        end_sign = open_start().switch.float(0.0, 1.0) - open_end().switch.float(0.0, 1.0)
        return (
            curve
            >> g.StoreNamedAttribute.point.float(name=END, value=end_sign)
            >> g.StoreNamedAttribute.point.float(name=CAP, value=((open_start() | open_end()) & capped).switch.float(0.0, 1.0))
        )


def store_mapping(curve):
    """Path data the UV map needs, copied onto every ring vertex by Curve to Mesh."""
    with g.Frame("Per-ring UV data: V, length, seam ring, centre, radius"):
        last_of_loop = g.IsSplineCyclic().o.cyclic & g.EndpointSelection(start_size=0, end_size=1).o.selection
        return (
            curve
            >> g.StoreNamedAttribute.spline.integer(name=RUN, value=g.Index())
            >> g.StoreNamedAttribute.point.float(name=V, value=g.SplineParameter().o.factor)
            >> g.StoreNamedAttribute.point.float(name=LENGTH, value=g.SplineLength().o.length)
            >> g.StoreNamedAttribute.point.float(name=LAST, value=note(last_of_loop, "Seam Ring?").switch.float(0.0, 1.0))
            >> g.StoreNamedAttribute.point.vector(name=CENTER, value=g.Position())
            >> g.StoreNamedAttribute.point.float(name=RADIUS, value=g.Radius())
        )


def is_cap_face():
    return note(attr_f(END).face.evaluate().abs() > 0.75, "Cap Face?")


def mesh_tube(curve, profile, hollow):
    """Walls and caps around curves carrying radius, RATIO, END, CAP and mapping data."""
    with g.Frame("Outer wall, every open end capped"):
        outer = g.CurveToMesh(curve=curve, profile_curve=profile, scale=g.Radius(), fill_caps=True)
    with g.Frame("Drop caps on ends that meet another pipe"):
        tube = g.DeleteGeometry.only_faces(outer, selection=is_cap_face() & (attr_f(CAP) < 0.5), domain="FACE")
    with g.Frame("Hollow: inset each cap into a ring, inner edge = inner radius"):
        rings = g.ExtrudeMesh.faces(tube, selection=is_cap_face() & hollow, offset_scale=0.0, individual=True)
        tube = (
            rings
            >> g.ScaleElements.face(selection=rings.o.top, scale=note(attr_f(RATIO), "Inner / Outer"))
            >> g.DeleteGeometry.only_faces(selection=rings.o.top, domain="FACE")
        )
    with g.Frame("Inner wall: same rings at the inner radius, facing inwards"):
        inner = (
            g.CurveToMesh(curve=curve, profile_curve=profile, scale=g.Radius().o.radius * attr_f(RATIO))
            >> g.FlipFaces()
            >> g.StoreNamedAttribute.face.boolean(name=INNER, value=True)
        )
    return (
        g.JoinGeometry(geometry=(tube, g.Switch.geometry(hollow, None, inner)))
        >> g.StoreNamedAttribute.face.float(name=CAP_FACE, value=is_cap_face().switch.float(0.0, 1.0))
    )


def closed_seam(value_name, last_name):
    """Corners at factor 0 in the face that wraps back to the start use 1 instead."""
    wraps = (attr_f(value_name) < SEAM_EPSILON) & (attr_f(last_name).face.evaluate() > 0.25)
    return note(wraps, "Seam Corner?").switch.float(attr_f(value_name), 1.0)


def store_uv(geometry, length_mode):
    with g.Frame("Walls: U around, V along; caps: planar"):
        wall_factor = g.CombineXYZ(x=closed_seam(U, PROFILE_LAST), y=closed_seam(V, LAST)).o.vector
        wall_length = g.CombineXYZ(
            x=closed_seam(U, PROFILE_LAST) * math.tau * attr_f(RADIUS),
            y=closed_seam(V, LAST) * attr_f(LENGTH),
        ).o.vector
        across = attr_v(PROFILE) * (g.Position().o.position - attr_v(CENTER)).length()
        cap_factor = across * (0.5 / attr_f(RADIUS)) + g.CombineXYZ(x=0.5, y=0.5).o.vector
        uv = (attr_f(CAP_FACE) > 0.5).switch.vector(
            length_mode.switch.vector(wall_factor, wall_length),
            length_mode.switch.vector(cap_factor, across),
        )
        return geometry >> g.StoreNamedAttribute.corner.vector_2d(name=UV, value=uv)


def store_surface_normals(geometry, reverse=False):
    """Keep the uncut sweep's split normals, including bends and tapered walls."""
    with g.Frame("Preserve sweep normals before cuts change face weights"):
        cap_share = attr_f(CAP_FACE).edge.evaluate()
        cap_edge = (cap_share > 0.25) & (cap_share < 0.75)
        smooth = (
            geometry
            >> g.SetShadeSmooth.face(shade_smooth=True)
            >> g.SetShadeSmooth.edge(selection=cap_edge, shade_smooth=False)
        )
        normal = g.Normal().o.normal
        if reverse:
            normal = -normal
        return smooth >> g.StoreNamedAttribute.corner.vector(name=SURFACE_NORMAL, value=normal)


def weld_boolean_slivers(geometry):
    """Only collapse connected, numerically short edges; never bridge gaps."""
    with g.Frame("Collapse numerical slivers relative to the pipe radius"):
        minimum_radius = g.AttributeStatistic.face.float(
            geometry, attribute=attr_f(RADIUS)).o.min
        cleaned = g.MergeByDistance(
            geometry, mode="Connected", distance=minimum_radius * JUNCTION_WELD_RATIO)
    with g.Frame("Keep original topology if a collapse opens the shell"):
        bad_edges = g.AttributeStatistic.edge.float(
            cleaned, attribute=(g.EdgeNeighbors().o.face_count != 2).switch.float(0.0, 1.0)).o.sum
        nonempty = g.DomainSize(geometry=cleaned).o.face_count > 0
        return g.Switch.geometry((bad_edges == 0.0) & nonempty, geometry, cleaned)


def junction_body(path, profile, hollow, length_mode, fill_caps):
    """Closed outside union minus closed bore union opens every intersection."""
    with g.Frame("Union closed outer pipes; retain source face UVs"):
        outer = g.CurveToMesh(curve=path, profile_curve=profile, scale=g.Radius(), fill_caps=True)
        outer = outer >> g.StoreNamedAttribute.face.float(name=CAP_FACE, value=is_cap_face().switch.float(0.0, 1.0))
        outer = store_uv(outer, length_mode)
        outer = store_surface_normals(outer)
        outer = outer >> g.StoreNamedAttribute.face.integer(name=RUN, value=attr_i(RUN))
        outer = outer >> g.StoreNamedAttribute.face.float(name=RADIUS, value=attr_f(RADIUS))
        outer = outer >> g.StoreNamedAttribute.face.float(
            name=CAP_FACE, value=(is_cap_face() & (attr_f(FREE_END).face.evaluate() > 0.75)).switch.float(0.0, 1.0))
        outer_parts = g.SplitToInstances.face(outer, group_id=g.MeshIsland().o.island_index.face.evaluate())
        fused = note(g.MeshBoolean.union((outer_parts,), solver="MANIFOLD"), "Union Junction Outside")
    with g.Frame("Union bores first so no branch blocks another"):
        bore = g.CurveToMesh(
            curve=path, profile_curve=profile, scale=g.Radius().o.radius * attr_f(RATIO), fill_caps=True)
        bore = (
            bore
            >> g.StoreNamedAttribute.face.float(name=CAP_FACE, value=is_cap_face().switch.float(0.0, 1.0))
            >> g.StoreNamedAttribute.face.boolean(name=INNER, value=True)
        )
        bore = store_uv(bore, length_mode)
        bore = store_surface_normals(bore, reverse=True)
        bore = bore >> g.StoreNamedAttribute.face.integer(name=RUN, value=attr_i(RUN))
        bore = bore >> g.StoreNamedAttribute.face.float(name=RADIUS, value=attr_f(RADIUS))
        bore = bore >> g.StoreNamedAttribute.face.float(
            name=CAP_FACE, value=(is_cap_face() & (attr_f(FREE_END).face.evaluate() > 0.75)).switch.float(0.0, 1.0))
        bore_parts = g.SplitToInstances.face(bore, group_id=g.MeshIsland().o.island_index.face.evaluate())
        bores = note(g.MeshBoolean.union((bore_parts,), solver="MANIFOLD"), "Union Junction Bores")
    with g.Frame("Subtract combined bores; subtraction flips inner normals"):
        # Manifold subtraction avoids Exact's failures on matching end-cap planes.
        drilled = note(g.MeshBoolean.difference(fused, (bores,), solver="MANIFOLD"), "Open Junction Interior")
        shell = g.Switch.geometry(hollow, fused, drilled)
        shell = weld_boolean_slivers(shell)
    with g.Frame("Remove zero-volume sheets left by coplanar end caps"):
        island = g.MeshIsland().o.island_index.face.evaluate()
        area = g.FaceArea().o.area
        total_area = note(area.face.total(island), "Island Area")
        center = (g.Position().o.position * area).face.total(island) / total_area
        local_radius = note((attr_f(RADIUS) * area).face.total(island) / total_area, "Island Radius")
        volume = note((area * g.Normal().o.normal.dot(g.Position().o.position - center)).face.total(island).abs(), "Island Volume")
        tolerance = note((total_area * local_radius * SHEET_VOLUME_EPSILON).max(
            local_radius * local_radius * local_radius * FRAGMENT_VOLUME_EPSILON), "Sheet Tolerance")
        sheet = volume < tolerance
        shell = g.DeleteGeometry.face(shell, selection=note(sheet, "Zero-volume Island?"))
    with g.Frame("Validate closed shell before removing optional end caps"):
        face_count = g.EdgeNeighbors().o.face_count
        bad_edges = g.AttributeStatistic.edge.float(
            shell, attribute=(face_count != 2).switch.float(0.0, 1.0)).o.sum
        nonempty = g.DomainSize(geometry=shell).o.face_count > 0
        valid = note((bad_edges == 0.0) & nonempty, "Closed Junction Shell?")
        result = g.DeleteGeometry.face(
            shell, selection=(attr_f(CAP_FACE) > 0.5) & ~fill_caps)
        return result, valid


class A3DPipe(CustomGeometryGroup):
    _name = "A3D_Pipe"
    _color_tag = "GEOMETRY"
    _tree_properties = {
        "description": (
            "Builds pipes along curves or mesh edges, with filleted bends, an optional inner wall, "
            "caps, separate collars and a UV map. Junctions use Manifold booleans on closed pipe "
            "solids: union the outside, union the bores, then subtract for connected interiors. "
            "All overlaps are intended connections. Individual sweeps must not self-intersect. "
            "Cut faces retain the uncut sweep's corner normals for smooth walls and crisp junction "
            "seams, including bends and tapered radii. Boolean cuts interpolate per-run UVs, not "
            "a continuous junction unwrap. Numerically short connected edges are collapsed at "
            "1e-5 times the smallest outer radius; separate surfaces are never welded by this "
            "cleanup. The original Boolean topology is retained if collapsing edges would leave "
            "an empty or non-manifold shell, so difficult intersections can retain slivers. "
            "Coplanar sheets and negligible fragments are removed with radius-relative volume "
            "tolerances (1e-6 * area * radius and 1e-8 * radius cubed, applied to triple volume). "
            "Junctions Valid checks a nonempty shell with two faces per edge before optional "
            "free-end cap removal; it does not detect self-intersections. Collars remain separate "
            "closed shells when Merge is enabled."
        ),
        "default_group_node_width": 220,
    }

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        geometry = tree.inputs.geometry("Geometry", description="Curves, or a mesh whose edges are the pipe paths. Meshes split into separate runs at vertices with more than two edges")
        radius = tree.inputs.float("Radius", 0.1, description="Point field of the outer pipe radius, evaluated on the filleted path", min_value=0.0, subtype="DISTANCE")
        resolution = tree.inputs.integer("Resolution", 16, description="Number of vertices around the pipe", min_value=3, max_value=1024)
        fill_caps = tree.inputs.boolean("Fill Caps", True, description="Close open pipe ends. Ends that meet another pipe's end are left open")
        junctions = tree.inputs.boolean("Junctions", False, description="Boolean-union all intersecting pipes and subtract the combined bores for connected hollow interiors. Individual sweeps must not self-intersect. Collars stay separate. Slower and changes topology; boolean seams are joined independently of Merge. Per-run UVs are interpolated at cuts")
        shade_smooth = tree.inputs.boolean("Shade Smooth", True, description="Use the uncut sweep's corner normals for smooth walls, including bends and tapers. Junction seams and cap rims stay sharp; cuts interpolate the source normals")
        with tree.inputs.panel("Fillet"):
            fillet_radius = tree.inputs.float("Fillet Radius", 0.25, description="Point field of the bend radius at the input's corners. 0 keeps sharp corners", min_value=0.0, subtype="DISTANCE")
            fillet_segments = tree.inputs.integer("Fillet Segments", 8, description="Points added along each bend", min_value=1, max_value=256)
            limit_fillet = tree.inputs.boolean("Limit Fillet", True, description="Shrink bends that would overlap their neighbours")
        with tree.inputs.panel("Inner Wall"):
            inner_wall = tree.inputs.boolean("Inner Wall", False, description="Make the pipe hollow with an inside wall whose normals face inwards; caps become rings", is_panel_toggle=True)
            wall_thickness = tree.inputs.float("Wall Thickness", 0.02, description="Point field of the distance between the outer and inner walls", min_value=0.0, subtype="DISTANCE")
        with tree.inputs.panel("Merge"):
            merge = tree.inputs.boolean("Merge", True, description="Weld coincident vertices into watertight shells: the pipe's walls, caps and touching runs, and each collar. Collars are not welded to the pipe", is_panel_toggle=True)
            merge_distance = tree.inputs.float("Merge Distance", 0.0001, description="Vertices closer than this are welded", min_value=0.0, subtype="DISTANCE")
        with tree.inputs.panel("Collars"):
            collars = tree.inputs.boolean("Collars", False, description="Add collars at input joints, both ends of bends and flush with free ends. With Junctions enabled, shared branch endpoints do not spawn collars", is_panel_toggle=True)
            collar_length = tree.inputs.float("Collar Length", 0.1, description="Length of each collar along the pipe", min_value=0.0, subtype="DISTANCE")
            collar_thickness = tree.inputs.float("Collar Thickness", 0.015, description="How far collars stand out from the pipe surface", min_value=0.0, subtype="DISTANCE")
            collar_spacing = tree.inputs.float("Collar Spacing", 0.0, description="Also split straight runs into equal segments about this long, with a collar at each split. 0 adds collars only at joints", min_value=0.0, subtype="DISTANCE")
        with tree.inputs.panel("UV"):
            uv_mode = tree.inputs.menu("UV Mode", description="Factor: U and V run 0 to 1 around and along each pipe. Length: U and V are in scene units", expanded=True)
            uv_name = tree.inputs.string("UV Map", "UVMap", description="Name of the face-corner UV attribute to store. Leave empty to only output the field")
        mesh = tree.outputs.geometry("Mesh", description="Pipe mesh")
        uv_map = tree.outputs.vector("UV Map", description="Face-corner field of the UV coordinates", attribute_domain="CORNER")
        inner_out = tree.outputs.boolean("Inner Wall", description="Face field: faces of the inner wall", attribute_domain="FACE")
        caps_out = tree.outputs.boolean("Caps", description="Face field: cap and cap ring faces", attribute_domain="FACE")
        collars_out = tree.outputs.boolean("Collars", description="Face field: collar faces", attribute_domain="FACE")
        valid_out = tree.outputs.boolean("Junctions Valid", description="True when junctions are disabled or the boolean pipe shell is nonempty with two faces per edge before optional end-cap removal. False indicates degenerate geometry or a boolean failure. Does not test self-intersections or collar geometry")

        with g.Frame("1. Collect curves; mesh edges become curves"):
            parts = g.SeparateComponents(geometry=g.RealizeInstances(geometry=geometry))
            curves = g.JoinGeometry(geometry=(parts.o.curve, g.MeshToCurve(mesh=parts.o.mesh)))

        with g.Frame("2. Poly lines that remember the input's joints"):
            with g.Frame("Joints = control points of the input, plus open ends"):
                control_points = g.SetSplineType.poly(curves) >> g.CurveToPoints.evaluated()
                near_control = g.GeometryProximity(geometry=control_points, target_element="POINTS").o.distance < JOINT_TOLERANCE
            with g.Frame("Smooth joint = Bezier handles in line; poly corners have none"):
                handles = g.CurveHandlePositions(relative=True)
                aligned = (-handles.o.left).normalize().dot(handles.o.right.normalize()) > math.cos(MIN_FILLET_TURN)
                curves = curves >> g.StoreNamedAttribute.point.float(name=SMOOTH, value=note(aligned, "Smooth Joint?").switch.float(0.0, 1.0))
            poly = (
                g.ResampleCurve(curve=curves, mode="Evaluated")
                >> g.StoreNamedAttribute.point.boolean(name=JOINT, value=note(near_control | open_start() | open_end(), "Joint?"))
                >> note(g.StoreNamedAttribute.point.integer(name=CORNER, value=g.Index()), "Corner ID (fillets copy it)")
            )

        with g.Frame("3. Round the input's corners with circular arcs"):
            bend_radius = (attr_b(JOINT) & (attr_f(SMOOTH) < 0.5) & turns_sharply()).switch.float(0.0, fillet_radius)
            path = g.FilletCurve(curve=poly, radius=note(bend_radius, "Bend Radius"), limit_radius=limit_fillet, mode="Poly", count=fillet_segments)

        with g.Frame("4. Radius, wall ratio and which ends get caps"):
            with g.Frame("inner / outer = (radius - wall) / radius"):
                wall_ratio = ((g.Radius().o.radius - wall_thickness) / g.Radius().o.radius).clamp(MIN_INNER_RATIO, 1.0)
            path = (
                path
                >> g.SetCurveRadius(radius=radius)
                >> g.StoreNamedAttribute.point.float(name=RATIO, value=wall_ratio)
            )
            with g.Frame("Free end = no other pipe end at the same spot"):
                is_end = open_start() | open_end()
                nearest = g.IndexOfNearest(position=g.Position(), group_id=is_end.switch.integer(0, 1))
                gap = (g.Position().o.position - g.Position().o.position.point.at(nearest.o.index)).length()
                shared = nearest.o.has_neighbor & (gap < JOINT_TOLERANCE)
            path = path >> g.StoreNamedAttribute.point.float(
                name=FREE_END, value=(is_end & ~shared).switch.float(0.0, 1.0))
            path = store_mapping(store_end_flags(path, fill_caps & ~note(shared, "Meets Another Pipe?")))

        with g.Frame("5. Unit circle profile: U around, profile XY for caps"):
            profile = (
                g.CurveCircle.radius(resolution=resolution, radius=1.0)
                >> g.StoreNamedAttribute.point.float(name=U, value=g.SplineParameter().o.factor)
                >> g.StoreNamedAttribute.point.vector(name=PROFILE, value=g.Position())
                >> g.StoreNamedAttribute.point.float(name=PROFILE_LAST, value=g.EndpointSelection(start_size=0, end_size=1).o.selection.switch.float(0.0, 1.0))
            )

        with g.Frame("6. Pipe walls and caps"):
            body = mesh_tube(path, profile, inner_wall)

        with g.Frame("7. Collars where segments join"):
            with g.Frame("Collar spots: lone joints and the two ends of each arc"):
                arc_first = same_corner_as(1) & ~same_corner_as(-1)
                arc_last = same_corner_as(-1) & ~same_corner_as(1)
                spot = attr_b(JOINT) & ~(same_corner_as(-1) & same_corner_as(1))
            with g.Frame("Shift half a collar onto the straight side, inside open ends"):
                half = collar_length * 0.5
                direction = (
                    (arc_last | open_start()).switch.float(0.0, 1.0)
                    - (arc_first | open_end()).switch.float(0.0, 1.0)
                )
                shifted = g.SplineParameter().o.length + direction * half
                site_s = g.IsSplineCyclic().o.cyclic.switch.float(
                    shifted.clamp(0.0, g.SplineLength().o.length),
                    shifted.wrap(0.0, g.SplineLength().o.length),
                )
            with g.Frame("Runs between spots; split straight runs evenly by Spacing"):
                run_start = spot | g.Compare.integer.equal(g.CurveOfPoint().o.index_in_curve, 0).o.result
                run_id = note(run_start.switch.integer(0, 1).point.leading(), "Run ID")
                following = g.OffsetPointInCurve(offset=1)
                segment = following.o.is_valid_offset.switch.float(
                    0.0,
                    (g.Position().o.position.point.at(following.o.point_index) - g.Position().o.position).length(),
                )
                run_length = note(segment.point.total(run_id), "Run Length")
                straight_start = run_start & ~same_corner_as(1) & (collar_spacing > 0.0)
                pieces = g.FloatToInteger((run_length / collar_spacing).round().max(1.0)).o.integer
            path_sites = (
                path
                >> g.StoreNamedAttribute.point.boolean(
                    name=SPOT, value=note(spot & ~(junctions & (open_start() | open_end()) & (attr_f(FREE_END) < 0.5)), "Collar Spot?"))
                >> g.StoreNamedAttribute.point.float(name=SITE_S, value=site_s)
                >> g.StoreNamedAttribute.point.integer(name=SITE_CURVE, value=g.CurveOfPoint().o.curve_index)
                >> g.StoreNamedAttribute.point.float(name=RUN_S, value=g.SplineParameter().o.length)
                >> g.StoreNamedAttribute.point.float(name=RUN_LENGTH, value=run_length)
                >> g.StoreNamedAttribute.point.integer(name=RUN_PIECES, value=straight_start.switch.integer(1, pieces))
                >> g.CurveToPoints.evaluated()
            )
            with g.Frame("Sites: joint spots plus the even splits of each straight run"):
                joint_sites = g.DeleteGeometry.point(path_sites, selection=~attr_b(SPOT))
                splits = g.DuplicateElements.point(
                    g.DeleteGeometry.point(path_sites, selection=attr_i(RUN_PIECES) < 2),
                    amount=attr_i(RUN_PIECES) - 1,
                )
                split_s = attr_f(RUN_S) + (splits.o.duplicate_index + 1.0) * attr_f(RUN_LENGTH) / (attr_i(RUN_PIECES) + 0.0)
                split_sites = splits >> g.StoreNamedAttribute.point.float(name=SITE_S, value=split_s)
                sites = g.JoinGeometry(geometry=(joint_sites, split_sites))
            with g.Frame("Sample the path at each site"):
                sample = g.SampleCurve.length.float(path, g.Radius(), attr_f(SITE_S), attr_i(SITE_CURVE))
                frame = g.CaptureAttribute.point(geometry=sites)
                center = frame.items.vector(sample.o.position, "Center")
                tangent = frame.items.vector(sample.o.tangent, "Tangent")
                normal = frame.items.vector(sample.o.normal, "Normal")
                pipe_radius = frame.items.float(sample.o.value, "Pipe Radius")
                site_id = frame.items.integer(g.Index(), "Site")
            with g.Frame("Two-point curve per site, profile turned like the pipe's"):
                ends = g.DuplicateElements.point(frame.o.geometry, amount=2)
                side = (ends.o.duplicate_index + 0.0) * 2.0 - 1.0
                collar_radius = pipe_radius.output + collar_thickness
                collar_curves = (
                    ends
                    >> g.SetPosition(position=center.output + tangent.output * (side * half))
                    >> g.PointsToCurves(curve_group_id=site_id.output, weight=ends.o.duplicate_index + 0.0)
                    >> g.SetCurveRadius(radius=collar_radius)
                    >> g.SetCurveNormal(mode="Free", normal=normal.output)
                    >> g.StoreNamedAttribute.point.float(name=RATIO, value=note(pipe_radius.output / collar_radius, "Hug The Pipe"))
                    >> g.StoreNamedAttribute.spline.integer(name=COLLAR_ID, value=g.Index())
                )
            collar_mesh = (
                mesh_tube(store_mapping(store_end_flags(collar_curves, True)), profile, True)
                >> g.StoreNamedAttribute.face.boolean(name=COLLAR, value=True)
            )

        with g.Frame("8. UV map, stored before welding so seams stay split"):
            length_mode = g.MenuSwitch.boolean(uv_mode, {"Factor": False, "Length": True}).o.output
            body = store_uv(body, length_mode)
            collar_mesh = store_uv(collar_mesh, length_mode)
            body = store_surface_normals(body)
            collar_mesh = store_surface_normals(collar_mesh)

        with g.Frame("9. Boolean junctions; collars stay separate"):
            fused_body, valid = junction_body(path, profile, inner_wall, length_mode, fill_caps)
            welded_body = g.MergeByDistance(body, distance=merge_distance)
            with g.Frame("Weld each collar independently, never to its neighbours"):
                collar_instances = g.SplitToInstances.face(collar_mesh, group_id=attr_i(COLLAR_ID))
                each_collar = g.ForEachGeometryElementZone(geometry=collar_instances.o.instances, domain="INSTANCE")
                welded_item = each_collar.generated_items.geometry(g.MergeByDistance(
                    g.RealizeInstances(geometry=each_collar.input.o.element),
                    distance=merge_distance), "Collar")
                welded_collars = welded_item.output
            result = g.JoinGeometry(geometry=(
                g.Switch.geometry(junctions, g.Switch.geometry(merge, body, welded_body), fused_body),
                g.Switch.geometry(collars, None, g.Switch.geometry(merge, collar_mesh, welded_collars)),
            ))
            junctions.switch.boolean(True, valid) >> valid_out

        with g.Frame("10. Smooth walls; sharp cap rims and junction seams"):
            with g.Frame("Cap edge = one cap face and one wall face"):
                cap_share = attr_f(CAP_FACE).edge.evaluate()
                cap_edge = (cap_share > 0.25) & (cap_share < 0.75)
            with g.Frame("Different source runs meet at a crisp junction seam"):
                seam = g.FaceGroupBoundaries(face_group_id=attr_i(RUN)).o.boundary_edges
                sharp = cap_edge | (junctions & ~attr_b(COLLAR).edge.evaluate() & seam)
            result = (
                result
                >> g.SetShadeSmooth.face(shade_smooth=shade_smooth)
                >> g.SetShadeSmooth.edge(selection=note(sharp, "Cap Rim or Junction Seam?"), shade_smooth=False)
            )
            with g.Frame("Use the source wall normals on each side of a cut"):
                normals = g.SetMeshNormal.free(
                    result, custom_normal=attr_v(SURFACE_NORMAL).normalize(), domain="CORNER")
                result = g.Switch.geometry(shade_smooth, result, normals)

        with g.Frame("11. Publish the UV map and selections; remove helpers"):
            result = result >> g.StoreNamedAttribute.corner.vector_2d(name=uv_name, value=attr_v(UV))
            corners = g.CaptureAttribute.corner(geometry=result)
            uv_field = corners.items.vector(attr_v(UV), "UV Map")
            faces = g.CaptureAttribute.face(geometry=corners.o.geometry)
            inner_field = faces.items.boolean(attr_b(INNER), "Inner Wall")
            caps_field = faces.items.boolean(attr_f(CAP_FACE) > 0.5, "Caps")
            collars_field = faces.items.boolean(attr_b(COLLAR), "Collars")
            faces.o.geometry >> g.RemoveNamedAttribute(pattern_mode="Wildcard", name="_pipe_*") >> mesh
            uv_field.output >> uv_map
            inner_field.output >> inner_out
            caps_field.output >> caps_out
            collars_field.output >> collars_out
