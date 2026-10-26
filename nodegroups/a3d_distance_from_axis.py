from bpy.types import GeometryNodeTree
from nodebpy import TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DDistanceFromAxis(CustomGeometryGroup):
    _name = "A3D_Distance From Axis"
    _color_tag = "VECTOR"
    _tree_properties = {"description": "Computes the perpendicular distance from a position to an infinite axis.", "default_group_node_width": 220}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        position = tree.inputs.vector("Position", (0.0, 0.0, 0.0), description="Position to measure from", min_value=-10_000.0, max_value=10_000.0, structure_type="FIELD", default_input="POSITION")
        origin = tree.inputs.vector("Origin", (0.0, 0.0, 0.0), description="Point on the axis", min_value=-10_000.0, max_value=10_000.0)
        axis = tree.inputs.vector("Axis", (0.0, 0.0, 0.0), description="Direction of the axis", min_value=-10_000.0, max_value=10_000.0)
        distance = tree.outputs.float("Distance", description="Perpendicular distance from the position to the axis")

        vector_math = position - origin
        vector_math_1 = axis.normalize()
        (vector_math - vector_math_1 * vector_math.dot(vector_math_1)).length() >> distance