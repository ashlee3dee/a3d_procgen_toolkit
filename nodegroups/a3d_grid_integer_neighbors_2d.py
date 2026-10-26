from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from ._grid_builders import build_grid_neighbors


class A3DGridIntegerNeighbors2D(CustomGeometryGroup):
    _name = "A3D_Grid Integer Neighbors 2D"
    _color_tag = "INPUT"
    _tree_properties = {"description": "Samples a 3-by-3 neighborhood of integer values on a two-dimensional grid.", "default_group_node_width": 240}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        build_grid_neighbors(tree, "integer")
