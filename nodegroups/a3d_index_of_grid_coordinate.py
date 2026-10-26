from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DIndexOfGridCoordinate(CustomGeometryGroup):
    _name = "A3D_Index of Grid Coordinate"
    _color_tag = "CONVERTER"
    _tree_properties = {"description": "Converts square-grid coordinates into a flat index with Y varying fastest, matching Blender Grid."}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        resolution = tree.inputs.integer("Resolution", 1, min_value=1, description="Vertices per side of the square grid; Y varies fastest")
        x = tree.inputs.integer("X", 0, description="X coordinate in the grid")
        y = tree.inputs.integer("Y", 0, description="Y coordinate in the grid")
        index = tree.outputs.integer("Index", description="Flat index of the coordinate")
        in_bounds = tree.outputs.boolean("In Bounds", description="True if the coordinate is inside the grid")

        with g.Frame("1. Check both coordinates against the square grid"):
            ((resolution > 0) & (x >= 0) & (y >= 0) & (x < resolution) & (y < resolution)) >> in_bounds
        with g.Frame("2. Flatten coordinates: index = X * Resolution + Y"):
            y + x * resolution >> index
