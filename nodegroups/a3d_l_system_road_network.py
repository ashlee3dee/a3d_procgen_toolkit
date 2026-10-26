"""Incremental, flow-guided, lot-bounded road growth in nodebpy/Geometry Nodes.

All geometry and growth updates execute in Geometry Nodes; Python only authors
nodes. A3DLSystemRoadNetwork is the only node-group class. Private Python
builders author lot preparation, clipping, insertion and flow guidance directly
inside its framed node tree; they do not create road-specific subgroups.

Flow guidance can be sampled from Flow Geometry or evaluated directly at tip position. The Flow Direction and Flow Weight
INPUT SOCKETS ARE FIELDS, evaluated on that geometry by the sampler. Connect
(e.g.) a dense grid to Flow Geometry and a sampled vector/noise field to
Flow Direction; optional point clouds use nearest-vertex sampling, meshes
with faces can use interpolated nearest-surface sampling. Strength=0 disables
guidance; empty Flow Geometry evaluates the input fields at the active tip. Cross Field aligns to +/-X or +/-Y in the
LOCAL FLOW FRAME (not global axes), giving road families at right angles.
Use consistent planar vector orientations for surface interpolation.

Initialize by feeding empty Road Graph and Active Tips. Each Repeat
Zone iteration processes one proposed road segment. Set Iterations=1 for use
inside an external Simulation Zone; set higher for multiple substeps per
simulation step or batch use. Feed Road Graph and Active Tips back through
the simulation zone. Step and accepted count persist as internal point
attributes on Road Graph. Lot input is optional (XY closed
curve; invalid nonempty lot fails closed). Separate independent lots should
be evaluated separately, e.g. using a For Each Geometry Element Zone.

Limits: straight planar at-grade road segments, no bridges, no street widths;
only one growth tip is processed per iteration; junction spacing is measured
in XY between degree-3+ graph vertices, not as a minimum polygon/lot area;
intersection work scales with current road count. 
"""
from __future__ import annotations

import math

from bpy.types import GeometryNodeTree
from nodebpy import TreeBuilder
from nodebpy import geometry as g
from nodebpy.builder import CustomGeometryGroup
from .a3d_field_argmin_argmax import A3DFieldArgminArgmax


# Attribute names are namespaced so the point-cloud states and mesh edge
# attributes can safely coexist in the same node tree.
TIP_DIRECTION = "road_tip_direction"
TIP_DEPTH = "road_tip_depth"
TIP_ID = "road_tip_id"
TIP_DISTANCE_SINCE_BRANCH = "road_tip_distance_since_branch"
ROAD_LEVEL = "road_level"
GROWTH_STEP = "road_growth_step"
ACCEPTED_SEGMENTS = "road_accepted_segments"
BIG = 1.0e9


def _cross2(a, b):
    """Signed XY cross product of two GN vector fields/sockets."""
    return a.x * b.y - a.y * b.x


def _rotate_xy(direction, angle):
    """Rotate a GN vector socket about +Z without Euler/rotation conversions."""
    c, s = angle.cos(), angle.sin()
    return g.CombineXYZ(
        x=direction.x * c - direction.y * s,
        y=direction.x * s + direction.y * c,
        z=0.0,
    ).o.vector


def _one_line(start, end, selection, road_level):
    """One mesh edge or empty mesh; tag its edge with road hierarchy."""
    line = g.MeshLine.end_points(2, start, end)
    line = g.StoreNamedAttribute.edge.integer(
        geometry=line, name=ROAD_LEVEL, value=road_level
    )
    # Deleting all vertices leaves empty mesh when selection is false.
    return g.DeleteGeometry.point(geometry=line, selection=~selection)


def _index_of_minimum(geometry, domain, score, min_score, eligible, epsilon):
    """Lowest eligible index within epsilon of the supplied minimum score."""
    candidates = eligible & (score <= min_score + epsilon)
    extrema = A3DFieldArgminArgmax(
        Geometry=geometry, Value=score, Selection=candidates,
        Domain="Edge" if domain == "EDGE" else "Point", **{"Tie Tolerance": epsilon},
    )
    return extrema.o.index


def _near_another_junction(graph, location, spacing, tolerance):
    """Does an existing degree >= 3 junction lie within `spacing` in XY?

    Coincident positions are deliberately excluded. Connecting a new road to
    an ALREADY EXISTING junction is legitimate: the solver must not reject the
    exact junction vertex merely because its distance to itself is zero.
    Run this field on `graph` point domain using Attribute Statistic.
    """
    offset = g.Position().o.position - location
    distance_xy = g.CombineXYZ(x=offset.x, y=offset.y, z=0.0).o.vector.length()
    is_other_junction = (
        (g.VertexNeighbors().o.vertex_count >= 3)
        & (distance_xy > tolerance * 2.0)
        & (distance_xy < spacing)
    )
    hits = g.AttributeStatistic.point.float(
        geometry=graph,
        attribute=g.Switch.float(
            switch=is_other_junction, false=0.0, true=1.0,
        ).o.output,
    ).o.max
    return hits > 0.5


