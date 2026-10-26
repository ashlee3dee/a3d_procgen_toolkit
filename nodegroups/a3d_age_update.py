from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from ._domain_builders import store_float_by_domain, delete_by_domain


class A3DAgeUpdate(CustomGeometryGroup):
    _name = "A3D_Age Update"
    _color_tag = "GEOMETRY"
    _tree_properties = {"description": "Advances the stored age of geometry elements by elapsed time.", "default_group_node_width": 160}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        geometry = tree.inputs.geometry("Geometry", description="Geometry to update the age attribute on")
        selection = tree.inputs.boolean("Selection", True, description="Elements to age", hide_value=True)
        delta_time = tree.inputs.float("Delta Time", 0.0, description="Amount of time added to age")
        domain = tree.inputs.menu("Domain", description="Domain the age attribute is stored on", optional_label=True)
        geometry_1 = tree.outputs.geometry("Geometry", description="Geometry with the age attribute updated")

        with g.Frame("1. Age advances by Delta Time"):
            age = delta_time + g.NamedAttribute.float("age").o.attribute
        store_float_by_domain(geometry, selection, domain, "age", age, step=2) >> geometry_1

        domain.default_value = "Point"
