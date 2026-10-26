from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from .a3d_coordinate_of_lattice_index import A3DCoordinateOfLatticeIndex


class A3DPointLattice(CustomGeometryGroup):
    _name = "A3D_Point Lattice"
    _color_tag = "GEOMETRY"
    _tree_properties = {"description": "Generates a regular three-dimensional point lattice covering a bounding box, with X varying fastest.", "default_group_node_width": 200}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        min = tree.inputs.vector("Min", (-1.0, -1.0, -1.0), description="Lower corner of the box covered by the lattice", structure_type="SINGLE", force_non_field=True)
        max = tree.inputs.vector("Max", (1.0, 1.0, 1.0), description="Upper corner of the box covered by the lattice", structure_type="SINGLE", force_non_field=True)
        cell_size = tree.inputs.float("Cell Size", 0.1, description="Distance between neighboring lattice points", min_value=0.0001, structure_type="SINGLE", subtype="DISTANCE", force_non_field=True)
        points = tree.outputs.geometry("Points", description="Lattice points")
        size_x = tree.outputs.integer("Size X", description="Number of lattice points along X")
        size_y = tree.outputs.integer("Size Y", description="Number of lattice points along Y")
        size_z = tree.outputs.integer("Size Z", description="Number of lattice points along Z")

        vector = g.VectorMath.ceil(g.VectorMath.maximum(max - min).o.vector / cell_size).o.vector
        integer_math = g.IntegerMath.maximum(g.FloatToInteger(float=vector.x), 1).o.value + 1
        integer_math_1 = g.IntegerMath.maximum(g.FloatToInteger(float=vector.y), 1).o.value + 1
        a3d_coordinate_of_lattice_index = A3DCoordinateOfLatticeIndex(**{"Size X": integer_math, "Size Y": integer_math_1})
        combine_xyz = g.CombineXYZ(x=a3d_coordinate_of_lattice_index.o.x, y=a3d_coordinate_of_lattice_index.o.y, z=a3d_coordinate_of_lattice_index.o.z)
        integer_math_2 = g.IntegerMath.maximum(g.FloatToInteger(float=vector.z), 1).o.value + 1
        points_1 = g.Points(count=integer_math * integer_math_1 * integer_math_2, position=min + combine_xyz.o.vector * cell_size)

        points_1 >> points
        integer_math >> size_x
        integer_math_1 >> size_y
        integer_math_2 >> size_z