def _insert_segment(graph, start, proposed_end, level, tolerance, snap_distance,
                    min_segment_length, min_junction_spacing):
    """Build GN nodes to insert ONE segment into a connected mesh graph.

    Returns (new_mesh, accepted_end, accepted, connected_to_existing).
    `start` must already belong to `graph`; the node group initializes a
    single root vertex and all subsequent tips are kept at graph vertices.
    """
    r = proposed_end - start
    junction_spacing = min_junction_spacing.max(0.0)
    r_length = r.length()
    r_sq = r.dot(r).max(1.0e-12)
    tol = tolerance.max(1.0e-6)
    snap = snap_distance.max(tol * 2.0)
    min_len = min_segment_length.max(tol * 3.0)
    min_t = (tol * 2.0) / r_length.max(1.0e-6)

    edge = g.EdgeVertices()
    c = edge.o.position_1  # evaluated separately on each edge of `graph`
    d = edge.o.position_2
    s = d - c
    v = c - start
    s_sq = s.dot(s).max(1.0e-12)
    s_len = s.length()

    with g.Frame("Intersect proposed segment against ALL existing edges"):
        det = _cross2(r, s)
        nonparallel = abs(det) > r_length * s_len * 1.0e-7
        # Prevent invalid divisions on parallel or collapsed edges.
        safe_det = g.Switch.float(
            switch=nonparallel, false=1.0, true=det
        ).o.output
        t = _cross2(v, s) / safe_det
        u = _cross2(v, r) / safe_det
        crossing = (
            nonparallel
            & (t > min_t)
            & (t <= 1.0)
            & (u >= -1.0e-6)
            & (u <= 1.0 + 1.0e-6)
        )
        hit_score = g.Switch.float(
            switch=crossing, false=BIG, true=t
        ).o.output
        closest_hit = g.AttributeStatistic.edge.float(
            geometry=graph, attribute=hit_score
        ).o.min
        edge_count = g.DomainSize(graph, component="MESH").o.edge_count
        has_hit = (edge_count > 0) & (closest_hit <= 1.0)
        hit_index = _index_of_minimum(
            graph, "EDGE", hit_score, closest_hit, crossing, 1.0e-7
        )

    with g.Frame("Snap candidate END to a nearby existing edge"):
        # Snap at the end of the proposed step even without a true crossing.
        # This creates T-junctions without leaving disconnected near-misses.
        u_nearest = ((proposed_end - c).dot(s) / s_sq).clamp(0.0, 1.0)
        p_nearest = c + s * u_nearest
        endpoint_distance = (p_nearest - proposed_end).length()
        nearest_t = (p_nearest - start).dot(r) / r_sq
        plausible = (
            (endpoint_distance <= snap)
            & ((p_nearest - start).length() >= min_len)
            & (nearest_t > min_t)
            & (nearest_t <= 1.0)
        )
        snap_score = g.Switch.float(
            switch=plausible, false=BIG, true=endpoint_distance
        ).o.output
        nearest_score = g.AttributeStatistic.edge.float(
            geometry=graph, attribute=snap_score
        ).o.min
        has_snap = (edge_count > 0) & (nearest_score <= snap)
        snap_index = _index_of_minimum(
            graph, "EDGE", snap_score, nearest_score, plausible, 1.0e-6
        )
        snapped_c = g.SampleIndex.edge.vector(
            graph, g.EdgeVertices().o.position_1, snap_index
        ).o.value
        snapped_d = g.SampleIndex.edge.vector(
            graph, g.EdgeVertices().o.position_2, snap_index
        ).o.value
        snapped_s = snapped_d - snapped_c
        snapped_u = ((proposed_end - snapped_c).dot(snapped_s)
                     / snapped_s.dot(snapped_s).max(1.0e-12)).clamp(0.0, 1.0)
        snapped_point = snapped_c + snapped_s * snapped_u
        snap_t = (snapped_point - start).dot(r) / r_sq

    with g.Frame("Choose FIRST geometric event and resolve its vertex"):
        # A true crossing that occurs before the snap projection wins.
        use_snap = has_snap & (~has_hit | (snap_t < closest_hit))
        event_edge = has_hit | has_snap
        event_index = g.Switch.integer(
            switch=use_snap, false=hit_index, true=snap_index
        ).o.output
        intersect_point = start + r * closest_hit
        event_point = g.Switch.vector(
            switch=use_snap, false=intersect_point, true=snapped_point
        ).o.output

        edge_c = g.SampleIndex.edge.vector(
            graph, g.EdgeVertices().o.position_1, event_index
        ).o.value
        edge_d = g.SampleIndex.edge.vector(
            graph, g.EdgeVertices().o.position_2, event_index
        ).o.value
        old_level = g.SampleIndex.edge.integer(
            graph, g.NamedAttribute.integer(ROAD_LEVEL).o.attribute, event_index
        ).o.value

        dist_c = (event_point - edge_c).length()
        dist_d = (event_point - edge_d).length()
        near_c = dist_c <= snap
        near_d = dist_d <= snap
        near_vertex = near_c | near_d
        nearest_vertex = g.Switch.vector(
            switch=dist_c <= dist_d, false=edge_d, true=edge_c
        ).o.output
        junction = g.Switch.vector(
            switch=near_vertex, false=event_point, true=nearest_vertex
        ).o.output
        terminal = g.Switch.vector(
            switch=event_edge, false=proposed_end, true=junction
        ).o.output

    with g.Frame("Reject overlaps, degenerate edges and crowded junctions"):
        # Important: a road coincident with an existing edge must not create
        # duplicate topological edges or silently lay over that existing edge.
        near_parallel = abs(det) <= r_length * s_len * 1.0e-7
        on_line = abs(_cross2(v, r)) / r_length.max(1.0e-6) <= tol
        tc = (c - start).dot(r) / r_sq
        td = (d - start).dot(r) / r_sq
        overlaps = (
            near_parallel & on_line
            & (tc.max(td) > min_t)
            & (tc.min(td) < 1.0 - min_t)
        )
        bad_overlap = g.AttributeStatistic.edge.float(
            graph,
            attribute=g.Switch.float(
                switch=overlaps, false=0.0, true=1.0
            ).o.output,
        ).o.max > 0.5
        # A crossing in an edge interior creates a degree-3 junction. A
        # connection to a degree-2 vertex also creates a degree-3 junction.
        # A connection to an existing degree-3+ vertex does NOT create a new
        # junction there, so that existing vertex must remain connectable.
        event_vertex_a = g.SampleIndex.edge.integer(
            graph, g.EdgeVertices().o.vertex_index_1, event_index,
        ).o.value
        event_vertex_b = g.SampleIndex.edge.integer(
            graph, g.EdgeVertices().o.vertex_index_2, event_index,
        ).o.value
        target_vertex = g.Switch.integer(
            switch=dist_c <= dist_d,
            false=event_vertex_b, true=event_vertex_a,
        ).o.output
        target_degree = g.SampleIndex.point.integer(
            graph, g.VertexNeighbors().o.vertex_count, target_vertex,
        ).o.value
        creates_end_junction = event_edge & (~near_vertex | (target_degree >= 2))

        # Extending a degree-2 vertex creates a junction at the START too;
        # an ordinary tip of degree 1 remains a bend, not a new junction.
        source_vertex = g.SampleNearest.point(
            geometry=graph, sample_position=start,
        ).o.index
        source_degree = g.SampleIndex.point.integer(
            graph, g.VertexNeighbors().o.vertex_count, source_vertex,
        ).o.value
        creates_start_junction = source_degree == 2
        bad_end = creates_end_junction & _near_another_junction(
            graph, terminal, junction_spacing, tol,
        )
        bad_start = creates_start_junction & _near_another_junction(
            graph, start, junction_spacing, tol,
        )
        # Two new junctions produced by one edge must also be spaced apart.
        both_new_and_close = (
            creates_start_junction & creates_end_junction
            & ((terminal - start).length() < junction_spacing)
        )
        accepted = (
            ((terminal - start).length() >= min_len)
            & ~bad_overlap & ~bad_end & ~bad_start & ~both_new_and_close
        )
        split_old = accepted & event_edge & ~near_vertex

    with g.Frame("Explicit edge replacement followed by vertex welding"):
        remove_original = g.DeleteGeometry.edge(
            geometry=graph,
            selection=(g.Index().o.index == event_index) & split_old,
        )
        left = _one_line(edge_c, junction, split_old, old_level)
        right = _one_line(junction, edge_d, split_old, old_level)
        new_road = _one_line(start, terminal, accepted, level)
        combined = g.JoinGeometry(geometry=(remove_original, left, right, new_road))
        welded = g.MergeByDistance(geometry=combined, distance=tol)
        # If rejected, preserve the input graph exactly.
        updated = g.Switch.geometry(switch=accepted, false=graph, true=welded).o.output

    return updated, terminal, accepted, (event_edge & accepted)



