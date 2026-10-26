from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DANOpBN(CustomGeometryGroup):
    _name = "A3D_A^n op B^n"
    _color_tag = "CONVERTER"
    _tree_properties = {"description": "Raises two values to a power before combining them with a math operation.", "node_tool_idname": "geometry.a3d_a_b_", "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        operation = tree.inputs.menu("Operation", description="Type of operation to perform", optional_label=True)
        a = tree.inputs.float("A", 0.5, description="First operand, raised to the exponent", min_value=-10_000.0, max_value=10_000.0)
        b = tree.inputs.float("B", 0.5, description="Second operand, raised to the exponent", min_value=-10_000.0, max_value=10_000.0)
        exponent = tree.inputs.float("Exponent", 2.0, description="Power A and B are raised to", min_value=-10_000.0, max_value=10_000.0)
        value = tree.outputs.float("Value", description="Result of the operation")

        math_1 = a ** exponent
        math_2 = b ** exponent
        (
            g.MenuSwitch.float(operation, {"+": math_1 + math_2, "-": math_1 - math_2, "*": math_1 * math_2, "/": math_1 / math_2})
            >> value
        )

        operation.default_value = "+"