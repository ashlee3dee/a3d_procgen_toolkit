from bpy.types import GeometryNodeTree
from nodebpy import TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from .a3d_face_corner_info import A3DFaceCornerInfo


class A3DQuadCorners(CustomGeometryGroup):
    _name = "A3D_Quad Corners"
    _color_tag = "INPUT"
    _tree_properties = {"description": "Retrieves the four corner positions of a quad face.", "default_group_node_width": 220}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        face_index = tree.inputs.integer("Face Index", 0, description="The face to retrieve data from. Defaults to the face from the context", hide_value=True, default_input="INDEX")
        offset = tree.inputs.integer("Offset", 0, description="Number of corners to rotate the corner order by")
        corner_a = tree.outputs.vector("Corner A", description="Position of the first corner")
        corner_b = tree.outputs.vector("Corner B", description="Position of the second corner")
        corner_c = tree.outputs.vector("Corner C", description="Position of the third corner", default_attribute="index")
        corner_d = tree.outputs.vector("Corner D", description="Position of the fourth corner")

        A3DFaceCornerInfo(**{"Face Index": face_index}, Offset=offset) >> corner_a
        A3DFaceCornerInfo(**{"Face Index": face_index}, Offset=1 + offset) >> corner_b
        A3DFaceCornerInfo(**{"Face Index": face_index}, Offset=2 + offset) >> corner_c
        A3DFaceCornerInfo(**{"Face Index": face_index}, Offset=3 + offset) >> corner_d