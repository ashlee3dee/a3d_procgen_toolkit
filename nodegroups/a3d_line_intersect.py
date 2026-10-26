from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DLineIntersect(CustomGeometryGroup):
    _name = "A3D_Line Intersect"
    _color_tag = "CONVERTER"
    _tree_properties = {"description": "Tests whether two line segments intersect.", "default_group_node_width": 280}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        with tree.inputs.panel("Edge A"):
            edge_a_position_1 = tree.inputs.vector("Edge A Position 1", (0.0, 0.0, 0.0), description="First endpoint of edge A", hide_value=True)
            edge_a_position_2 = tree.inputs.vector("Edge A Position 2", (0.0, 0.0, 0.0), description="Second endpoint of edge A", hide_value=True)
        with tree.inputs.panel("Edge B"):
            edge_b_position_1 = tree.inputs.vector("Edge B Position 1", (0.0, 0.0, 0.0), description="First endpoint of edge B", hide_value=True)
            edge_b_position_2 = tree.inputs.vector("Edge B Position 2", (0.0, 0.0, 0.0), description="Second endpoint of edge B", hide_value=True)
        intersect = tree.outputs.boolean("Intersect", description="True if the two segments intersect", attribute_domain="EDGE")

        with g.Frame("Case A"):
            vector_math = (edge_a_position_1 - edge_b_position_1).cross(edge_b_position_2 - edge_b_position_1)
        with g.Frame("Case B"):
            vector_math_1 = (edge_a_position_2 - edge_b_position_1).cross(edge_b_position_2 - edge_b_position_1)
        boolean_math = (vector_math.z < 0.0) & (vector_math_1.z > 0.0) | (vector_math.z > 0.0) & (vector_math_1.z < 0.0)
        with g.Frame("Case C"):
            vector_math_2 = (edge_b_position_1 - edge_a_position_1).cross(edge_a_position_2 - edge_a_position_1)
        with g.Frame("Case D"):
            vector_math_3 = (edge_b_position_2 - edge_a_position_1).cross(edge_a_position_2 - edge_a_position_1)
        boolean_math_1 = (vector_math_2.z < 0.0) & (vector_math_3.z > 0.0) | (vector_math_2.z > 0.0) & (vector_math_3.z < 0.0)
        (boolean_math & boolean_math_1) >> intersect