from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DIntegerClamp(CustomGeometryGroup):
    _name = "A3D_Integer Clamp"
    _color_tag = "CONVERTER"
    _tree_properties = {"description": "Clamps an integer between lower and upper bounds.", "default_group_node_width": 200}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        value = tree.inputs.integer("Value", 0, description="Value to clamp")
        min = tree.inputs.integer("Min", 0, description="Minimum allowed value")
        max = tree.inputs.integer("Max", 0, description="Maximum allowed value")
        value_1 = tree.outputs.integer("Value", description="Clamped value")

        g.Math.maximum(value, min).o.value.min(max) >> value_1