from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DFaceCornerInfo(CustomGeometryGroup):
    _name = "A3D_Face Corner Info"
    _color_tag = "INPUT"
    _tree_properties = {"description": "Retrieves a corner and its position within a mesh face.", "default_group_node_width": 160}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        face_index = tree.inputs.integer("Face Index", 0, description="The face to retrieve data from. Defaults to the face from the context", hide_value=True, default_input="INDEX")
        weights = tree.inputs.float("Weights", 0.0, description="Values used to sort the face's corners. Uses indices by default", hide_value=True)
        offset = tree.inputs.integer("Offset", 0, description="The number of corners to move around the face before finding the result, circling around the start of the face if necessary")
        position = tree.outputs.vector("Position", description="Position of the resulting corner")
        corner_index = tree.outputs.integer("Corner Index", description="A corner of the face, chosen by the sort index")

        corners_of_face = g.CornersOfFace(face_index=face_index, weights=weights, sort_index=offset)
        g.Position().o.position.corner.at(corners_of_face.o.corner_index) >> position

        corners_of_face >> corner_index