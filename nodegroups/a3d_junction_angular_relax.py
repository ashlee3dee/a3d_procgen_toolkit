"""Move a planar embedded road graph to reduce sharp junction angles.

nodebpy source only: defining this class does not build a Blender node tree.

The input should be an edge network (mesh vertices and edges; faces are
preserved but not considered by the angular objective). The output keeps the
same mesh vertices/edges while moving their XY coordinates. Z is preserved.

Two oriented rays are constructed per original edge at every iteration.
Rays are sorted by origin vertex, then cyclically by angle. Acute angular
sectors create equal-and-opposite force contributions at each ray's origin
and other endpoint. Accumulation over all rays produces one displacement
per original mesh vertex. A Repeat Zone applies the changes iteratively.

This is an iterative LOCAL optimizer, not a constrained graph embedding
solver: edge crossings, global minima, and achievement of an infeasible
minimum angle are not guaranteed to be resolved/prevented.

Shared construction kernels run inline in this node tree.
"""

import math

from bpy.types import GeometryNodeTree
from nodebpy import TreeBuilder, geometry as g
from nodebpy.builder import CustomGeometryGroup
from ._graph_builders import angular_rays
from .a3d_accumulate_to_index import A3DAccumulateToIndex


# Temporary attribute names are prefixed to avoid collisions with typical
# existing road-network attributes. These are removed from the result.
_ORIGINAL = "_a3d_ja_original"
_O = "_a3d_ja_origin"
_N = "_a3d_ja_neighbor"
_ANGLE = "_a3d_ja_angle"
_DIR = "_a3d_ja_direction"
_LENGTH = "_a3d_ja_length"
_ERROR = "_a3d_ja_error"
_TARGET = "_a3d_ja_target"
_FORCE = "_a3d_ja_force"
_WEIGHT = "_a3d_ja_weight"
_SEED = "_a3d_ja_seed"
_SUM_FORCE = "_a3d_ja_sum_force"
_SUM_WEIGHT = "_a3d_ja_sum_weight"


def _attr_i(name):
    return g.NamedAttribute.integer(name).o.attribute


def _attr_f(name):
    return g.NamedAttribute.float(name).o.attribute


def _attr_v(name):
    return g.NamedAttribute.vector(name).o.attribute


def _attr_b(name):
    return g.NamedAttribute.boolean(name).o.attribute


def _xy(vector):
    """Drop Z so angles and displacement are computed only in the XY plane."""
    return g.CombineXYZ(x=vector.x, y=vector.y, z=0.0).o.vector


def _make_sorted_rays(mesh, edge_count):
    """Create sorted rays inline, retaining the optimizer's attribute schema."""
    return angular_rays(mesh, {"origin": _O, "target": _N, "angle": _ANGLE, "direction": _DIR, "length": _LENGTH, "seed": _SEED}, minimum_length=0.0001)


def _per_ray_force(sorted_rays, minimum_angle, equalization):
    """Return (ray geometry carrying error, force, and scalar weight)."""
    with g.Frame("Calculate angular gaps and sector deficits"):
        origin = _attr_i(_O)
        counts = g.AccumulateField.point.integer(value=1, group_index=origin)
        degree = counts.o.total
        ordinal = counts.o.trailing
        ray_index = g.Index()
        first = ray_index - ordinal
        last = first + degree - 1

        next_index = (ordinal + 1 >= degree).switch.integer(
            ray_index + 1, first
        )
        previous_index = (ordinal == 0).switch.integer(
            ray_index - 1, last
        )

        angle = _attr_f(_ANGLE)
        next_angle = g.SampleIndex.point.float(
            sorted_rays, _attr_f(_ANGLE), next_index
        ).o.value
        # Use an explicit final-to-first wrap, not modulo: for coincident
        # directions, one sector must be 2*pi instead of both being zero.
        gap = (ordinal + 1 >= degree).switch.float(
            next_angle - angle, next_angle + 2.0 * math.pi - angle
        )

        # Keep a float-typed denominator without relying on IntegerSocket.max
        # or an explicit integer-to-float cast. Geometry Nodes automatically
        # converts ``degree`` when linked into the Float Switch input.
        safe_degree = (degree >= 2).switch.float(2.0, degree)
        # Cap the requested minimum at what is possible for this degree.
        ideal = (2.0 * math.pi) / safe_degree
        allowed_min = minimum_angle.min(ideal * 0.999)
        sharp_deficit = (allowed_min - gap).max(0.0)
        equalization_deficit = equalization * (ideal - gap)
        error = (degree >= 2).switch.float(
            0.0, sharp_deficit + equalization_deficit
        )

        error_rays = g.StoreNamedAttribute.point.float(
            sorted_rays, name=_ERROR, value=error
        )
        previous_error = g.SampleIndex.point.float(
            error_rays, _attr_f(_ERROR), previous_index
        ).o.value

    with g.Frame("Angular gradient: equal and opposite edge-end forces"):
        d = _attr_v(_DIR)
        length = _attr_f(_LENGTH)
        length_sq = (length * length).max(0.00000001)
        valid = (length > 0.0001) & (degree >= 2)
        inv_length_sq = valid.switch.float(0.0, 1.0 / length_sq)
        perpendicular = g.CombineXYZ(x=-d.y, y=d.x, z=0.0).o.vector

        # Exact negative gradient of 0.5*sum(max(0,min-gap)^2),
        # plus a weighted equalization term (before scalar preconditioning).
        # The force at the neighboring vertex has this sign; force at the
        # origin is its negative. (perpendicular / length^2 = J(u)/length.)
        push = perpendicular * ((previous_error - _attr_f(_ERROR)) * inv_length_sq)
        error_rays = (
            g.StoreNamedAttribute.point.vector(error_rays, name=_FORCE, value=push)
            >> g.StoreNamedAttribute.point.float(name=_WEIGHT, value=inv_length_sq)
        )
    return error_rays


