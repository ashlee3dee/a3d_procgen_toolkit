from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


# Below this length there is no reliable direction for a distance constraint.
LENGTH_EPSILON = 1.0e-8


class A3DXPBDDistanceConstraint(CustomGeometryGroup):
    _name = "A3D_XPBD Distance Constraint"
    _color_tag = "CONVERTER"
    _tree_properties = {"description": "Evaluates one XPBD distance constraint. Returns the multiplier increment and endpoint corrections without changing geometry. Lambda is accumulated across iterations and reset for each integration substep.", "default_group_node_width": 260}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        a = tree.inputs.vector("Position A", description="Current position of the first endpoint")
        b = tree.inputs.vector("Position B", description="Current position of the second endpoint")
        wa = tree.inputs.float("Inverse Mass A", 1.0, min_value=0.0, description="First endpoint inverse mass; zero makes it immobile")
        wb = tree.inputs.float("Inverse Mass B", 1.0, min_value=0.0, description="Second endpoint inverse mass; zero makes it immobile")
        rest = tree.inputs.float("Rest Length", 1.0, min_value=0.0, description="Target distance between endpoints")
        compliance = tree.inputs.float("Compliance", 0.0, min_value=0.0, description="Inverse spring stiffness in m/N; zero is a rigid distance constraint")
        dt = tree.inputs.float("Delta Time", 1.0 / 30.0, min_value=0.0, description="Actual integration substep duration in seconds")
        previous = tree.inputs.float("Lambda", 0.0, description="Total multiplier from earlier iterations of this integration substep")
        delta = tree.outputs.float("Delta Lambda", description="Multiplier increment; add it to Lambda after consistent relaxation")
        correction_a = tree.outputs.vector("Correction A", description="Position correction for endpoint A; relax by the same factor as Delta Lambda")
        correction_b = tree.outputs.vector("Correction B", description="Position correction for endpoint B; relax by the same factor as Delta Lambda")
        edge_delta = tree.outputs.vector("Edge Delta", description="Unit direction from B to A times Delta Lambda; multiply by endpoint inverse mass and orientation")

        with g.Frame("1. Distance error and endpoint inverse masses"):
            difference = a - b
            length = difference.length()
            direction = difference / length.max(LENGTH_EPSILON)
            error = length - rest.max(0.0)
            mass_a = wa.max(0.0)
            mass_b = wb.max(0.0)
            mass_sum = mass_a + mass_b

        with g.Frame("2. alpha = compliance / h squared"):
            alpha = compliance.max(0.0) / (dt * dt).max(1.0e-20)
            valid = (dt > 0.0) & (length > LENGTH_EPSILON) & (mass_sum > 0.0)

        with g.Frame("3. dLambda = (-C - alpha * Lambda) / (w + alpha)"):
            increment = valid.switch.float(0.0, (-error - alpha * previous) / (mass_sum + alpha).max(1.0e-20))
            displacement = direction * increment
            increment >> delta
            displacement >> edge_delta
            displacement * mass_a >> correction_a
            displacement * -mass_b >> correction_b
