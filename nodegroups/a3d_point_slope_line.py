from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DPointSlopeLine(CustomGeometryGroup):
    _name = "A3D_Point Slope Line"
    _color_tag = "CONVERTER"
    _tree_properties = {"description": "Constructs a line segment from a point and slope.", "default_group_node_width": 220}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        x = tree.inputs.float("X", 0.5, description="X coordinate of the point")
        y = tree.inputs.float("Y", 0.0, description="Y coordinate of the point", min_value=-10_000.0, max_value=10_000.0)
        slope = tree.inputs.float("Slope", 0.0, description="Slope of the line", min_value=-10_000.0, max_value=10_000.0)
        length = tree.inputs.float("Length", 0.1, description="Length of the line segment", min_value=-10_000.0, max_value=10_000.0)
        start_point = tree.outputs.vector("Start Point", description="Start of the line segment")
        end_point = tree.outputs.vector("End Point", description="End of the line segment")

        with g.Frame():
            math_1 = length / (slope ** 2.0 + 1.0).sqrt()
        with g.Frame():
            combine_xyz = g.CombineXYZ(x=x + math_1, y=y + slope * math_1)
        with g.Frame():
            combine_xyz_1 = g.CombineXYZ(x=x - math_1, y=y - math_1 * slope)

        combine_xyz_1 >> start_point
        combine_xyz >> end_point