from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from .a3d_line_intersect import A3DLineIntersect
from .a3d_line_intersect_point import A3DLineIntersectPoint


class A3DLineLineIntersection(CustomGeometryGroup):
    _name = "A3D_Line-Line Intersection"
    _color_tag = "CONVERTER"
    _tree_properties = {"description": "Tests two line segments for intersection and computes their intersection position.", "default_group_node_width": 260}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        with tree.inputs.panel("Edge A", default_closed=True):
            edge_a_position_1 = tree.inputs.vector("Edge A Position 1", (0.0, 0.0, 0.0), description="First endpoint of edge A", hide_value=True)
            edge_a_position_2 = tree.inputs.vector("Edge A Position 2", (0.0, 0.0, 0.0), description="Second endpoint of edge A", hide_value=True)
        with tree.inputs.panel("Edge B", default_closed=True):
            edge_b_position_1 = tree.inputs.vector("Edge B Position 1", (0.0, 0.0, 0.0), description="First endpoint of edge B", hide_value=True)
            edge_b_position_2 = tree.inputs.vector("Edge B Position 2", (0.0, 0.0, 0.0), description="Second endpoint of edge B", hide_value=True)
        intersects = tree.outputs.boolean("Intersects", description="True if the two segments intersect", attribute_domain="EDGE")
        intersection_position = tree.outputs.vector("Intersection Position", description="Point where the two segments intersect")

        with g.Frame():
            (
                A3DLineIntersect(**{"Edge A Position 1": edge_a_position_1, "Edge A Position 2": edge_a_position_2, "Edge B Position 1": edge_b_position_1, "Edge B Position 2": edge_b_position_2})
                >> intersects
            )
        with g.Frame("Line-Line Intersection Formula"):
            (
                A3DLineIntersectPoint(**{"Edge A Position 1": edge_a_position_1, "Edge A Position 2": edge_a_position_2, "Edge B Position 1": edge_b_position_1, "Edge B Position 2": edge_b_position_2})
                >> intersection_position
            )