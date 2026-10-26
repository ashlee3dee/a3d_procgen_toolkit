from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DLargestIsland(CustomGeometryGroup):
    _name = "A3D_Largest Island"
    _color_tag = "INPUT"
    _tree_properties = {"description": "Selects the largest connected mesh island.", "default_group_node_width": 220}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        boolean = tree.outputs.boolean("Boolean", description="Is the largest mesh island")

        accumulate_field = g.AccumulateField.face.integer(group_index=g.MeshIsland().o.island_index)
        compare = g.Compare.float.less_than(accumulate_field.o.total, accumulate_field.o.total.point.max())
        ~compare.o.result >> boolean