def _collect_vertex_forces(rays, point_count):
    """Accumulate signed endpoint contributions, including zero-force vertices."""
    with g.Frame("Scatter equal and opposite ray forces to graph vertices"):
        origins = rays >> g.StoreNamedAttribute.point.integer(name=_TARGET, value=_attr_i(_O)) >> g.StoreNamedAttribute.point.vector(name=_FORCE, value=-_attr_v(_FORCE))
        neighbors = g.StoreNamedAttribute.point.integer(rays, name=_TARGET, value=_attr_i(_N))
        contributions = g.JoinGeometry(geometry=(origins, neighbors))
        totals = A3DAccumulateToIndex(Contributions=contributions, **{"Target Index": _attr_i(_TARGET)}, Vector=_attr_v(_FORCE), Value=_attr_f(_WEIGHT), Count=point_count)
        return totals.o.points >> g.StoreNamedAttribute.point.vector(name=_SUM_FORCE, value=totals.o.vector) >> g.StoreNamedAttribute.point.float(name=_SUM_WEIGHT, value=totals.o.value)


def _position_step(mesh, force_points, strength, max_step_fraction, anchor, pin_endpoints):
    """Use diagonal preconditioning plus a local geometric step-size cap."""
    with g.Frame("Convert vertex gradients into constrained XY displacements"):
        index = g.Index()
        force = g.SampleIndex.point.vector(
            force_points, _attr_v(_SUM_FORCE), index
        ).o.value
        weight = g.SampleIndex.point.float(
            force_points, _attr_f(_SUM_WEIGHT), index
        ).o.value
        current_pos = g.Position().o.position
        original_pos = _attr_v(_ORIGINAL)

        # Each edge contributes 1/length^2 to its two endpoints. Dividing
        # by the total stabilizes behavior under global network scaling.
        angular_step = force / weight.max(0.00000001)
        return_step = _xy(original_pos - current_pos) * anchor
        desired = (angular_step + return_step) * strength

        edge_vertices = g.EdgeVertices()
        edge_delta = _xy(edge_vertices.o.position_2 - edge_vertices.o.position_1)
        edge_length = edge_delta.length()
        incident = g.EdgesOfVertex(
            vertex_index=index, weights=edge_length, sort_index=0
        )
        shortest_length = g.SampleIndex.edge.float(
            mesh, edge_length, incident.o.edge_index
        ).o.value
        max_step = shortest_length * max_step_fraction
        capped_step = desired.normalize() * desired.length().min(max_step)
        move = (incident.o.total > 0).switch.vector(
            (0.0, 0.0, 0.0), capped_step
        )
        move = (pin_endpoints & (incident.o.total <= 1)).switch.vector(
            move, (0.0, 0.0, 0.0)
        )
        return g.SetPosition(geometry=mesh, offset=move)


class A3DJunctionAngularRelax(CustomGeometryGroup):
    _name = "A3D_Junction Angular Relax"
    _color_tag = "GEOMETRY"
    _tree_properties = {
        "description": (
            "Moves road-network vertices to widen sharp junction angles while preserving connectivity and height."
        ),
        "default_group_node_width": 240,
    }

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        mesh = tree.inputs.geometry(
            "Mesh", description="Undirected road network: mesh edges and vertices"
        )
        iterations = tree.inputs.integer(
            "Iterations", 20, min_value=0, max_value=200,
            description="Number of vertex-position relaxation steps",
        )
        minimum_angle = tree.inputs.float(
            "Minimum Angle", math.radians(35), min_value=0.0,
            max_value=math.pi, subtype="ANGLE",
            description="XY angular gap target (locally capped by junction degree)",
        )
        strength = tree.inputs.float(
            "Strength", 0.25, min_value=0.0, max_value=1.0,
            description="Damped angular-gradient displacement per iteration",
        )
        equalization = tree.inputs.float(
            "Equalization", 0.05, min_value=0.0, max_value=1.0,
            description="Secondary pressure toward evenly spaced incident edges",
        )
        max_step_fraction = tree.inputs.float(
            "Maximum Step", 0.1, min_value=0.0, max_value=0.5,
            description="Maximum movement each step relative to shortest incident XY edge",
        )
        anchor = tree.inputs.float(
            "Anchor", 0.05, min_value=0.0, max_value=1.0,
            description="Pull vertices back toward their original XY positions",
        )
        pin_endpoints = tree.inputs.boolean(
            "Pin Endpoints", True,
            description="Keep vertices of degree 0 or 1 fixed",
        )
        output_mesh = tree.outputs.geometry(
            "Mesh", description="Input mesh with updated XY vertex positions"
        )

        with g.Frame("1. Capture the rest positions and initialize relaxation"):
            original = g.StoreNamedAttribute.point.vector(
                mesh, name=_ORIGINAL, value=g.Position().o.position
            )
            sizes = g.DomainSize(geometry=original, component="MESH")
            repeat = g.RepeatZone(iterations)
            state = repeat.items.geometry("Mesh", original)

        with g.Frame("2. Relax junction directions while preserving topology"):
            # Every helper runs inside the active CustomGeometryGroup build context.
            rays = _make_sorted_rays(state.current, sizes.o.edge_count)
            rays = _per_ray_force(rays, minimum_angle, equalization)
            forces = _collect_vertex_forces(rays, sizes.o.point_count)
            updated = _position_step(
                state.current, forces, strength, max_step_fraction,
                anchor, pin_endpoints,
            )
            updated >> state.next

        with g.Frame("3. Remove internal state and publish the mesh"):
            g.RemoveNamedAttribute(
                geometry=state.result, name=_ORIGINAL
            ) >> output_mesh
