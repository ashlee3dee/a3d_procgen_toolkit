from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DOppositeCornerOfTriangleAdjacentToEdge(CustomGeometryGroup):
    _name = "A3D_Opposite Corner of Triangle Adjacent to Edge"
    _color_tag = "INPUT"
    _tree_properties = {"description": "Finds the opposite vertex of a triangle adjoining an edge.", "default_group_node_width": 360}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        edge_index = tree.inputs.integer("Edge Index", 0, description="The edge to retrieve data from. Defaults to the edge from the context", hide_value=True, default_input="INDEX")
        weights = tree.inputs.float("Weights", 0.0, description="Values that sort the corners attached to the edge", hide_value=True)
        sort_index = tree.inputs.integer("Sort Index", 0, description="Which of the sorted corners to output. Negative indexing is supported")
        vertex_index = tree.outputs.integer("Vertex Index", description="The vertex the corner is attached to")

        face_of_corner = g.FaceOfCorner(corner_index=g.CornersOfEdge(edge_index=edge_index, weights=weights, sort_index=sort_index).o.corner_index)
        corners_of_face = g.CornersOfFace(face_index=face_of_corner.o.face_index, sort_index=face_of_corner.o.index_in_face + 2)
        vertex_of_corner = g.VertexOfCorner(corner_index=corners_of_face.o.corner_index)

        vertex_of_corner >> vertex_index