from bpy.types import GeometryNodeTree
from nodebpy import TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DLineIntersectPoint(CustomGeometryGroup):
    _name = "A3D_Line Intersect Point"
    _color_tag = "CONVERTER"
    _tree_properties = {"description": "Computes the intersection position of two intersecting line segments.", "default_group_node_width": 260}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        with tree.inputs.panel("Edge A"):
            edge_a_position_1 = tree.inputs.vector("Edge A Position 1", (0.0, 0.0, 0.0), description="First endpoint of edge A", hide_value=True)
            edge_a_position_2 = tree.inputs.vector("Edge A Position 2", (0.0, 0.0, 0.0), description="Second endpoint of edge A", hide_value=True)
        with tree.inputs.panel("Edge B"):
            edge_b_position_1 = tree.inputs.vector("Edge B Position 1", (0.0, 0.0, 0.0), description="First endpoint of edge B", hide_value=True)
            edge_b_position_2 = tree.inputs.vector("Edge B Position 2", (0.0, 0.0, 0.0), description="Second endpoint of edge B", hide_value=True)
        intersection_point = tree.outputs.vector("Intersection Point", description="Point where the two segments intersect")

        vector_math = edge_a_position_2 - edge_a_position_1
        vector_math_1 = edge_b_position_2 - edge_b_position_1
        vector_math_2 = vector_math.cross(vector_math_1)
        math_1 = (edge_b_position_1 - edge_a_position_1).cross(vector_math_1).dot(vector_math_2) / vector_math_2.dot(vector_math_2)
        edge_a_position_1 + vector_math * math_1 >> intersection_point