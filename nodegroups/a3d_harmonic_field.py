from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DHarmonicField(CustomGeometryGroup):
    _name = "A3D_Harmonic Field"
    _color_tag = "GEOMETRY"
    _tree_properties = {"description": "Diffuses a scalar field across a mesh between source and sink points.", "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        mesh = tree.inputs.geometry("Mesh", description="Mesh to propagate the value across")
        starting_value = tree.inputs.float("Starting Value", 0.5, description="Value assigned at the sources")
        iterations = tree.inputs.integer("Iterations", 32, description="Number of propagation iterations", min_value=0)
        sinks = tree.inputs.boolean("Sinks", False, description="Points the value flows toward", hide_value=True, structure_type="FIELD")
        sources = tree.inputs.boolean("Sources", False, description="Points the value flows from", hide_value=True, structure_type="FIELD")
        mesh_1 = tree.outputs.geometry("Mesh", description="Mesh with the propagated value")
        gradient = tree.outputs.float("Gradient", description="Gradient of the propagated field")

        named_attribute = g.NamedAttribute.float("phi")
        repeat_zone = g.RepeatZone(iterations)
        geometry = repeat_zone.items.geometry("Geometry", g.StoreNamedAttribute.point.float(mesh, name="phi", value=starting_value))
        store_named_attribute = (
            g.StoreNamedAttribute.point.float(geometry.current, name="phi", value=g.BlurAttribute.float(g.NamedAttribute.float("phi").o.attribute))
            >> g.StoreNamedAttribute.point.float(selection=sinks, name="phi")
            >> g.StoreNamedAttribute.point.float(selection=sources, name="phi", value=1.0)
        )
        store_named_attribute >> geometry.next

        geometry.result >> mesh_1
        named_attribute >> gradient