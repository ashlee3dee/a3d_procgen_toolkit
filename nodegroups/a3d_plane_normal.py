from bpy.types import GeometryNodeTree
from nodebpy import TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DPlaneNormal(CustomGeometryGroup):
    _name = "A3D_Plane Normal"
    _color_tag = "VECTOR"
    _tree_properties = {"description": "Computes the normal of a plane defined by three points.", "default_group_node_width": 200}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        point_a = tree.inputs.vector("Point A", (0.0, 0.0, 0.0), description="First point on the plane", min_value=-10_000.0, max_value=10_000.0, hide_value=True)
        point_b = tree.inputs.vector("Point B", (0.0, 0.0, 0.0), description="Second point on the plane", min_value=-10_000.0, max_value=10_000.0, hide_value=True)
        point_c = tree.inputs.vector("Point C", (0.0, 0.0, 0.0), description="Third point on the plane", hide_value=True)
        vector = tree.outputs.vector("Vector", description="Normal vector of the plane")

        (point_a - point_c).cross(point_b - point_c).normalize() >> vector