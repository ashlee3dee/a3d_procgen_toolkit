from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from .a3d_axis_picker import A3DAxisPicker


class A3DEdgeInfo(CustomGeometryGroup):
    _name = "A3D_Edge Info"
    _color_tag = "INPUT"
    _tree_properties = {"description": "Computes an edge's direction, length, and horizontal or vertical alignment.", "default_group_node_width": 180}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        edge_index = tree.inputs.integer("Edge Index", 0, description="Index of the edge to read", min_value=0, default_input="INDEX")
        horizontal = tree.outputs.boolean("Horizontal", description="True if the edge is horizontal")
        vertical = tree.outputs.boolean("Vertical", description="True if the edge is vertical")
        direction = tree.outputs.vector("Direction", description="Direction vector of the edge")
        length = tree.outputs.float("Length", description="Length of the edge")

        edge_vertices = g.EdgeVertices()
        vector_math = (edge_vertices.o.position_2 - edge_vertices.o.position_1).normalize()
        vector_math.edge.at(edge_index) >> direction
        vector_math_1 = vector_math.dot(A3DAxisPicker(Axis="Z"))
        (abs(vector_math_1) > 0.5).edge.at(edge_index) >> vertical
        (abs(vector_math_1) < 0.5).edge.at(edge_index) >> horizontal
        (
            edge_vertices.o.position_1.distance(edge_vertices.o.position_2).edge.at(edge_index)
            >> length
        )