from bpy.types import GeometryNodeTree
from nodebpy import TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DCoordinateOfLatticeIndex(CustomGeometryGroup):
    _name = "A3D_Coordinate of Lattice Index"
    _color_tag = "CONVERTER"
    _tree_properties = {"description": "Converts a flat lattice index into three-dimensional coordinates, with X varying fastest.", "default_group_node_width": 200}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        size_x = tree.inputs.integer("Size X", 2, description="Number of lattice points along X", min_value=1)
        size_y = tree.inputs.integer("Size Y", 2, description="Number of lattice points along Y", min_value=1)
        index = tree.inputs.integer("Index", 0, description="Flat index into the lattice", optional_label=True, default_input="INDEX")
        x = tree.outputs.integer("X", description="X coordinate in the lattice")
        y = tree.outputs.integer("Y", description="Y coordinate in the lattice")
        z = tree.outputs.integer("Z", description="Z coordinate in the lattice")

        index.modulo(size_x) >> x
        (index // size_x).modulo(size_y) >> y
        index // (size_x * size_y) >> z