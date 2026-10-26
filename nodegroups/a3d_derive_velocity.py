from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DDeriveVelocity(CustomGeometryGroup):
    _name = "A3D_Derive Velocity"
    _color_tag = "VECTOR"
    _tree_properties = {"description": "Computes damped displacement per step from current and previous positions, as used by Verlet integration.", "default_group_node_width": 220}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        previous_position = tree.inputs.vector("Previous Position", (0.0, 0.0, 0.0), description="Position on the previous step", min_value=-10_000.0, max_value=10_000.0, hide_value=True)
        position = tree.inputs.vector("Position", (0.0, 0.0, 0.0), description="Current position", min_value=-10_000.0, max_value=10_000.0, hide_value=True, default_input="POSITION")
        damping = tree.inputs.float("Damping", 0.0, min_value=0.0, max_value=1.0, description="Fraction of displacement removed: zero keeps all motion, one removes it")
        vector = tree.outputs.vector("Vector", description="Damped displacement per step, (Position - Previous Position) * (1 - Damping). Divide by elapsed seconds for velocity per second")

        with g.Frame("1. Damped displacement per step (Verlet motion)"):
            (position - previous_position) * (1.0 - damping) >> vector
