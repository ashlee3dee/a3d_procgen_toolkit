from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from .a3d_linear_face_subdivision import A3DLinearFaceSubdivision
from .a3d_relax_positions import A3DRelaxPositions
from .a3d_collect_planar_outlines import A3DCollectPlanarOutlines
from .a3d_pair_triangles_to_quads import A3DTrianglesToQuads
from .a3d_resample_curve_sharp import A3DResampleCurveSharp


class A3DGuided2DQuadFill(CustomGeometryGroup):
    _name = "A3D_Guided 2D Quad Fill"
    _color_tag = "GEOMETRY"
    _tree_properties = {"description": "Fills evenly resampled closed XY outlines with an all-quad mesh whose edges follow interior guide curves.", "default_group_node_width": 220}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        boundary_curve = tree.inputs.geometry("Boundary Curve", description="Closed boundary curves to fill, already resampled to an even point spacing (e.g. with A3D_Resample Curve Sharp). Output quads are half that spacing")
        guide_curve = tree.inputs.geometry("Guide Curve", description="Curves (or mesh edges) the quads must follow. Resampled to the boundary spacing with sharp corners kept and clipped to the boundary")
        border_rows = tree.inputs.integer("Border Rows", 2, description="Rows of transition points between the boundary and the interior grid", min_value=0, max_value=16)
        guide_rows = tree.inputs.integer("Guide Rows", 2, description="Rows of points aligned with the guide on each side of it before the interior grid takes over. This is the guide's influence width in cells", min_value=0, max_value=16)
        relax_iterations = tree.inputs.integer("Relax Iterations", 10, description="Smoothing iterations applied to vertices that are on neither the boundary nor a guide", min_value=0)
        mesh = tree.outputs.geometry("Mesh", description="Quad mesh filling the boundary and following the guides")
        guide_edge = tree.outputs.boolean("Guide Edge", description="True on edges lying on a guide curve. Also stored as the 'guide_edge' edge attribute", attribute_domain="EDGE")

        with g.Frame("1. Collect XY boundary curves and open mesh edges"):
            set_position = A3DCollectPlanarOutlines(Geometry=boundary_curve).o.curves
        with g.Frame("2. Cell size = the boundary's typical point spacing"):
            edge_vertices = g.EdgeVertices()
            attribute_statistic = g.AttributeStatistic.edge.float(g.CurveToMesh(curve=set_position), attribute=(edge_vertices.o.position_1 - edge_vertices.o.position_2).length())
            math_1 = attribute_statistic.o.median * 0.001
            math_2 = attribute_statistic.o.median * 1.0
            math_3 = attribute_statistic.o.median * 0.6
            mesh_to_curve = (
                g.CurveToMesh(curve=set_position)
                >> g.MergeByDistance(distance=attribute_statistic.o.median * 0.25, mode="Connected")
                >> g.MeshToCurve()
            )
            curve_to_mesh = g.CurveToMesh(curve=mesh_to_curve)
            fill_curve = g.FillCurve(curve=mesh_to_curve)
        with g.Frame("4. Square grid over the bounding box, plus one spare cell"):
            bounding_box = g.BoundingBox(geometry=mesh_to_curve)
            vector = bounding_box.o.max - bounding_box.o.min
            math_4 = (vector.x / attribute_statistic.o.median).ceil() + 2.0
            math_5 = (vector.y / attribute_statistic.o.median).ceil() + 2.0
            transform_geometry = (
                g.Grid(size_x=math_4 * attribute_statistic.o.median, size_y=math_5 * attribute_statistic.o.median, vertices_x=g.FloatToInteger(float=math_4, rounding_mode="FLOOR").o.integer + 1, vertices_y=g.FloatToInteger(float=math_5, rounding_mode="FLOOR").o.integer + 1)
                >> g.TransformGeometry(translation=(bounding_box.o.min + bounding_box.o.max) * g.CombineXYZ(x=0.5, y=0.5))
            )
        named_attribute = g.NamedAttribute.boolean("guide_edge")
        with g.Frame("Distance tests against the boundary"):
            compare = g.GeometryProximity(geometry=fill_curve).o.distance < math_1
            geometry_proximity = g.GeometryProximity(geometry=curve_to_mesh, target_element="EDGES")
        with g.Frame("3. Guides: resample to the cell size, clip to the boundary"):
            separate_components_1 = (
                guide_curve
                >> g.RealizeInstances()
                >> g.SeparateComponents()
            )
            join_geometry_1 = g.JoinGeometry(geometry=(separate_components_1.o.curve, separate_components_1 >> g.MeshToCurve(selection=g.EdgeNeighbors() < 2)))
            set_position_1 = g.SetPosition(geometry=join_geometry_1, position=g.Position().o.position * g.CombineXYZ(x=1.0, y=1.0))
            a3d_resample_curve_sharp = A3DResampleCurveSharp(Curve=set_position_1, Length=attribute_statistic.o.median)
            with g.Frame("Keep vertices well inside, plus one tail vertex past each exit"):
                edge_vertices_1 = g.EdgeVertices()
                boolean_math = compare & (geometry_proximity.o.distance > attribute_statistic.o.median * 0.35)
                boolean_math_1 = boolean_math.point.at(edge_vertices_1.o.vertex_index_1) | boolean_math.point.at(edge_vertices_1.o.vertex_index_2)
                compare_1 = g.Compare.integer.equal(g.VertexNeighbors().o.vertex_count, 0)
                delete_geometry = (
                    g.CurveToMesh(curve=a3d_resample_curve_sharp)
                    >> g.DeleteGeometry.point(selection=~(boolean_math | boolean_math_1.edge.evaluate()))
                    >> g.DeleteGeometry.only_edges_faces(selection=~boolean_math_1, domain="EDGE")
                    >> g.DeleteGeometry.point(selection=compare_1)
                    >> g.MergeByDistance(distance=attribute_statistic.o.median * 0.35)
                    >> g.DeleteGeometry.point(selection=compare_1)
                )
            with g.Frame("Tails: cross the boundary, or end exactly on a boundary vertex"):
                edges_of_vertex = g.EdgesOfVertex()
                evaluate_at_index = g.EdgeVertices().o.vertex_index_1.edge.at(edges_of_vertex.o.edge_index)
                position = g.Position()
                switch = g.Compare.integer.equal(evaluate_at_index, g.Index()).o.result.switch.integer(evaluate_at_index, g.EdgeVertices().o.vertex_index_2.edge.at(edges_of_vertex.o.edge_index))
                evaluate_at_index_1 = position.o.position.point.at(switch)
                vector_math = (position.o.position - evaluate_at_index_1).normalize()
                math_6 = (position.o.position - evaluate_at_index_1).length() + attribute_statistic.o.median * 2.0
                raycast = g.Raycast.float(g.CurveToMesh(curve=mesh_to_curve, profile_curve=g.CurveLine(start=(0.0, 0.0, -1.0))), source_position=evaluate_at_index_1, ray_direction=vector_math, ray_length=math_6)
                geometry_proximity_1 = g.GeometryProximity(geometry=curve_to_mesh, sample_position=raycast.o.hit_position, target_element="POINTS")
                switch_1 = (geometry_proximity_1.o.distance < attribute_statistic.o.median * 0.3).switch.vector(raycast.o.hit_position + vector_math * (attribute_statistic.o.median * 0.5), geometry_proximity_1.o.position)
                set_position_2 = (
                    delete_geometry
                    >> g.SetPosition(selection=~boolean_math & raycast.o.is_hit, position=switch_1)
                )
            with g.Frame("Each guide segment becomes a zero-area A-B-A constraint face"):
                curve_of_point = g.CurveOfPoint()
                position_1 = g.Position()
                evaluate_at_index_2 = position_1.o.position.point.at(g.Index().o.index - curve_of_point.o.index_in_curve)
                switch_2 = g.Compare.integer.equal(curve_of_point.o.index_in_curve, 1).o.result.switch.vector(evaluate_at_index_2, position_1.o.position.point.at(g.Index().o.index + 1))
                set_position_3 = (
                    g.SplitEdges(mesh=set_position_2)
                    >> g.MeshToCurve()
                    >> g.ResampleCurve(count=3)
                    >> g.SetPosition(position=switch_2)
                    >> g.SetPosition(selection=g.Compare.integer.equal(curve_of_point.o.index_in_curve, 2), position=evaluate_at_index_2)
                )
            geometry_proximity_2 = g.GeometryProximity(geometry=set_position_2, target_element="EDGES")
            switch_3 = geometry_proximity_2.o.is_valid.switch.float(1_000_000_000.0, geometry_proximity_2.o.distance)
            math_7 = geometry_proximity.o.distance.min(switch_3)
        with g.Frame("5. Keep grid cells beyond the boundary rows and guide rows"):
            boolean_math_2 = (geometry_proximity.o.distance >= border_rows * math_2 + math_3) & (switch_3 >= guide_rows * math_2 + math_3)
            boolean_math_3 = compare & (math_7 > attribute_statistic.o.median * 0.75) & boolean_math_2.point.evaluate()
            delete_geometry_1 = (
                transform_geometry
                >> g.DeleteGeometry.face(selection=~boolean_math_3)
            )
            geometry_proximity_3 = g.GeometryProximity(geometry=delete_geometry_1)
        with g.Frame("6. Rows offset from the boundary (inwards) and guides (both sid"):
            capture = g.CaptureAttribute.point(geometry=mesh_to_curve)
            tangent = capture.items.vector(g.CurveTangent(), "Tangent")
            duplicate_elements = (
                capture.o.geometry
                >> g.CurveToPoints.evaluated()
                >> g.DuplicateElements.point(amount=border_rows * 2)
            )
            integer_math = duplicate_elements.o.duplicate_index // 2 + 1
            capture_1 = g.CaptureAttribute.point(geometry=a3d_resample_curve_sharp)
            tangent_1 = capture_1.items.vector(g.CurveTangent(), "Tangent")
            duplicate_elements_1 = (
                capture_1.o.geometry
                >> g.CurveToPoints.evaluated()
                >> g.DuplicateElements.point(amount=guide_rows * 2)
            )
            integer_math_1 = duplicate_elements_1.o.duplicate_index // 2 + 1
            vector_math_1 = g.CombineXYZ(x=tangent.output.y * -1.0, y=tangent.output.x).o.vector * ((duplicate_elements.o.duplicate_index.modulo(2) * 2.0 - 1.0) * integer_math * math_2)
            vector_math_2 = g.CombineXYZ(x=tangent_1.output.y * -1.0, y=tangent_1.output.x).o.vector * ((duplicate_elements_1.o.duplicate_index.modulo(2) * 2.0 - 1.0) * integer_math_1 * math_2)
            delete_geometry_2 = (
                duplicate_elements
                >> g.SetPosition(offset=vector_math_1)
                >> g.DeleteGeometry.point(selection=~compare | (math_7 < (integer_math * math_2 * 0.75).max(math_3)))
            )
            delete_geometry_3 = (
                duplicate_elements_1
                >> g.SetPosition(offset=vector_math_2)
                >> g.DeleteGeometry.point(selection=~compare | (math_7 < (integer_math_1 * math_2 * 0.75).max(math_3)))
            )
            delete_geometry_4 = (
                g.JoinGeometry(geometry=(delete_geometry_2, delete_geometry_3))
                >> g.MergeByDistance(distance=math_3)
                >> g.DeleteGeometry.point(selection=geometry_proximity_3.o.is_valid & (geometry_proximity_3.o.distance < math_3))
            )
        with g.Frame("7. Constrained triangulation of boundary, guides, rows and grid"):
            points_to_curves = g.PointsToCurves(points=g.JoinGeometry(geometry=(g.MeshToPoints(mesh=delete_geometry_1), delete_geometry_4)), curve_group_id=g.Index())
            fill_curve_1 = (
                g.JoinGeometry(geometry=(mesh_to_curve, set_position_3, points_to_curves))
                >> g.FillCurve()
            )
            with g.Frame("Make every face point up (+Z)"):
                flip_faces = (
                    fill_curve_1
                    >> g.FlipFaces(selection=g.Normal().o.normal.z < 0.0)
                )
            delete_geometry_5 = (
                flip_faces
                >> g.DeleteGeometry.face(selection=geometry_proximity_3.o.is_valid & (geometry_proximity_3.o.distance < math_1))
            )
        with g.Frame("8. Pair triangles into quads, never across a guide edge"):
            edge_vertices_2 = g.EdgeVertices()
            geometry_proximity_4 = g.GeometryProximity(geometry=set_position_2, sample_position=(edge_vertices_2.o.position_1 + edge_vertices_2.o.position_2) * 0.5, target_element="EDGES")
            boolean_math_4 = geometry_proximity_4.o.is_valid & (geometry_proximity_4.o.distance < math_1)
            paired_border = A3DTrianglesToQuads(Mesh=delete_geometry_5, **{"Eligible Edge": ~boolean_math_4}).o.mesh
            merge_by_distance = (
                g.JoinGeometry(geometry=(paired_border, delete_geometry_1))
                >> g.MergeByDistance(distance=math_1)
            )
            with g.Frame("Make every face point up (+Z)"):
                flip_faces_1 = (
                    merge_by_distance
                    >> g.FlipFaces(selection=g.Normal().o.normal.z < 0.0)
                )
        with g.Frame("9. Split faces into quads (tri -> 3, quad -> 4), no smoothing"):
            set_position_5 = A3DLinearFaceSubdivision(Mesh=flip_faces_1).o.mesh
        with g.Frame("10. Snap the boundary onto the curve, mark guide edges"):
            evaluate_on_domain_1 = g.Compare.integer.equal(g.EdgeNeighbors(), 1).o.result.edge.evaluate()
            boolean_math_10 = evaluate_on_domain_1 | (switch_3 < math_1)
            store_named_attribute = (
                set_position_5
                >> g.SetPosition(selection=evaluate_on_domain_1, position=g.GeometryProximity(geometry=g.CurveToMesh(curve=set_position), target_element="EDGES").o.position)
                >> g.StoreNamedAttribute.edge.boolean(name="guide_edge", value=boolean_math_4)
            )
        with g.Frame("11. Relax: move free vertices to their neighbour average"):
            relaxed = A3DRelaxPositions(Geometry=store_named_attribute, Selection=~boolean_math_10, Iterations=relax_iterations).o.geometry

        relaxed >> mesh
        named_attribute >> guide_edge