def _point_inside_lot(filled_lot, position):
    """Return a SINGLE bool: is an XY point strictly on the lot fill?

    Raycast outputs are fields, so evaluate on a single point cloud and sample
    the result as a scalar. FillCurve lies in the XY plane at Z=0.
    """
    query = g.Points(count=1, position=position)
    source = g.CombineXYZ(
        x=g.Position().o.position.x,
        y=g.Position().o.position.y,
        z=1.0,
    ).o.vector
    hit = g.Raycast(
        target_geometry=filled_lot,
        source_position=source,
        ray_direction=(0.0, 0.0, -1.0),
        ray_length=2.0,
    )
    return g.SampleIndex.point.boolean(
        geometry=query, value=hit.o.is_hit, index=0,
    ).o.value


def _clip_to_lot(start, end, perimeter_edges, filled_lot, has_boundary,
                 boundary_is_valid, setback):
    """Clip candidate at FIRST lot boundary hit (including concave exits).

    Returns (clipped_end, valid_candidate, hit_boundary). A proposed endpoint
    may lie inside a concave polygon even though the segment exits and enters
    the lot on the way there. Always check the first segment crossing.
    """
    with g.Frame("Lot containment and FIRST boundary exit"):
        r = end - start
        length = r.length()
        edge = g.EdgeVertices()
        c = edge.o.position_1
        d = edge.o.position_2
        s = d - c
        det = _cross2(r, s)
        nonparallel = abs(det) > length * s.length() * 1.0e-7
        safe_det = g.Switch.float(
            switch=nonparallel, false=1.0, true=det,
        ).o.output
        v = c - start
        t = _cross2(v, s) / safe_det
        u = _cross2(v, r) / safe_det
        # Include near-zero intersections: if a warm-start tip happens to sit
        # on a boundary vertex, it should be unable to grow outside the lot.
        valid_crossing = (
            nonparallel & (t >= 1.0e-7) & (t <= 1.0 + 1.0e-7)
            & (u >= -1.0e-7) & (u <= 1.0 + 1.0e-7)
        )
        score = g.Switch.float(
            switch=valid_crossing, false=BIG, true=t,
        ).o.output
        first_t = g.AttributeStatistic.edge.float(
            geometry=perimeter_edges, attribute=score,
        ).o.min
        num_edges = g.DomainSize(
            geometry=perimeter_edges, component="MESH",
        ).o.edge_count
        boundary_hit = (num_edges > 0) & (first_t <= 1.0 + 1.0e-7)
        # Compute distance along the segment, offset *inward* from the edge.
        # A positive setback avoids edge-on-fill numerical ambiguity and
        # leaves room for eventual street-width construction.
        end_length = (length * first_t - setback.max(0.0)).max(0.0)
        clipped = start + r.normalize() * end_length
        bounded_end = g.Switch.vector(
            switch=has_boundary & boundary_hit,
            false=end, true=clipped,
        ).o.output
        start_inside = _point_inside_lot(filled_lot, start)
        end_inside = _point_inside_lot(filled_lot, end)
        # If the raycast disagrees with edge crossings (invalid polygon,
        # open gap, etc.), do NOT allow an unbounded road outside the lot.
        valid_lot_path = (
            boundary_is_valid & start_inside & (boundary_hit | end_inside)
        )
        allow = (~has_boundary) | valid_lot_path
        terminate_at_boundary = has_boundary & boundary_hit
        return bounded_end, allow, terminate_at_boundary



