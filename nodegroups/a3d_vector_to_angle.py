from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DVectorToAngle(CustomGeometryGroup):
    _name = "A3D_Vector to Angle"
    _color_tag = "VECTOR"
    _tree_properties = {"description": "Converts an XY direction vector into an angle in radians.", "default_group_node_width": 200}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        vector = tree.inputs.vector("Vector", (0.0, 0.0, 0.0), description="2D vector to convert", min_value=-10_000.0, max_value=10_000.0, hide_value=True)
        radians = tree.outputs.float("Radians", description="Angle of the vector in radians")

        with g.Frame("1. XY azimuth: atan2(Y, X)"):
            vector.y.atan2(vector.x) >> radians
