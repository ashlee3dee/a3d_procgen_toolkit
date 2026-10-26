from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DCoordinateOfGridIndex(CustomGeometryGroup):
    _name = "A3D_Coordinate of Grid Index"
    _color_tag = "CONVERTER"
    _tree_properties = {"description": "Converts a flat square-grid index into coordinates with Y varying fastest, matching Blender Grid."}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        resolution = tree.inputs.integer("Resolution", 1, min_value=1, description="Vertices per side of the square grid; Y varies fastest")
        index = tree.inputs.integer("Index", 0, description="Flat index into the grid", optional_label=True, default_input="INDEX")
        x = tree.outputs.integer("X", description="X coordinate in the grid")
        y = tree.outputs.integer("Y", description="Y coordinate in the grid")

        with g.Frame("1. Decode Y-fast square-grid coordinates"):
            safe_resolution = g.IntegerMath.maximum(resolution, 1).o.value
            index.modulo(safe_resolution) >> y
            index // safe_resolution >> x