def _prepare_lot(boundary_curve, origin, use_origin):
    """Author lot fill, perimeter and seed directly in the caller's tree."""
    with g.Frame("Fill XY lot and keep only exterior / hole edges"):
        planar_lot = g.SetPosition(
            geometry=boundary_curve,
            position=g.CombineXYZ(
                x=g.Position().o.position.x,
                y=g.Position().o.position.y,
                z=0.0,
            ).o.vector,
        )
        filled_lot = g.FillCurve(curve=planar_lot, mode="Triangles").o.mesh
        has_boundary = g.DomainSize(boundary_curve, component="CURVE").o.point_count > 0
        boundary_valid = g.DomainSize(filled_lot, component="MESH").o.face_count > 0
        perimeter_edges = g.DeleteGeometry.edge(
            geometry=filled_lot, selection=(g.EdgeNeighbors().o.face_count != 1),
        )
    with g.Frame("Choose seed from largest face, or valid supplied origin"):
        face_area = g.FaceArea().o.area
        largest_area = g.AttributeStatistic.face.float(
            geometry=filled_lot, attribute=face_area,
        ).o.max
        seed_face_score = g.Switch.float(
            switch=face_area >= largest_area - 1.0e-6,
            false=BIG, true=g.Index().o.index + 0.0,
        ).o.output
        seed_face_index = g.FloatToInteger(
            float=g.AttributeStatistic.face.float(
                geometry=filled_lot, attribute=seed_face_score,
            ).o.min,
        ).o.integer
        face_center = g.SampleIndex.face.vector(
            geometry=filled_lot, value=g.Position(), index=seed_face_index,
        ).o.value
        xy_origin = g.CombineXYZ(x=origin.x, y=origin.y, z=0.0).o.vector
        inside = _point_inside_lot(filled_lot, xy_origin)
        root = g.Switch.vector(
            switch=has_boundary,
            false=xy_origin,
            true=g.Switch.vector(
                switch=use_origin & inside, false=face_center, true=xy_origin,
            ).o.output,
        ).o.output
    return filled_lot, perimeter_edges, has_boundary, boundary_valid, root


