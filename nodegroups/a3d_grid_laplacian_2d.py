from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from .a3d_neighbors_of_vertex import A3DNeighborsOfVertex


class A3DGridLaplacian2D(CustomGeometryGroup):
    _name = "A3D_Grid Laplacian 2D"
    _color_tag = "CONVERTER"
    _tree_properties = {"description": "Computes the discrete Laplacian of a field across grid-connected edges."}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        value = tree.inputs.float("Value", 0.0, description="Value field to take the Laplacian of")
        value_1 = tree.outputs.float("Value", description="Laplacian of the value field")

        repeat_zone = g.RepeatZone(4)
        value_2 = repeat_zone.items.float(name="Value")
        evaluate_at_index = value.point.at(A3DNeighborsOfVertex(**{"Sort Index": repeat_zone.iteration}).o.other_vertex)
        switch = g.NamedAttribute.boolean("mask").o.attribute.switch.float(evaluate_at_index, value * -1.0)
        switch_1 = (repeat_zone.iteration < g.VertexNeighbors().o.vertex_count).switch.float(value_2.current, value_2.current + switch)
        switch_1 >> value_2.next
        value_2.result / g.VertexNeighbors().o.vertex_count - value >> value_1