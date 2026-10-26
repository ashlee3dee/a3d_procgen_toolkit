from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DClampVector(CustomGeometryGroup):
    _name = "A3D_Clamp Vector"
    _color_tag = "VECTOR"
    _tree_properties = {"description": "Clamps each vector component between corresponding bounds.", "default_group_node_width": 180}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        vector = tree.inputs.vector("Vector", (0.0, 0.0, 0.0), description="Vector to clamp", min_value=-10_000.0, max_value=10_000.0, hide_value=True)
        min = tree.inputs.vector("Min", (0.0, 0.0, 0.0), description="Per-component minimum", min_value=-10_000.0, max_value=10_000.0)
        max = tree.inputs.vector("Max", (0.0, 0.0, 0.0), description="Per-component maximum", min_value=-10_000.0, max_value=10_000.0)
        vector_1 = tree.outputs.vector("Vector", description="Clamped vector")

        combine_xyz = g.CombineXYZ(x=g.Clamp.range(vector.x, min.x, max.x), y=g.Clamp.range(vector.y, min.y, max.y), z=g.Clamp.range(vector.z, min.z, max.z))

        combine_xyz >> vector_1