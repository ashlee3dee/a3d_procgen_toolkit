from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DDomainIndex(CustomGeometryGroup):
    _name = "A3D_Domain Index"
    _color_tag = "INPUT"
    _tree_properties = {"description": "Returns element indices evaluated on a geometry domain.", "default_group_node_width": 220}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        domain = tree.inputs.menu("Domain", description="Domain to evaluate Index Field on", optional_label=True)
        index = tree.outputs.integer("Index", description="Index of the selected Domain type.")

        index_1 = g.Index()
        (
            g.MenuSwitch.integer(domain, {"Point": index_1.o.index.point.evaluate(), "Edge": index_1.o.index.edge.evaluate(), "Face": index_1.o.index.face.evaluate(), "Face Corner": index_1.o.index.corner.evaluate(), "Spline": index_1.o.index.spline.evaluate(), "Instance": index_1.o.index.instance.evaluate(), "Layer": index_1.o.index.layer.evaluate()})
            >> index
        )

        domain.default_value = "Point"