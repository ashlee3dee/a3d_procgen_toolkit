from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DNearestPointInfo(CustomGeometryGroup):
    _name = "A3D_Nearest Point Info"
    _color_tag = "INPUT"
    _tree_properties = {"description": "Samples the nearest point and its spatial relationship to a position.", "default_group_node_width": 220}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        position = tree.inputs.vector("Position", (0.0, 0.0, 0.0), description="Position to sample from", hide_value=True, default_input="POSITION")
        group_id = tree.inputs.integer("Group ID", 0, description="Splits the geometry into groups which can be sampled individually", hide_value=True)
        index = tree.outputs.integer("Index", description="Index of Nearest")
        radius = tree.outputs.float("Radius", description="'radius' attribute of Nearest")
        distance = tree.outputs.float("Distance", description="Distance to Nearest")
        direction = tree.outputs.vector("Direction", description="Normalized direction towards Nearest")
        offset = tree.outputs.vector("Offset", description="Offset between current and Nearest")

        index_of_nearest = g.IndexOfNearest(position=position, group_id=group_id)
        evaluate_at_index = g.Position().o.position.point.at(index_of_nearest.o.index)
        position_1 = g.Position()
        g.Radius().o.radius.point.at(index_of_nearest.o.index) >> radius
        position_1.o.position.distance(evaluate_at_index) >> distance
        vector_math = evaluate_at_index - position_1
        vector_math.normalize() >> direction

        index_of_nearest >> index
        vector_math >> offset