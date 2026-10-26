from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DTetrahedronVolume(CustomGeometryGroup):
    _name = "A3D_Tetrahedron Volume"
    _color_tag = "CONVERTER"
    _tree_properties = {"description": "Computes the signed volume of a tetrahedron defined by four vertices.", "default_group_node_width": 260}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        vertex_a = tree.inputs.vector("Vertex A", (0.0, 0.0, 0.0), description="First vertex of the tetrahedron", hide_value=True)
        vertex_b = tree.inputs.vector("Vertex B", (0.0, 0.0, 0.0), description="Second vertex of the tetrahedron", hide_value=True)
        vertex_c = tree.inputs.vector("Vertex C", (0.0, 0.0, 0.0), description="Third vertex of the tetrahedron", hide_value=True)
        vertex_d = tree.inputs.vector("Vertex D", (0.0, 0.0, 0.0), description="Fourth vertex of the tetrahedron", hide_value=True)
        volume = tree.outputs.float("Volume", description="Signed volume of the tetrahedron")

        with g.Frame():
            math_1 = vertex_b.x - vertex_a.x
            math_2 = vertex_c.x - vertex_a.x
            math_3 = vertex_d.x - vertex_a.x
        with g.Frame():
            math_4 = vertex_b.y - vertex_a.y
            math_5 = vertex_c.y - vertex_a.y
            math_6 = vertex_d.y - vertex_a.y
        with g.Frame():
            math_7 = vertex_b.z - vertex_a.z
            math_8 = vertex_c.z - vertex_a.z
            math_9 = vertex_d.z - vertex_a.z
        with g.Frame():
            combine_matrix = g.CombineMatrix(column_1_row_1=math_1, column_1_row_2=math_2, column_1_row_3=math_3, column_2_row_1=math_4, column_2_row_2=math_5, column_2_row_3=math_6, column_3_row_1=math_7, column_3_row_2=math_8, column_3_row_3=math_9)
            abs(combine_matrix.o.matrix.determinant()) / 6.0 >> volume