from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from .a3d_coordinate_of_grid_index import A3DCoordinateOfGridIndex
from .a3d_index_of_grid_coordinate import A3DIndexOfGridCoordinate


class A3DBooleanGridCheck(CustomGeometryGroup):
    _name = "A3D_Boolean Grid Check"
    _color_tag = "CONVERTER"
    _tree_properties = {"description": "Tests whether any boolean value is true within a rectangular grid region."}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        index = tree.inputs.integer("Index", 0, description="Index of the grid cell the sub-region is positioned at")
        width = tree.inputs.integer("Width", 0, min_value=0, description="Number of columns along X; zero gives an empty region")
        height = tree.inputs.integer("Height", 0, min_value=0, description="Number of rows along Y; zero gives an empty region")
        boolean = tree.inputs.boolean("Boolean", False, description="Boolean value to test", hide_value=True)
        resolution = tree.inputs.integer("Resolution", 32, min_value=1, description="Vertices per side of the Y-fast square grid")
        boolean_1 = tree.outputs.boolean("Boolean", description="Result of the test over the sub-region")

        with g.Frame("1. Visit Height rows and Width columns"):
            repeat_zone = g.RepeatZone(height)
            boolean_2 = repeat_zone.items.boolean(name="Any Row")
            repeat_zone_1 = g.RepeatZone(width)
            boolean_3 = repeat_zone_1.items.boolean(name="Any Column")
        with g.Frame("2. Read only coordinates inside the square grid"):
            start = A3DCoordinateOfGridIndex(Resolution=resolution, Index=index)
            cell = A3DIndexOfGridCoordinate(
                Resolution=resolution,
                X=start.o.x + repeat_zone_1.iteration,
                Y=start.o.y + repeat_zone.iteration,
            )
            hit = boolean.point.at(cell.o.index) & cell.o.in_bounds
        with g.Frame("3. Reduce columns, then rows; empty regions are false"):
            (hit | boolean_3.current) >> boolean_3.next
            (boolean_2.current | boolean_3.result) >> boolean_2.next
            valid_start = (resolution > 0) & (index >= 0) & (index < resolution * resolution)
            valid_start.switch.boolean(False, boolean_2.result) >> boolean_1
