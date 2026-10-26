from bpy.types import GeometryNodeTree
from nodebpy import TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DCotangent(CustomGeometryGroup):
    _name = "A3D_Cotangent"
    _color_tag = "CONVERTER"
    _tree_properties = {"description": "Computes the cotangent of an angle in radians."}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        value = tree.inputs.float("Value", 0.0, description="Angle in radians")
        value_1 = tree.outputs.float("Value", description="Cotangent of the angle")

        value.cos() / value.sin() >> value_1