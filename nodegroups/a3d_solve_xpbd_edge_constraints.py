from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from .a3d_xpbd_distance_constraint import A3DXPBDDistanceConstraint


# Reserved temporary attributes are removed before returning geometry.
PREFIX = "_a3d_xpbd_edge_"
MASS, REST, ALPHA, LAMBDA, DELTA = (PREFIX + name for name in ("mass", "rest", "compliance", "lambda", "delta"))


class A3DSolveXPBDEdgeConstraints(CustomGeometryGroup):
    _name = "A3D_Solve XPBD Edge Constraints"
    _color_tag = "GEOMETRY"
    _tree_properties = {"description": "Solves mesh distance constraints with XPBD compliance and one accumulated multiplier per edge. Multipliers reset on each call, so call once per integration substep. Jacobi relaxation scales both multiplier and position increments by the inverse maximum vertex degree. Temporary attributes use the reserved _a3d_xpbd_edge_ prefix.", "default_group_node_width": 260}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        geometry = tree.inputs.geometry("Geometry", description="Mesh whose topology stays fixed during the constraint solve")
        iterations = tree.inputs.integer("Iterations", 1, min_value=0, description="Jacobi constraint iterations; multipliers persist between these iterations")
        dt = tree.inputs.float("Delta Time", 1.0 / 30.0, min_value=0.0, description="Integration substep duration in seconds")
        inverse_mass = tree.inputs.float("Inverse Mass", 1.0, min_value=0.0, description="Point field of inverse masses; zero fixes a point")
        rest = tree.inputs.float("Rest Length", 1.0, min_value=0.0, description="Edge field of target lengths, evaluated before the iteration loop")
        compliance = tree.inputs.float("Compliance", 0.0, min_value=0.0, description="Edge field of inverse spring stiffness; zero is rigid")
        result = tree.outputs.geometry("Geometry", description="Mesh after XPBD distance-constraint iterations, without temporary named attributes")
        multiplier = tree.outputs.float("Lambda", description="Edge field of total constraint multipliers from the final iteration, on the returned mesh")

        def attribute_float(name):
            return g.NamedAttribute.float(name).o.attribute

        with g.Frame("1. Store field inputs and reset edge multipliers"):
            prepared = g.StoreNamedAttribute.point.float(geometry, name=MASS, value=inverse_mass.max(0.0))
            prepared = g.StoreNamedAttribute.edge.float(prepared, name=REST, value=rest.max(0.0))
            prepared = g.StoreNamedAttribute.edge.float(prepared, name=ALPHA, value=compliance.max(0.0))
            prepared = g.StoreNamedAttribute.edge.float(prepared, name=LAMBDA, value=0.0)
            max_degree = g.AttributeStatistic.point.float(geometry, attribute=g.EdgesOfVertex().o.total).o.max
            relaxation = 1.0 / max_degree.max(1.0)

        with g.Frame("2. Carry mesh and edge multipliers between iterations"):
            zone = g.RepeatZone(iterations)
            state = zone.items.geometry(prepared, "Geometry")

        with g.Frame("3. Evaluate all edges from the same position snapshot"):
            endpoints = g.EdgeVertices()
            constraint = A3DXPBDDistanceConstraint(**{
                "Position A": endpoints.o.position_1, "Position B": endpoints.o.position_2,
                "Inverse Mass A": attribute_float(MASS).point.at(endpoints.o.vertex_index_1),
                "Inverse Mass B": attribute_float(MASS).point.at(endpoints.o.vertex_index_2),
                "Rest Length": attribute_float(REST), "Compliance": attribute_float(ALPHA),
                "Delta Time": dt, "Lambda": attribute_float(LAMBDA),
            })
            deltas = g.StoreNamedAttribute.edge.vector(state.current, name=DELTA, value=constraint.o.edge_delta * relaxation)
            updated = g.StoreNamedAttribute.edge.float(deltas, name=LAMBDA, value=attribute_float(LAMBDA) + constraint.o.delta_lambda * relaxation)

        with g.Frame("4. Gather signed incident edge increments at each point"):
            gather = g.RepeatZone(g.FloatToInteger(float=max_degree))
            total = gather.items.vector(name="Correction")
            incident = g.EdgesOfVertex(sort_index=gather.iteration)
            endpoints = g.EdgeVertices()
            edge_index = incident.o.edge_index
            is_a = g.Index().o.index == endpoints.o.vertex_index_1.edge.at(edge_index)
            edge_delta = g.NamedAttribute.vector(DELTA).o.attribute.edge.at(edge_index)
            signed_delta = is_a.switch.vector(edge_delta * -1.0, edge_delta)
            has_edge = gather.iteration < incident.o.total
            has_edge.switch.vector(total.current, total.current + signed_delta) >> total.next
            g.SetPosition(geometry=updated, offset=total.result * attribute_float(MASS)) >> state.next

        with g.Frame("5. Expose multipliers and remove temporary attributes"):
            captured = g.CaptureAttribute.edge(geometry=state.result)
            final_lambda = captured.items.float(attribute_float(LAMBDA), "Lambda")
            cleaned = captured.o.geometry
            for name in (MASS, REST, ALPHA, LAMBDA, DELTA):
                cleaned = g.RemoveNamedAttribute(geometry=cleaned, name=name)
            cleaned >> result
            final_lambda.output >> multiplier
