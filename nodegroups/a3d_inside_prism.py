from bpy.types import GeometryNodeTree
from nodebpy import TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DInsidePrism(CustomGeometryGroup):
    _name = "A3D_Inside Prism"
    _color_tag = "CONVERTER"
    _tree_properties = {"description": "Tests whether a position lies inside a prism defined by four reference points.", "default_group_node_width": 200}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        position = tree.inputs.vector("Position", (0.0, 0.0, 0.0), description="Position to test", default_input="POSITION")
        a = tree.inputs.vector("A", (0.0, 0.0, 0.0), description="First reference point of the prism", hide_value=True)
        b = tree.inputs.vector("B", (0.0, 0.0, 0.0), description="Second reference point of the prism", hide_value=True)
        c_ = tree.inputs.vector("C", (0.0, 0.0, 0.0), description="Third reference point of the prism", hide_value=True)
        d = tree.inputs.vector("D", (0.0, 0.0, 0.0), description="Fourth reference point of the prism", hide_value=True)
        boolean = tree.outputs.boolean("Boolean", description="True if the position is inside the prism")

        vector_math = b - a
        vector_math_1 = c_ - a
        vector_math_2 = position - a
        vector_math_3 = vector_math_2.dot(vector_math_1)
        vector_math_4 = vector_math_2.dot(vector_math)
        boolean_math = (vector_math_4 > 0.0) & (vector_math_4 < vector_math.dot(vector_math)) & ((vector_math_3 > 0.0) & (vector_math_3 < vector_math_1.dot(vector_math_1)))
        vector_math_5 = d - a
        vector_math_6 = vector_math_2.dot(vector_math_5)
        (
            (boolean_math & ((vector_math_6 > 0.0) & (vector_math_6 < vector_math_5.dot(vector_math_5))))
            >> boolean
        )