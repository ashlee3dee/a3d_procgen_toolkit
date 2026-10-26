from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DAngleToVector(CustomGeometryGroup):
    _name = "A3D_Angle to Vector"
    _color_tag = "VECTOR"
    _tree_properties = {"description": "Converts an angle in radians into a unit direction vector in the XY plane.", "default_group_node_width": 200}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        angle = tree.inputs.float("Angle", 0.0, description="Angle in radians", subtype="ANGLE")
        vector = tree.outputs.vector("Vector", description="Unit direction vector for the angle", subtype="XYZ")

        g.CombineXYZ(x=angle.cos(), y=angle.sin()).o.vector.normalize() >> vector