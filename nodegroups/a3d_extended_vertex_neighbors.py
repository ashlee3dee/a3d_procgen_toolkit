from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DExtendedVertexNeighbors(CustomGeometryGroup):
    _name = "A3D_Extended Vertex Neighbors"
    _color_tag = "INPUT"
    _tree_properties = {"description": "Finds neighboring vertices and connectivity counts around a vertex."}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        vertex_index = tree.inputs.integer("Vertex Index", 0, description="The vertex to retrieve data from. Defaults to the vertex from the context", hide_value=True, default_input="INDEX")
        sort_index = tree.inputs.integer("Sort Index", 0, description="Which of the sorted edges to output", min_value=0)
        vertex_index_1 = tree.outputs.integer("Vertex Index 1", description="Index of the first sorted neighboring vertex")
        vertex_index_2 = tree.outputs.integer("Vertex Index 2", description="Index of the second sorted neighboring vertex")
        vertex_count = tree.outputs.integer("Vertex Count", description="The number of vertices connected to this vertex with an edge, equal to the number of connected edges")
        face_count = tree.outputs.integer("Face Count", description="Number of faces that contain the vertex")

        with g.Frame("get neighbor vertex indices"):
            edge_vertices = g.EdgeVertices()
            compare = g.Compare.integer.equal(vertex_index, edge_vertices.o.vertex_index_1)
            (
                compare.o.result.switch.integer(edge_vertices.o.vertex_index_1, edge_vertices.o.vertex_index_2)
                >> vertex_index_1
            )
            switch = compare.o.result.switch.integer(edge_vertices.o.vertex_index_2, edge_vertices.o.vertex_index_1)
            (
                switch.edge.at(g.EdgesOfVertex(vertex_index=vertex_index, sort_index=sort_index).o.edge_index)
                >> vertex_index_2
            )
        vertex_neighbors = g.VertexNeighbors()

        vertex_neighbors >> vertex_count
        vertex_neighbors.o.face_count >> face_count