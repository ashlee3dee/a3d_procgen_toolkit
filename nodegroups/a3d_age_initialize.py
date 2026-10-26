from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from ._domain_builders import store_float_by_domain, delete_by_domain


class A3DAgeInitialize(CustomGeometryGroup):
    _name = "A3D_Age Initialize"
    _color_tag = "GEOMETRY"
    _tree_properties = {"description": "Stores the maximum lifetime of geometry elements for age-based culling.", "default_group_node_width": 160}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        geometry = tree.inputs.geometry("Geometry", description="Geometry to store the max_age attribute on")
        selection = tree.inputs.boolean("Selection", True, description="Elements to initialize", hide_value=True)
        domain = tree.inputs.menu("Domain", description="Domain to store max_age on", optional_label=True)
        max_age = tree.inputs.float("Max Age", 0.0, description="Age at which an element is considered expired")
        geometry_1 = tree.outputs.geometry("Geometry", description="Geometry with the max_age attribute stored")

        store_float_by_domain(geometry, selection, domain, "max_age", max_age) >> geometry_1

        domain.default_value = "Point"