def _guided_heading(position, heading, guides, flow, weight, strength, cross, smooth):
    """Author flow sampling and heading alignment in the caller's tree."""
    with g.Frame("Evaluate position field or sample external geometry"):
        # A single evaluation point gives Position-based input fields a
        # meaningful domain, without converting the road graph.
        probe = g.Points(count=1, position=position)
        direct_flow = g.SampleIndex.point.vector(
            geometry=probe, value=flow, index=0,
        ).o.value
        direct_weight = g.SampleIndex.point.float(
            geometry=probe, value=weight, index=0,
        ).o.value
        nearest = g.SampleNearest.point(geometry=guides, sample_position=position)
        sampled = g.SampleIndex.point.vector(
            geometry=guides, value=flow, index=nearest.o.index,
        ).o.value
        sampled_weight = g.SampleIndex.point.float(
            geometry=guides, value=weight, index=nearest.o.index,
        ).o.value
        surface_sample = g.SampleNearestSurface.vector(
            mesh=guides, value=flow, sample_position=position,
        )
        surface_weight = g.SampleNearestSurface.float(
            mesh=guides, value=weight, sample_position=position,
        )
        using_surface = smooth & surface_sample.o.is_valid
        geometry_flow = g.Switch.vector(
            switch=using_surface, false=sampled, true=surface_sample.o.value,
        ).o.output
        geometry_weight = g.Switch.float(
            switch=using_surface, false=sampled_weight, true=surface_weight.o.value,
        ).o.output
        mesh_count = g.DomainSize(guides, component="MESH").o.point_count
        point_count = g.DomainSize(guides, component="POINTCLOUD").o.point_count
        has_geometry = (mesh_count + point_count) > 0
        raw_flow = g.Switch.vector(
            switch=has_geometry, false=direct_flow, true=geometry_flow,
        ).o.output
        local_weight = g.Switch.float(
            switch=has_geometry, false=direct_weight, true=geometry_weight,
        ).o.output
        planar_flow = g.CombineXYZ(x=raw_flow.x, y=raw_flow.y, z=0.0).o.vector
        has_flow = planar_flow.length() > 1.0e-6
        flow_axis = planar_flow.normalize()
    with g.Frame("Choose closest signed direction among orthogonal axes"):
        planar_heading = g.CombineXYZ(x=heading.x, y=heading.y, z=0.0).o.vector
        safe_heading = g.Switch.vector(
            switch=planar_heading.length() > 1.0e-6,
            false=(1.0, 0.0, 0.0), true=planar_heading.normalize(),
        ).o.output
        perp = g.CombineXYZ(x=-flow_axis.y, y=flow_axis.x, z=0.0).o.vector
        along = safe_heading.dot(flow_axis)
        across = safe_heading.dot(perp)
        choose_perp = cross & (abs(across) > abs(along))
        preferred_axis = g.Switch.vector(
            switch=choose_perp, false=flow_axis, true=perp,
        ).o.output
        signed_axis = g.Switch.vector(
            switch=safe_heading.dot(preferred_axis) >= 0,
            false=preferred_axis * -1.0, true=preferred_axis,
        ).o.output
        blend = (strength * local_weight).clamp(0.0, 1.0)
        valid_blend = g.Switch.float(
            switch=has_flow, false=0.0, true=blend,
        ).o.output
        guided = (safe_heading * (1.0 - valid_blend) + signed_axis * valid_blend).normalize()
    return guided


def _sample_tip_float(tips, field):
    """Evaluate a caller-provided FLOAT field on the selected growth tip.

    SampleIndex evaluates the field on the supplied point geometry, so a
    Position/Noise Texture field varies spatially rather than being reduced
    once on the node group itself.
    """
    return g.SampleIndex.point.float(tips, field, 0).o.value


def _sample_tip_int(tips, field):
    """Evaluate an INT field on the selected growth tip."""
    return g.SampleIndex.point.integer(tips, field, 0).o.value


