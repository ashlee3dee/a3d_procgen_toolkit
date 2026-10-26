from bpy.types import GeometryNodeTree
from nodebpy import TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from .a3d_quad_corners import A3DQuadCorners


class A3DQuadTangent(CustomGeometryGroup):
    _name = "A3D_Quad Tangent"
    _color_tag = "INPUT"
    _tree_properties = {"description": "Computes the tangent vector of a quad face.", "default_group_node_width": 200}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        face_index = tree.inputs.integer("Face Index", 0, description="The face to retrieve data from. Defaults to the face from the context", hide_value=True, default_input="INDEX")
        tangent = tree.outputs.vector("Tangent", description="Vector pointing along the longest axis of the face", attribute_domain="FACE")

        a3d_quad_corners = A3DQuadCorners(**{"Face Index": face_index})
        vector_math = a3d_quad_corners.o.corner_a - a3d_quad_corners.o.corner_d
        vector_math_1 = a3d_quad_corners.o.corner_a - a3d_quad_corners.o.corner_b
        switch = (vector_math_1.length() > vector_math.length()).switch.vector(vector_math, vector_math_1)
        switch.normalize() >> tangent