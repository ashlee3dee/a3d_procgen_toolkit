from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from ._instance_builders import build_split_to_instances


class A3DSplitToInstancesSpline(CustomGeometryGroup):
    _name = "A3D_Split to Instances_Spline"
    _color_tag = "GEOMETRY"
    _tree_properties = {"description": "Separates groups of curve splines into instances with independent pivots."}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        build_split_to_instances(tree, "spline")
