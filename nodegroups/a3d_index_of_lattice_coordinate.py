from bpy.types import GeometryNodeTree
from nodebpy import TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DIndexOfLatticeCoordinate(CustomGeometryGroup):
    _name = "A3D_Index of Lattice Coordinate"
    _color_tag = "CONVERTER"
    _tree_properties = {"description": "Converts three-dimensional lattice coordinates into a flat index, with X varying fastest.", "default_group_node_width": 200}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        size_x = tree.inputs.integer("Size X", 2, description="Number of lattice points along X", min_value=1)
        size_y = tree.inputs.integer("Size Y", 2, description="Number of lattice points along Y", min_value=1)
        size_z = tree.inputs.integer("Size Z", 2, description="Number of lattice points along Z", min_value=1)
        x = tree.inputs.integer("X", 0, description="X coordinate in the lattice")
        y = tree.inputs.integer("Y", 0, description="Y coordinate in the lattice")
        z = tree.inputs.integer("Z", 0, description="Z coordinate in the lattice")
        index = tree.outputs.integer("Index", description="Flat index of the coordinate")
        in_bounds = tree.outputs.boolean("In Bounds", description="True if the coordinate is inside the lattice")

        (
            ((x >= 0) & (x < size_x) & (y >= 0) & (y < size_y) & (z >= 0) & (z < size_z))
            >> in_bounds
        )
        x + size_x * (y + size_y * z) >> index