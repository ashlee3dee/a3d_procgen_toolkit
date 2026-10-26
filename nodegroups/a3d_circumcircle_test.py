from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from .a3d_a_op_b_n import A3DAOpBN
from .a3d_a_n_op_b_n import A3DANOpBN
from .a3d_quad_corners import A3DQuadCorners


class A3DCircumcircleTest(CustomGeometryGroup):
    _name = "A3D_Circumcircle Test"
    _color_tag = "VECTOR"
    _tree_properties = {"description": "Evaluates a point's position relative to a triangle's circumcircle.", "default_group_node_width": 220}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        test_against = tree.inputs.menu("Test Against", description="Field method for circle origins", structure_type="SINGLE", force_non_field=True)
        position = tree.inputs.vector("Position", (0.0, 0.0, 0.0), description="Point to test", min_value=-10_000.0, max_value=10_000.0, hide_value=True)
        with tree.inputs.panel("Attributes"):
            point_a = tree.inputs.vector("Point A", (0.0, 0.0, 0.0), description="First triangle point", hide_value=True)
            point_b = tree.inputs.vector("Point B", (0.0, 0.0, 0.0), description="Second triangle point", hide_value=True)
            point_c = tree.inputs.vector("Point C", (0.0, 0.0, 0.0), description="Third triangle point", hide_value=True)
        determinant = tree.outputs.float("Determinant", description="Sign shows whether the point is inside, on, or outside the circumcircle")

        _a3d_a_op_b_n = A3DAOpBN()
        _a3d_a_n_op_b_n = A3DANOpBN()
        a3d_quad_corners = A3DQuadCorners()
        menu_switch = g.MenuSwitch.integer(test_against, {"Face Corners": 0, "Attributes": 1})
        output = g.IndexSwitch.vector(menu_switch.o.output, (a3d_quad_corners.o.corner_a, point_a)).o.output
        output_1 = g.IndexSwitch.vector(menu_switch.o.output, (a3d_quad_corners.o.corner_b, point_b)).o.output
        output_2 = g.IndexSwitch.vector(menu_switch.o.output, (a3d_quad_corners.o.corner_c, point_c)).o.output
        combine_matrix = g.CombineMatrix(column_1_row_1=output.x, column_1_row_2=output_1.x, column_1_row_3=output_2.x, column_1_row_4=position.x, column_2_row_1=output.y, column_2_row_2=output_1.y, column_2_row_3=output_2.y, column_2_row_4=position.y, column_3_row_1=A3DANOpBN(A=output.x, B=output.y), column_3_row_2=A3DANOpBN(A=output_1.x, B=output_1.y), column_3_row_3=A3DANOpBN(A=output_2.x, B=output_2.y), column_3_row_4=A3DANOpBN(A=position.x, B=position.y), column_4_row_1=1.0, column_4_row_2=1.0, column_4_row_3=1.0)
        combine_matrix.o.matrix.determinant() >> determinant

        test_against.default_value = "Face Corners"