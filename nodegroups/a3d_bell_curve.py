import math
from bpy.types import GeometryNodeTree
from nodebpy import TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DBellCurve(CustomGeometryGroup):
    _name = "A3D_Bell Curve"
    _color_tag = "CONVERTER"
    _tree_properties = {"description": "Evaluates a Gaussian bell curve.", "default_group_node_width": 200}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        value = tree.inputs.float("Value", 0.5, description="Value to evaluate the curve at", min_value=-10_000.0, max_value=10_000.0)
        mean = tree.inputs.float("Mean", 0.5, description="Center (peak) of the curve", min_value=-10_000.0, max_value=10_000.0)
        standard_deviation = tree.inputs.float("Standard Deviation", 0.5, description="Width of the curve", min_value=-10_000.0, max_value=10_000.0)
        value_1 = tree.outputs.float("Value", description="Height of the curve at the input value")

        (
            math.e ** ((value - mean) ** 2.0 * -1.0 / (2.0 * standard_deviation ** 2.0))
            >> value_1
        )