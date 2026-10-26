from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from .a3d_inside_rectangle import A3DInsideRectangle


class A3DInsideQuadFace(CustomGeometryGroup):
    _name = "A3D_Inside Quad Face"
    _color_tag = "CONVERTER"
    _tree_properties = {"description": "Tests whether a position lies within a quad face.", "node_tool_idname": "geometry.a3d_inside_quad_face", "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        position = tree.inputs.vector("Position", (0.0, 0.0, 0.0), description="Position to test", min_value=-10_000.0, max_value=10_000.0, hide_value=True, structure_type="FIELD", subtype="XYZ", default_input="POSITION")
        face_index = tree.inputs.integer("Face Index", 0, description="Index of the quad face", hide_value=True, default_input="INDEX")
        inside = tree.outputs.boolean("Inside", description="True if the position is inside the face")

        corners_of_face = g.CornersOfFace(face_index=face_index)
        position_1 = g.Position()
        evaluate_at_index = position_1.o.position.point.at(g.VertexOfCorner(corner_index=corners_of_face.o.corner_index))
        vertex_of_corner = g.VertexOfCorner(corner_index=g.OffsetCornerInFace(corner_index=corners_of_face.o.corner_index, offset=1))
        vertex_of_corner_1 = g.VertexOfCorner(corner_index=g.OffsetCornerInFace(corner_index=corners_of_face.o.corner_index, offset=3))
        (
            A3DInsideRectangle(Position=position, **{"Vertex A": evaluate_at_index, "Vertex B": position_1.o.position.point.at(vertex_of_corner), "Vertex C": position_1.o.position.point.at(vertex_of_corner_1)})
            >> inside
        )