from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DPositionComponents(CustomGeometryGroup):
    _name = "A3D_Position Components"
    _color_tag = "INPUT"
    _tree_properties = {"description": "Separates the current position into X, Y, and Z components.", "default_group_node_width": 220}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        x = tree.outputs.float("X", description="X component of the position")
        y = tree.outputs.float("Y", description="Y component of the position")
        z = tree.outputs.float("Z", description="Z component of the position")

        position = g.Position().o.position

        position.x >> x
        position.y >> y
        position.z >> z