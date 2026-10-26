import math
from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from .a3d_angle_between_vectors import A3DAngleBetweenVectors
from .a3d_edge_info import A3DEdgeInfo
from .a3d_mesh_boundary import A3DMeshBoundary


class A3DGaussianCurvature(CustomGeometryGroup):
    _name = "A3D_Gaussian Curvature"
    _color_tag = "INPUT"
    _tree_properties = {"description": "Estimates Gaussian curvature at mesh vertices from the angles of incident faces.", "default_group_node_width": 220}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        curvature = tree.outputs.float("Curvature", description="Gaussian curvature at each vertex")

        with g.Frame():
            field_average = A3DEdgeInfo().o.length.edge.mean()
        with g.Frame():
            accumulate_field = (g.FaceArea().o.area / 3.0).corner.total(g.VertexOfCorner())
        position = g.Position()
        with g.Frame():
            with g.Frame():
                edge_vertices = g.EdgeVertices()
                edges_of_corner = g.EdgesOfCorner()
                evaluate_at_index = edge_vertices.o.vertex_index_1.edge.at(edges_of_corner.o.next_edge_index)
                switch = g.Compare.integer.equal(evaluate_at_index, g.VertexOfCorner()).o.result.switch.integer(evaluate_at_index, edge_vertices.o.vertex_index_2.edge.at(edges_of_corner.o.next_edge_index))
            with g.Frame():
                vector_math = position.o.position.point.at(switch) - position
        with g.Frame():
            with g.Frame():
                edge_vertices_1 = g.EdgeVertices()
                edges_of_corner_1 = g.EdgesOfCorner()
                evaluate_at_index_1 = edge_vertices_1.o.vertex_index_1.edge.at(edges_of_corner_1.o.previous_edge_index)
                switch_1 = g.Compare.integer.equal(evaluate_at_index_1, g.VertexOfCorner()).o.result.switch.integer(evaluate_at_index_1, edge_vertices_1.o.vertex_index_2.edge.at(edges_of_corner_1.o.previous_edge_index))
            with g.Frame():
                vector_math_1 = position.o.position.point.at(switch_1) - position
        with g.Frame():
            accumulate_field_1 = A3DAngleBetweenVectors(**{"Vector A": vector_math, "Vector B": vector_math_1}).o.radians.corner.total(g.VertexOfCorner())
        (
            (math.tau - accumulate_field_1) / accumulate_field * field_average ** 2.0 * ~A3DMeshBoundary().o.is_edge_boundary
            >> curvature
        )