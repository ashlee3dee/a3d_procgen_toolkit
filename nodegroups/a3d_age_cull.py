from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from ._domain_builders import store_float_by_domain, delete_by_domain


class A3DAgeCull(CustomGeometryGroup):
    _name = "A3D_Age Cull"
    _color_tag = "GEOMETRY"
    _tree_properties = {"description": "Deletes geometry elements whose age has reached their stored maximum lifetime.", "default_group_node_width": 160}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        geometry = tree.inputs.geometry("Geometry", description="Geometry to remove expired elements from")
        selection = tree.inputs.boolean("Selection", True, description="Elements that can be culled", hide_value=True)
        domain = tree.inputs.menu("Domain", description="Domain to cull on", optional_label=True)
        geometry_1 = tree.outputs.geometry("Geometry", description="Geometry with expired elements removed")

        with g.Frame("1. Has the selected element reached its maximum age?"):
            expired = selection & (g.NamedAttribute.float("age").o.attribute >= g.NamedAttribute.float("max_age").o.attribute)
        delete_by_domain(geometry, expired, domain, step=2) >> geometry_1

        domain.default_value = "Point"