def _grow_one(graph, tips, step, accepted_count, *, boundary_edges,
              filled_boundary, has_boundary, boundary_is_valid, origin,
              segment_length, branch_probability, turn_angle, branch_angle,
              max_branch_depth, max_radius, boundary_setback, snap_distance,
              weld_tolerance, minimum_road_length, minimum_branch_spacing,
              minimum_junction_spacing, seed, flow_geometry,
              flow_direction, flow_weight, flow_strength, cross_field,
              smooth_flow):
    """One runtime GN turtle step; invoked ONCE inside a Repeat Zone."""
    with g.Frame("3.1. Read the next pending tip and its spatial controls"):
        tip_total = g.DomainSize(
            tips, component="POINTCLOUD",
        ).o.point_count
        active = tip_total > 0
        a = g.SampleIndex.point.vector(tips, g.Position(), 0).o.value
        heading = g.SampleIndex.point.vector(
            tips, g.NamedAttribute.vector(TIP_DIRECTION).o.attribute, 0,
        ).o.value
        depth = g.SampleIndex.point.integer(
            tips, g.NamedAttribute.integer(TIP_DEPTH).o.attribute, 0,
        ).o.value
        tip_id = g.SampleIndex.point.integer(
            tips, g.NamedAttribute.integer(TIP_ID).o.attribute, 0,
        ).o.value
        distance_since_branch = g.SampleIndex.point.float(
            tips, g.NamedAttribute.float(TIP_DISTANCE_SINCE_BRANCH).o.attribute, 0,
        ).o.value

        # Evaluate spatially varying parameters in the point-domain context
        # of the current tip, NOT in the graph or on a node group constant.
        segment_length = _sample_tip_float(tips, segment_length).max(0.01)
        branch_probability = _sample_tip_float(tips, branch_probability).clamp(0.0, 1.0)
        turn_angle = _sample_tip_float(tips, turn_angle).max(0.0)
        branch_angle = _sample_tip_float(tips, branch_angle).max(0.0)
        sampled_max_branch_depth = _sample_tip_int(tips, max_branch_depth)
        max_branch_depth = (sampled_max_branch_depth < 0).switch.integer(
            sampled_max_branch_depth, 0
        )
        max_radius = _sample_tip_float(tips, max_radius).max(0.1)
        snap_distance = _sample_tip_float(tips, snap_distance).max(0.0001)
        minimum_road_length = _sample_tip_float(tips, minimum_road_length).max(0.000001)
        minimum_branch_spacing = _sample_tip_float(tips, minimum_branch_spacing).max(0.0)
        minimum_junction_spacing = _sample_tip_float(tips, minimum_junction_spacing).max(0.0)
        boundary_setback = _sample_tip_float(tips, boundary_setback).max(0.0)
        # This is also sampled spatially, but should normally be kept small
        # and uniform for consistent mesh welding between adjacent segments.
        weld_tolerance = _sample_tip_float(tips, weld_tolerance).max(0.000001)
        flow_strength = _sample_tip_float(tips, flow_strength).clamp(0.0, 1.0)

    with g.Frame("3.2. Steer the turtle and clip to the lot"):
        jitter = g.RandomValue.float(
            min=-turn_angle, max=turn_angle,
            id=tip_id, seed=seed + step * 17 + 11,
        ).o.value
        jittered_heading = _rotate_xy(heading, jitter).normalize()
        new_heading = _guided_heading(
            a, jittered_heading, flow_geometry, flow_direction, flow_weight,
            flow_strength, cross_field, smooth_flow,
        )
        end = a + new_heading * segment_length
        bounded_end, lot_allows, hit_boundary = _clip_to_lot(
            a, end, boundary_edges, filled_boundary, has_boundary,
            boundary_is_valid, boundary_setback,
        )
        within_radius = (end - origin).length() <= max_radius
        # When given an actual lot, its curve replaces Max Radius.
        in_bounds = g.Switch.boolean(
            switch=has_boundary, false=within_radius, true=lot_allows,
        ).o.output

    with g.Frame("3.3. Insert the segment and join graph crossings"):
        updated_graph, accepted_end, inserted, connected = _insert_segment(
            graph, a, bounded_end, depth, weld_tolerance, snap_distance,
            minimum_road_length, minimum_junction_spacing,
        )
        did_insert = active & in_bounds & inserted
        next_graph = g.Switch.geometry(
            switch=did_insert, false=graph, true=updated_graph,
        ).o.output

    with g.Frame("3.4. Continue or branch after enough traveled distance"):
        continue_tip = did_insert & ~connected & ~hit_boundary
        # Carry arc-length along this growth lineage, not straight-line
        # distance from the parent junction. Use the actual inserted length:
        # clipping and snapping can shorten a proposed segment considerably.
        traveled = distance_since_branch + (accepted_end - a).length()
        random_branch = g.RandomValue.float(
            min=0.0, max=1.0, id=tip_id,
            seed=seed + step * 31 + 23,
        ).o.value
        branch_sign = g.RandomValue.boolean(
            probability=0.5, id=tip_id,
            seed=seed + step * 43 + 47,
        ).o.value
        signed_branch_angle = g.Switch.float(
            switch=branch_sign,
            false=-branch_angle, true=branch_angle,
        ).o.output
        branch_heading = _rotate_xy(new_heading, signed_branch_angle)

        # Branch creation will eventually turn accepted_end into a junction.
        # Do not queue that junction directly beside an existing degree-3+
        # vertex; test on the updated graph to include the latest insertion.
        near_junction = _near_another_junction(
            next_graph, accepted_end, minimum_junction_spacing, weld_tolerance,
        )
        may_branch = (
            continue_tip & (traveled >= minimum_branch_spacing)
            & ~near_junction & (random_branch < branch_probability)
            & (depth < max_branch_depth)
        )
        next_branch_distance = g.Switch.float(
            switch=may_branch, false=traveled, true=0.0,
        ).o.output
        continuation = (
            g.Points(
                count=g.Switch.integer(continue_tip, 0, 1).o.output,
                position=accepted_end,
            )
            >> g.StoreNamedAttribute.point.vector(
                name=TIP_DIRECTION, value=new_heading,
            )
            >> g.StoreNamedAttribute.point.integer(
                name=TIP_DEPTH, value=depth,
            )
            >> g.StoreNamedAttribute.point.integer(
                name=TIP_ID, value=step * 2 + 4,
            )
            >> g.StoreNamedAttribute.point.float(
                name=TIP_DISTANCE_SINCE_BRANCH, value=next_branch_distance,
            )
        )
        branch = (
            g.Points(
                count=g.Switch.integer(may_branch, 0, 1).o.output,
                position=accepted_end,
            )
            >> g.StoreNamedAttribute.point.vector(
                name=TIP_DIRECTION, value=branch_heading,
            )
            >> g.StoreNamedAttribute.point.integer(
                name=TIP_DEPTH, value=depth + 1,
            )
            >> g.StoreNamedAttribute.point.integer(
                name=TIP_ID, value=step * 2 + 5,
            )
            >> g.StoreNamedAttribute.point.float(
                name=TIP_DISTANCE_SINCE_BRANCH, value=0.0,
            )
        )
        remaining = g.DeleteGeometry.point(
            geometry=tips, selection=(g.Index().o.index == 0),
        )
        next_tips = g.JoinGeometry(
            geometry=(remaining, continuation, branch),
        )
        next_accepted = (
            accepted_count + g.Switch.integer(did_insert, 0, 1).o.output
        )
        return next_graph, next_tips, step + 1, next_accepted


