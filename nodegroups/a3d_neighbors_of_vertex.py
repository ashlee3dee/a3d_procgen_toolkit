from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DNeighborsOfVertex(CustomGeometryGroup):
    _name = "A3D_Neighbors of Vertex"
    _color_tag = "INPUT"
    _tree_properties = {"description": "Retrieves connected neighboring vertices in weighted order."}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        vertex_index = tree.inputs.integer("Vertex Index", 0, description="The vertex to retrieve data from. Defaults to the vertex from the context", hide_value=True, default_input="INDEX")
        weights = tree.inputs.float("Weights", 0.0, description="Values used to sort the edges connected to the vertex. Uses indices by default", hide_value=True)
        sort_index = tree.inputs.integer("Sort Index", 0, description="Which of the sorted edges to output. Negative indexing is supported")
        other_vertex = tree.outputs.integer("Other Vertex", description="Index of the selected neighboring vertex")
        total = tree.outputs.integer("Total", description="Number of vertices connected to this vertex")

        edge_vertices = g.EdgeVertices()
        edges_of_vertex = g.EdgesOfVertex(vertex_index=vertex_index, weights=weights, sort_index=sort_index)
        evaluate_at_index = edge_vertices.o.vertex_index_1.edge.at(edges_of_vertex.o.edge_index)
        (
            g.Compare.integer.equal(vertex_index, evaluate_at_index).o.result.switch.integer(evaluate_at_index, edge_vertices.o.vertex_index_2.edge.at(edges_of_vertex.o.edge_index))
            >> other_vertex
        )

        edges_of_vertex.o.total >> total