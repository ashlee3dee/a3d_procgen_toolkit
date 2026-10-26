from bpy.types import GeometryNodeTree
from nodebpy import TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DInsideRectangle(CustomGeometryGroup):
    _name = "A3D_Inside Rectangle"
    _color_tag = "CONVERTER"
    _tree_properties = {"description": "Tests whether a position lies inside a rectangle defined by three corners.", "default_group_node_width": 240}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        position = tree.inputs.vector("Position", (0.0, 0.0, 0.0), description="Position to test", default_input="POSITION")
        vertex_a = tree.inputs.vector("Vertex A", (0.0, 0.0, 0.0), description="First corner of the rectangle", hide_value=True)
        vertex_b = tree.inputs.vector("Vertex B", (0.0, 0.0, 0.0), description="Second corner of the rectangle", hide_value=True)
        vertex_c = tree.inputs.vector("Vertex C", (0.0, 0.0, 0.0), description="Third corner of the rectangle", hide_value=True)
        boolean = tree.outputs.boolean("Boolean", description="True if the position is inside the rectangle")

        vector_math = vertex_b - vertex_a
        vector_math_1 = vertex_c - vertex_a
        vector_math_2 = position - vertex_a
        vector_math_3 = vector_math_2.dot(vector_math_1)
        vector_math_4 = vector_math_2.dot(vector_math)
        boolean_math = (vector_math_4 > 0.0) & (vector_math_4 < vector_math.dot(vector_math)) & ((vector_math_3 > 0.0) & (vector_math_3 < vector_math_1.dot(vector_math_1)))
        boolean_math.face.evaluate() >> boolean