class A3DLSystemRoadNetwork(CustomGeometryGroup):
    """Connected lot-bounded roads. Iterations=1 for external sim feedback."""

    _name = "A3D_L System Road Network"
    _color_tag = "GEOMETRY"
    _tree_properties = {
        "description": (
            "Grows a connected planar road graph with flow guidance and clipping to closed XY lots. Feed back Road Graph and Active Tips for simulation; growth counters persist as internal attributes on Road Graph."
        ),
        "default_group_node_width": 240,
    }

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        # Only geometry needs external simulation feedback.
        graph_input = tree.inputs.geometry(
            "Road Graph", description="Previous connected road mesh (empty to initialize)",
        )
        tips_input = tree.inputs.geometry(
            "Active Tips", description="Previous turtle point cloud (empty to initialize)",
        )

        # NEW: boundary and per-evaluation substeps.
        boundary_curve = tree.inputs.geometry(
            "Boundary Curve",
            description="Optional closed planar XY lot outline (with holes if needed); empty uses Max Radius",
        )
        iterations = tree.inputs.integer(
            "Iterations", 100, min_value=1,
            description="Proposals per group evaluation; 1 for one sim substep, N for batch growth",
        )
        boundary_setback = tree.inputs.float(
            "Boundary Setback", 0.1, min_value=0.0, subtype="DISTANCE",
            description="Spatial FLOAT field sampled on the active tip",
        )
        use_origin = tree.inputs.boolean(
            "Use Origin", False,
            description="Use Origin if inside the lot; otherwise automatically seed inside a filled triangle",
        )
        segment_length = tree.inputs.float(
            "Segment Length", 12.0, min_value=0.01, subtype="DISTANCE",
            description="Spatial FLOAT field sampled on the active tip (supports Position/Noise Texture)",
        )
        branch_probability = tree.inputs.float(
            "Branch Probability", 0.2, min_value=0.0, max_value=1.0,
            description="Spatial FLOAT field (0..1) sampled on the active tip",
        )
        turn_angle = tree.inputs.float(
            "Turn Angle", 0.22, min_value=0.0, subtype="ANGLE",
            description="Spatial FLOAT field sampled on the active tip; maximum heading jitter",
        )
        branch_angle = tree.inputs.float(
            "Branch Angle", math.pi / 2.0, min_value=0.0, subtype="ANGLE",
            description="Spatial FLOAT field sampled on the active tip; branch deviation",
        )
        max_branch_depth = tree.inputs.integer(
            "Max Branch Depth", 4, min_value=0,
            description="Spatial INTEGER field sampled on the active tip",
        )
        max_radius = tree.inputs.float(
            "Max Radius", 250.0, min_value=0.1, subtype="DISTANCE",
            description="Spatial FLOAT field sampled on the active tip; used when lot is empty",
        )
        snap_distance = tree.inputs.float(
            "Snap Distance", 0.7, min_value=0.0001, subtype="DISTANCE",
            description="Spatial FLOAT field sampled on the active tip",
        )
        weld_tolerance = tree.inputs.float(
            "Weld Tolerance", 0.001, min_value=0.000001, subtype="DISTANCE",
            description="Spatial FLOAT field sampled on the active tip; usually keep uniform and small",
        )
        minimum_road_length = tree.inputs.float(
            "Minimum Road Length", 0.25, min_value=0.000001, subtype="DISTANCE",
            description="Minimum length of each accepted segment; spatial field sampled at tip",
        )
        minimum_branch_spacing = tree.inputs.float(
            "Minimum Branch Spacing", 24.0, min_value=0.0, subtype="DISTANCE",
            description="Minimum traveled distance since the previous branch; spatial field sampled at tip",
        )
        minimum_junction_spacing = tree.inputs.float(
            "Minimum Junction Spacing", 8.0, min_value=0.0, subtype="DISTANCE",
            description="Minimum XY separation between newly created and existing junctions; spatial field sampled at tip",
        )
        origin = tree.inputs.vector(
            "Origin", (0.0, 0.0, 0.0), subtype="TRANSLATION",
            description="XY center for unbounded growth, or the requested interior lot seed when Use Origin is enabled",
        )
        seed = tree.inputs.integer("Seed", 0, description="Deterministic seed for turns and branch decisions")

        # Flow fields are evaluated at the turtle position unless sample geometry is supplied.
        flow_geometry = tree.inputs.geometry(
            "Flow Geometry",
            description="Optional mesh/points for flow sampling; empty evaluates flow at growth position",
        )
        flow_direction = tree.inputs.vector(
            "Flow Direction", (1.0, 0.0, 0.0),
            description="Vector field evaluated at growth position, or sampled from Flow Geometry",
        )
        flow_weight = tree.inputs.float(
            "Flow Weight", 1.0, min_value=0.0, max_value=1.0,
            description="Optional spatial weight field evaluated in the same flow context",
        )
        flow_strength = tree.inputs.float(
            "Flow Strength", 0.0, min_value=0.0, max_value=1.0,
            description="Spatial FLOAT field sampled on active tip; 0 = no steering, 1 = full steering",
        )
        cross_field = tree.inputs.boolean(
            "Cross Field", True,
            description="Choose among both perpendicular road families (+/- flow, +/- rotated flow)",
        )
        smooth_flow = tree.inputs.boolean(
            "Smooth Flow", True,
            description="Interpolate mesh-face guide values; fall back to nearest point",
        )
        road_graph_output = tree.outputs.geometry(
            "Road Graph", description="Connected mesh edges and junction vertices",
        )
        tips_output = tree.outputs.geometry(
            "Active Tips", description="Growth fronts remaining after Iterations proposals",
        )
        did_insert_output = tree.outputs.boolean(
            "Did Insert", description="At least one proposal succeeded in this call",
        )
        has_tips_output = tree.outputs.boolean(
            "Has Active Tips", description="True while active growth fronts remain",
        )
        component_output = tree.outputs.integer(
            "Connected Components", description="Should be 1 for nonempty connected mesh",
        )
        road_level_output = tree.outputs.integer(
            "Road Level", attribute_domain="EDGE",
            description="Road branch depth on mesh edge domain",
        )
        junction_output = tree.outputs.boolean(
            "Is Junction", attribute_domain="POINT",
            description="True for vertices with 3 or more incident edges",
        )

        with g.Frame("1. Prepare lot and choose an interior root"):
            filled_lot, lot_edges, has_boundary, boundary_is_valid, root_position = _prepare_lot(
                boundary_curve, origin, use_origin,
            )
            xy_origin = g.CombineXYZ(x=origin.x, y=origin.y, z=0.0).o.vector

        with g.Frame("2. Read stored counters and initialize empty state"):
            step = g.SampleIndex.point.integer(
                graph_input, g.NamedAttribute.integer(GROWTH_STEP).o.attribute, 0,
            ).o.value
            accepted_count = g.SampleIndex.point.integer(
                graph_input, g.NamedAttribute.integer(ACCEPTED_SEGMENTS).o.attribute, 0,
            ).o.value
            root = g.PointsToVertices(
                g.Points(count=1, position=root_position),
            )
            angle = g.Index().o.index * (math.pi / 2.0)
            cardinal_heading = g.CombineXYZ(
                x=angle.cos(), y=angle.sin(), z=0.0,
            ).o.vector
            initial_tips = (
                g.Points(count=4, position=root_position)
                >> g.StoreNamedAttribute.point.vector(
                    name=TIP_DIRECTION, value=cardinal_heading,
                )
                >> g.StoreNamedAttribute.point.integer(
                    name=TIP_DEPTH, value=0,
                )
                >> g.StoreNamedAttribute.point.integer(
                    name=TIP_ID, value=g.Index().o.index,
                )
                >> g.StoreNamedAttribute.point.float(
                    name=TIP_DISTANCE_SINCE_BRANCH, value=0.0,
                )
            )
            graph_points = g.DomainSize(
                graph_input, component="MESH",
            ).o.point_count
            input_tip_points = g.DomainSize(
                tips_input, component="POINTCLOUD",
            ).o.point_count
            auto_initialize = (
                (step == 0) & (graph_points == 0) & (input_tip_points == 0)
                & (~has_boundary | boundary_is_valid)
            )
            current_graph = g.Switch.geometry(
                switch=auto_initialize, false=graph_input, true=root,
            ).o.output
            current_tips = g.Switch.geometry(
                switch=auto_initialize, false=tips_input, true=initial_tips,
            ).o.output

        with g.Frame("3. Grow roads: one simulation step or a batch"):
            repeat = g.RepeatZone(iterations)
            graph_state = repeat.items.geometry("Road Graph", current_graph)
            tip_state = repeat.items.geometry("Active Tips", current_tips)
            step_state = repeat.items.integer("Step", step)
            count_state = repeat.items.integer("Accepted Segments", accepted_count)
            next_graph, next_tips, next_step, next_count = _grow_one(
                graph_state.current, tip_state.current,
                step_state.current, count_state.current,
                boundary_edges=lot_edges,
                filled_boundary=filled_lot,
                has_boundary=has_boundary,
                boundary_is_valid=boundary_is_valid,
                origin=xy_origin,
                segment_length=segment_length,
                branch_probability=branch_probability,
                turn_angle=turn_angle,
                branch_angle=branch_angle,
                max_branch_depth=max_branch_depth,
                max_radius=max_radius,
                boundary_setback=boundary_setback,
                snap_distance=snap_distance,
                weld_tolerance=weld_tolerance,
                minimum_road_length=minimum_road_length,
                minimum_branch_spacing=minimum_branch_spacing,
                minimum_junction_spacing=minimum_junction_spacing,
                seed=seed,
                flow_geometry=flow_geometry,
                flow_direction=flow_direction,
                flow_weight=flow_weight,
                flow_strength=flow_strength,
                cross_field=cross_field,
                smooth_flow=smooth_flow,
            )
            next_graph >> graph_state.next
            next_tips >> tip_state.next
            next_step >> step_state.next
            next_count >> count_state.next

        with g.Frame("4. Store counters and publish geometry"):
            graph_result = (
                graph_state.result
                >> g.StoreNamedAttribute.point.integer(
                    name=GROWTH_STEP, value=step_state.result,
                )
                >> g.StoreNamedAttribute.point.integer(
                    name=ACCEPTED_SEGMENTS, value=count_state.result,
                )
            )
            tips_result = tip_state.result
            accepted_result = count_state.result
            graph_result >> road_graph_output
            tips_result >> tips_output
            (accepted_result > accepted_count) >> did_insert_output
            (
                g.DomainSize(tips_result, component="POINTCLOUD").o.point_count > 0
            ) >> has_tips_output
            g.SampleIndex.point.integer(
                graph_result, g.MeshIsland().o.island_count, 0,
            ).o.value >> component_output
            g.NamedAttribute.integer(ROAD_LEVEL).o.attribute >> road_level_output
            (g.VertexNeighbors().o.vertex_count >= 3) >> junction_output
