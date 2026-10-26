from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DSelfTransform(CustomGeometryGroup):
    _name = "A3D_Self Transform"
    _color_tag = "GEOMETRY"
    _tree_properties = {"description": "Applies the host object's transform or its inverse to geometry."}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        geometry = tree.inputs.geometry("Geometry", description="Geometry to transform")
        invert = tree.inputs.boolean("Invert", True, description="Apply the inverse of the transform instead")
        geometry_1 = tree.outputs.geometry("Geometry", description="Transformed geometry")

        object_info = g.ObjectInfo(object=g.SelfObject())
        (
            geometry
            >> g.TransformGeometry(transform=invert.switch.matrix(object_info.o.transform, object_info.o.transform.invert()), mode="Matrix")
            >> geometry_1
        )