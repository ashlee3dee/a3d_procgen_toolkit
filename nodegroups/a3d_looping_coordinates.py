import math
from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DLoopingCoordinates(CustomGeometryGroup):
    _name = "A3D_Looping Coordinates"
    _color_tag = "INPUT"
    _tree_properties = {"description": "Generates seamlessly repeating coordinates for periodic animation.", "default_group_node_width": 240}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        loop_duration = tree.inputs.integer("Loop Duration", 30, description="Number of frames in one loop", min_value=0)
        xyz = tree.outputs.vector("XYZ", description="Looping XYZ coordinates")
        w = tree.outputs.float("W", description="Looping W coordinate")

        scene_time = g.SceneTime()
        (scene_time.o.frame * math.tau / loop_duration).sin() >> w
        position = g.Position().o.position
        combine_xyz = g.CombineXYZ(x=position.x, y=position.y, z=(scene_time.o.frame * math.tau / loop_duration).cos())

        combine_xyz >> xyz