import math
from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DFermatSpiral(CustomGeometryGroup):
    _name = "A3D_Fermat Spiral"
    _color_tag = "GEOMETRY"
    _tree_properties = {"description": "Distributes points in a Fermat spiral for even radial packing.", "default_group_node_width": 200}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        count = tree.inputs.integer("Count", 17, description="The number of points to create", min_value=0)
        scaling_factor = tree.inputs.float("Scaling Factor", 0.1, description="Scales the spread of the spiral", min_value=-10_000.0, max_value=10_000.0)
        points = tree.outputs.geometry("Points", description="Generated spiral points")

        integer_math = g.Index().o.index + 1
        with g.Frame():
            math_1 = g.Value(math.pi).o.value * (3.0 - g.Math.square_root(5.0))
        math_2 = g.Math.square_root(integer_math).o.value * scaling_factor
        math_3 = integer_math * math_1
        points_1 = g.Points(count=count, position=g.CombineXYZ(x=math_2 * math_3.cos(), y=math_2 * math_3.sin()))

        points_1 >> points