from bpy.types import GeometryNodeTree
from nodebpy import TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from ._grid_builders import build_grid_neighbors


class A3DGridVectorNeighbors2D(CustomGeometryGroup):
    _name = "A3D_Grid Vector Neighbors 2D"
    _color_tag = "INPUT"
    _tree_properties = {"description": "Samples a 3-by-3 neighborhood of vectors on a two-dimensional grid.", "default_group_node_width": 220}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        build_grid_neighbors(tree, "vector")
