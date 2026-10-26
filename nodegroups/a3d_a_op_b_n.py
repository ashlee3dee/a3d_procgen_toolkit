from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DAOpBN(CustomGeometryGroup):
    _name = "A3D_(A op B)^n"
    _color_tag = "CONVERTER"
    _tree_properties = {"description": "Combines two values with a math operation, then raises the result to a power.", "default_group_node_width": 180}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        operation = tree.inputs.menu("Operation", description="Type of operation to perform", optional_label=True)
        a = tree.inputs.float("A", 0.5, description="First operand", min_value=-10_000.0, max_value=10_000.0)
        b = tree.inputs.float("B", 0.5, description="Second operand", min_value=-10_000.0, max_value=10_000.0)
        exponent = tree.inputs.float("Exponent", 2.0, description="Power the result is raised to", min_value=-10_000.0, max_value=10_000.0)
        value = tree.outputs.float("Value", description="Result of the operation raised to the exponent")

        (
            g.MenuSwitch.float(operation, {"+": a + b, "-": a - b, "*": a * b, "/": a / b}).o.output ** exponent
            >> value
        )

        operation.default_value = "+"