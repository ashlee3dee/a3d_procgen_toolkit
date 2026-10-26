from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DFitPolygonEdgeLengths(CustomGeometryGroup):
    _name = "A3D_Fit Polygon Edge Lengths"
    _color_tag = "GEOMETRY"
    _tree_properties = {"description": "Adjusts closed mesh loops toward target edge lengths while preserving topology, centroid, and plane.", "default_group_node_width": 260}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        mesh = tree.inputs.geometry("Mesh", description="Closed edge loops, with or without n-gon faces. No shared-edge surfaces or isolated vertices")
        target_length = tree.inputs.float("Target Length", 1.0, description="Positive target length evaluated on each original mesh edge, then frozen for the solve", min_value=0.0)
        iterations = tree.inputs.integer("Iterations", 200, description="Maximum simultaneous projection steps. Stops moving once all edges meet Tolerance", min_value=0)
        tolerance = tree.inputs.float("Tolerance", 0.00001, description="Maximum absolute edge-length error in mesh units for convergence", min_value=0.0)
        mesh_1 = tree.outputs.geometry("Mesh", description="Adjusted mesh with unchanged topology; other geometry components are omitted")
        edge_error = tree.outputs.float("Edge Error", description="Signed final length minus the original target, on the edge domain")
        max_error = tree.outputs.float("Max Error", description="Largest absolute final edge-length error across all loops")
        valid_input = tree.outputs.boolean("Valid Input", description="Nonempty mesh with degree-two vertices and positive finite initial and target lengths; does not certify target feasibility")
        converged = tree.outputs.boolean("Converged", description="Valid input and every edge within Tolerance; false for infeasible or unfinished solves")

        with g.Frame("1. Freeze original edge targets and directions"):
            edge_vertices = g.EdgeVertices()
            store_named_attribute = (
                mesh
                >> g.SeparateComponents()
                >> g.StoreNamedAttribute.edge.float(name="a3d_fit_polygon_target", value=target_length)
                >> g.StoreNamedAttribute.edge.vector(name="a3d_fit_polygon_rest_direction", value=(edge_vertices.o.position_2 - edge_vertices.o.position_1).normalize())
            )
        with g.Frame("2. Validate closed loops and positive finite lengths"):
            with g.Frame("Reject zero, nonfinite and overflowing edge lengths"):
                edge_vertices_1 = g.EdgeVertices()
                named_attribute = g.NamedAttribute.float("a3d_fit_polygon_target")
                vector_math = (edge_vertices_1.o.position_2 - edge_vertices_1.o.position_1).length()
                boolean_math = (vector_math > 0.0) & (vector_math < 1_000_000_000_000_000_000_000_000_000_000.0) & (named_attribute.o.attribute > 0.0)
                boolean_math_1 = boolean_math & (named_attribute.o.attribute < 1_000_000_000_000_000_000_000_000_000_000.0)
                attribute_statistic = g.AttributeStatistic.edge.float(store_named_attribute, attribute=boolean_math_1.switch.float(true=1.0))
                compare = attribute_statistic.o.min > 0.5
            attribute_statistic_1 = g.AttributeStatistic.point.float(store_named_attribute, attribute=g.VertexNeighbors().o.vertex_count)
            boolean_math_2 = (g.DomainSize(geometry=store_named_attribute).o.edge_count >= 3) & (attribute_statistic_1.o.min == 2.0)
            boolean_math_3 = boolean_math_2 & (attribute_statistic_1.o.max == 2.0) & compare
        with g.Frame("3. Jacobi distance projections until tolerance"):
            edge_vertices_2 = g.EdgeVertices()
            edge_vertices_3 = g.EdgeVertices()
            math_1 = (edge_vertices_2.o.position_2 - edge_vertices_2.o.position_1).length() - g.NamedAttribute.float("a3d_fit_polygon_target").o.attribute
            compare_1 = g.AttributeStatistic.edge.float(store_named_attribute, attribute=abs(math_1)).o.max <= tolerance.max(0.0)
            math_2 = (edge_vertices_3.o.position_2 - edge_vertices_3.o.position_1).length() - g.NamedAttribute.float("a3d_fit_polygon_target").o.attribute
            repeat_zone = g.RepeatZone(boolean_math_3.switch.integer(true=iterations))
            mesh_2 = repeat_zone.items.geometry("Mesh", store_named_attribute)
            converged_1 = repeat_zone.items.boolean("Converged", compare_1)
            with g.Frame("Both incident edges read the same old positions"):
                with g.Frame("Incident edge 1: signed endpoint correction"):
                    edge_vertices_4 = g.EdgeVertices()
                    edges_of_vertex = g.EdgesOfVertex()
                    compare_2 = g.Compare.integer.equal(g.Index(), g.EdgeVertices().o.vertex_index_1.edge.at(edges_of_vertex.o.edge_index))
                    vector_math_1 = edge_vertices_4.o.position_2 - edge_vertices_4.o.position_1
                    vector_math_2 = vector_math_1.length()
                    switch = (vector_math_2 > 0.0).switch.vector(g.NamedAttribute.vector("a3d_fit_polygon_rest_direction").o.attribute, vector_math_1.normalize())
                    vector_math_3 = switch * ((vector_math_2 - g.NamedAttribute.float("a3d_fit_polygon_target").o.attribute) * 0.25)
                    evaluate_at_index = vector_math_3.edge.at(edges_of_vertex.o.edge_index)
                    switch_1 = compare_2.o.result.switch.vector(evaluate_at_index * -1.0, evaluate_at_index)
                with g.Frame("Incident edge 2: signed endpoint correction"):
                    edge_vertices_5 = g.EdgeVertices()
                    edges_of_vertex_1 = g.EdgesOfVertex(sort_index=1)
                    compare_3 = g.Compare.integer.equal(g.Index(), g.EdgeVertices().o.vertex_index_1.edge.at(edges_of_vertex_1.o.edge_index))
                    vector_math_4 = edge_vertices_5.o.position_2 - edge_vertices_5.o.position_1
                    vector_math_5 = vector_math_4.length()
                    switch_2 = (vector_math_5 > 0.0).switch.vector(g.NamedAttribute.vector("a3d_fit_polygon_rest_direction").o.attribute, vector_math_4.normalize())
                    vector_math_6 = switch_2 * ((vector_math_5 - g.NamedAttribute.float("a3d_fit_polygon_target").o.attribute) * 0.25)
                    evaluate_at_index_1 = vector_math_6.edge.at(edges_of_vertex_1.o.edge_index)
                    switch_3 = compare_3.o.result.switch.vector(evaluate_at_index_1 * -1.0, evaluate_at_index_1)
                set_position = g.SetPosition(geometry=mesh_2.current, offset=switch_1 + switch_3)
            switch_4 = converged_1.current.switch.geometry(set_position, mesh_2.current)
            compare_4 = g.AttributeStatistic.edge.float(switch_4, attribute=abs(math_2)).o.max <= tolerance.max(0.0)
            switch_4 >> mesh_2.next
            compare_4 >> converged_1.next
        with g.Frame("4. Expose residuals and remove solver attributes"):
            edge_vertices_6 = g.EdgeVertices()
            edge_vertices_7 = g.EdgeVertices()
            math_3 = (edge_vertices_6.o.position_2 - edge_vertices_6.o.position_1).length() - g.NamedAttribute.float("a3d_fit_polygon_target").o.attribute
            math_4 = (edge_vertices_7.o.position_2 - edge_vertices_7.o.position_1).length() - g.NamedAttribute.float("a3d_fit_polygon_target").o.attribute
            attribute_statistic_2 = g.AttributeStatistic.edge.float(mesh_2.result, attribute=abs(math_4))
            capture = g.CaptureAttribute.edge(geometry=mesh_2.result)
            edge_error_1 = capture.items.float("Edge Error", math_3)
            (
                (boolean_math_3 & (attribute_statistic_2.o.max <= tolerance.max(0.0)))
                >> converged
            )
            (
                capture.o.geometry
                >> g.RemoveNamedAttribute(name="a3d_fit_polygon_target")
                >> g.RemoveNamedAttribute(name="a3d_fit_polygon_rest_direction")
                >> mesh_1
            )

        edge_error_1.output >> edge_error
        attribute_statistic_2.o.max >> max_error
        boolean_math_3 >> valid_input