from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DGoldenRatio(CustomGeometryGroup):
    _name = "A3D_Golden Ratio"
    _color_tag = "INPUT"
    _tree_properties = {"description": "Returns the golden ratio constant.", "default_group_node_width": 200}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        phi = tree.outputs.float("Phi", description="The golden ratio, approximately 1.618")

        (1.0 + g.Math.square_root(5.0)) / 2.0 >> phi