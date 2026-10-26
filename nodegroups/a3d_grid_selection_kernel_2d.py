from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from .a3d_coordinate_of_grid_index import A3DCoordinateOfGridIndex


class A3DGridSelectionKernel2D(CustomGeometryGroup):
    _name = "A3D_Grid Selection Kernel 2D"
    _color_tag = "CONVERTER"
    _tree_properties = {"description": "Selects a rectangular region of a two-dimensional grid."}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        resolution = tree.inputs.integer("Resolution", 32, min_value=1, description="Vertices per side of the Y-fast square grid")
        index = tree.inputs.integer("Index", 0, description="Index of the grid cell the kernel is positioned at")
        width = tree.inputs.integer("Width", 1, description="Width of the kernel in cells", min_value=0)
        height = tree.inputs.integer("Height", 1, description="Height of the kernel in cells", min_value=0)
        boolean = tree.outputs.boolean("Boolean", description="True for cells inside the kernel")

        with g.Frame("1. Decode the kernel origin and current grid point"):
            start = A3DCoordinateOfGridIndex(Resolution=resolution, Index=index)
            current = A3DCoordinateOfGridIndex(Resolution=resolution)
        with g.Frame("2. Half-open bounds select exactly Width * Height cells"):
            inside_x = (current.o.x >= start.o.x) & (current.o.x < start.o.x + width)
            inside_y = (current.o.y >= start.o.y) & (current.o.y < start.o.y + height)
            valid = (resolution > 0) & (index >= 0) & (index < resolution * resolution)
            (inside_x & inside_y & valid) >> boolean
