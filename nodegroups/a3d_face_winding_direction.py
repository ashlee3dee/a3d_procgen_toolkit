from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DFaceWindingDirection(CustomGeometryGroup):
    _name = "A3D_Face Winding Direction"
    _color_tag = "INPUT"
    _tree_properties = {"description": "Computes each mesh face's XY winding from its ordered corners, independent of vertex index order.", "default_group_node_width": 220}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        sign = tree.outputs.float("Sign", description="Face-domain XY winding: +1 counter-clockwise, -1 clockwise, zero for zero projected area. Requires mesh faces")

        with g.Frame("1. Follow each face's ordered corners, not vertex indices"):
            current = g.Position().o.position.corner.evaluate()
            following = g.Position().o.position.corner.at(g.OffsetCornerInFace(offset=1).o.corner_index)
            cross = current.x * following.y - following.x * current.y
        with g.Frame("2. Sum shoelace terms separately for every face"):
            signed_double_area = cross.corner.total(g.FaceOfCorner().o.face_index)
            signed_double_area.sign().face.evaluate() >> sign
