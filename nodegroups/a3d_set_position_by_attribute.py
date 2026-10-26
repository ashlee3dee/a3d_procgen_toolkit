from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DSetPositionByAttribute(CustomGeometryGroup):
    _name = "A3D_Set Position by Attribute"
    _color_tag = "GEOMETRY"
    _tree_properties = {"description": "Sets mesh vertex positions from a named vector attribute.", "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        mesh = tree.inputs.geometry("Mesh", description="Mesh whose point positions are replaced")
        attribute = tree.inputs.string("Attribute", "UVMap", description="Name of the vector attribute to use as positions")
        geometry = tree.outputs.geometry("Geometry", description="Geometry with positions set from the attribute")

        named_attribute = g.NamedAttribute.vector(attribute)
        (
            mesh
            >> g.SetPosition(selection=named_attribute.o.exists, position=named_attribute.o.attribute)
            >> geometry
        )