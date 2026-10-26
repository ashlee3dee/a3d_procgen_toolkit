from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from .a3d_neighbors_of_vertex import A3DNeighborsOfVertex


class A3DIterateOverEdges(CustomGeometryGroup):
    _name = "A3D_Iterate Over Edges"
    _color_tag = "GEOMETRY"
    _tree_properties = {"description": "Processes mesh edges sequentially with a closure, carrying state between edges."}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        geometry = tree.inputs.geometry("Geometry", description="Geometry to process. Must contain edges.")
        data = tree.inputs.bundle("Data", description="Bundle of variables that persist between edge iterations.")
        closure = tree.inputs.closure("Closure", description="Closure to execute")
        geometry_1 = tree.outputs.geometry("Geometry", description="Geometry to process. Must contain edges.")
        data_1 = tree.outputs.bundle("Data", description="Bundle of variables that persist between edge iterations.")

        repeat_zone = g.RepeatZone(g.AttributeStatistic.point.float(geometry, attribute=g.EdgesOfVertex().o.total).o.max)
        geometry_2 = repeat_zone.items.geometry("Geometry", geometry)
        data_2 = repeat_zone.items.bundle("Data", data)
        evaluate_closure = g.EvaluateClosure(closure)
        evaluate_closure.inputs.geometry("Geometry", geometry_2.current)
        evaluate_closure.inputs.bundle("Data", data_2.current)
        evaluate_closure.inputs.boolean("Perform Operation", repeat_zone.iteration < g.EdgesOfVertex().o.total)
        evaluate_closure.inputs.integer("Edge Index", g.EdgesOfVertex(sort_index=repeat_zone.iteration).o.edge_index)
        evaluate_closure.inputs.integer("Other Vertex", A3DNeighborsOfVertex(**{"Sort Index": repeat_zone.iteration}).o.other_vertex)
        geometry_3 = evaluate_closure.outputs.geometry("Geometry")
        data_3 = evaluate_closure.outputs.bundle("Data")
        geometry_3 >> geometry_2.next
        data_3 >> data_2.next

        geometry_2.result >> geometry_1
        data_2.result >> data_1