from bpy.types import GeometryNodeTree
from nodebpy import TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DMidpointRangeToMinMax(CustomGeometryGroup):
    _name = "A3D_Midpoint Range to Min Max"
    _color_tag = "CONVERTER"
    _tree_properties = {"description": "Converts a midpoint and range into lower and upper bounds.", "default_group_node_width": 260}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        midpoint = tree.inputs.float("Midpoint", 0.5, description="Center of the range")
        range = tree.inputs.float("Range", 0.5, description="Total width of the range")
        min = tree.outputs.float("Min", description="Lower bound of the range")
        max = tree.outputs.float("Max", description="Upper bound of the range")

        midpoint + range >> max
        midpoint - range >> min