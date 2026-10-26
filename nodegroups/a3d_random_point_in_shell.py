import math
from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DRandomPointInShell(CustomGeometryGroup):
    _name = "A3D_Random Point In Shell"
    _color_tag = "INPUT"
    _tree_properties = {"description": "Generates a random point within a spherical shell.", "default_group_node_width": 240}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        min_radius = tree.inputs.float("Min Radius", 0.0, description="Radius of inner boundary")
        max_radius = tree.inputs.float("Max Radius", 1.0, description="Radius of outer boundary")
        id = tree.inputs.integer("ID", 0, description="ID used to vary the random value per element", hide_value=True, default_input="ID_OR_INDEX")
        seed = tree.inputs.integer("Seed", 15, description="Random Seed", min_value=-10000, max_value=10000)
        position = tree.outputs.vector("Position", description="Random position within the shell")

        math_1 = min_radius ** 3.0
        math_2 = g.RandomValue.float(id=id, seed=seed + 1).o.value * (max_radius ** 3.0 - math_1) + math_1
        math_3 = math_2 ** g.Math.divide(1.0, 3.0)
        math_4 = (g.RandomValue.float(id=id, seed=seed + 2).o.value * 2.0 - 1.0).acos()
        math_5 = g.RandomValue.float(id=id, seed=seed + 3).o.value * math.tau
        combine_xyz = g.CombineXYZ(x=math_4.cos() * math_3, y=math_3 * (math_4.sin() * math_5.cos()), z=math_3 * (math_5.sin() * math_4.sin()))

        combine_xyz >> position