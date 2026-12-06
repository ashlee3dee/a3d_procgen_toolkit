from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from .a3d_linear_face_subdivision import A3DLinearFaceSubdivision
from .a3d_relax_positions import A3DRelaxPositions
from .a3d_collect_planar_outlines import A3DCollectPlanarOutlines
from .a3d_pair_triangles_to_quads import A3DTrianglesToQuads


class A3D2DQuadFill(CustomGeometryGroup):
    _name = "A3D_2D Quad Fill"
    _color_tag = "GEOMETRY"
    _tree_properties = {"description": "Fills evenly resampled closed XY outlines with an all-quad mesh that follows the boundary.", "default_group_node_width": 220}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        curve = tree.inputs.geometry("Curve", description="Closed curves to fill, already resampled to an even point spacing (e.g. with A3D_Resample Curve Sharp). Output quads are half that spacing")
        border_rows = tree.inputs.integer("Border Rows", 2, description="Rows of transition points between the outline and the interior grid", min_value=0, max_value=16)
        relax_iterations = tree.inputs.integer("Relax Iterations", 10, description="Smoothing iterations applied to the interior vertices", min_value=0)
        mesh = tree.outputs.geometry("Mesh", description="Quad mesh filling the curves")

        with g.Frame("1. Collect XY curves and open mesh boundaries"):
            set_position = A3DCollectPlanarOutlines(Geometry=curve).o.curves
        with g.Frame("2. Cell size = the outline's typical point spacing"):
            with g.Frame("Median ignores the odd short segment next to a corner"):
                edge_vertices = g.EdgeVertices()
                attribute_statistic = g.AttributeStatistic.edge.float(g.CurveToMesh(curve=set_position), attribute=(edge_vertices.o.position_1 - edge_vertices.o.position_2).length())
            with g.Frame("Collapse tiny segments, e.g. between two font corners"):
                mesh_to_curve_1 = (
                    g.CurveToMesh(curve=set_position)
                    >> g.MergeByDistance(distance=attribute_statistic.o.median * 0.25, mode="Connected")
                    >> g.MeshToCurve()
                )
            math_1 = attribute_statistic.o.median * 0.001
            math_2 = attribute_statistic.o.median * 1.0
            math_3 = attribute_statistic.o.median * 0.6
            curve_to_mesh = g.CurveToMesh(curve=mesh_to_curve_1)
            fill_curve = g.FillCurve(curve=mesh_to_curve_1)
        with g.Frame("3. Square grid over the bounding box, plus one spare cell"):
            bounding_box = g.BoundingBox(geometry=mesh_to_curve_1)
            vector = bounding_box.o.max - bounding_box.o.min
            math_4 = (vector.x / attribute_statistic.o.median).ceil() + 2.0
            math_5 = (vector.y / attribute_statistic.o.median).ceil() + 2.0
            transform_geometry = (
                g.Grid(size_x=math_4 * attribute_statistic.o.median, size_y=math_5 * attribute_statistic.o.median, vertices_x=g.FloatToInteger(float=math_4, rounding_mode="FLOOR").o.integer + 1, vertices_y=g.FloatToInteger(float=math_5, rounding_mode="FLOOR").o.integer + 1)
                >> g.TransformGeometry(translation=(bounding_box.o.min + bounding_box.o.max) * g.CombineXYZ(x=0.5, y=0.5))
            )
        with g.Frame("Distance tests against the outline"):
            compare = g.GeometryProximity(geometry=fill_curve).o.distance < math_1
            geometry_proximity = g.GeometryProximity(geometry=curve_to_mesh, target_element="EDGES")
        with g.Frame("4. Keep grid cells deep inside, beyond the border rows"):
            boolean_math = compare & (geometry_proximity.o.distance > attribute_statistic.o.median * 0.75) & (geometry_proximity.o.distance >= border_rows * math_2 + math_3).point.evaluate()
            delete_geometry = (
                transform_geometry
                >> g.DeleteGeometry.face(selection=~boolean_math)
            )
            geometry_proximity_1 = g.GeometryProximity(geometry=delete_geometry)
        with g.Frame("5. Border rows: copies of the outline points pushed inwards"):
            with g.Frame("Inward direction = tangent rotated 90 degrees"):
                capture = g.CaptureAttribute.point(geometry=mesh_to_curve_1)
                tangent = capture.items.vector(g.CurveTangent(), "Tangent")
                combine_xyz = g.CombineXYZ(x=tangent.output.y * -1.0, y=tangent.output.x)
            with g.Frame("Two copies per row, one each way (holes wind backwards)"):
                duplicate_elements = (
                    capture.o.geometry
                    >> g.CurveToPoints.evaluated()
                    >> g.DuplicateElements.point(amount=border_rows * 2)
                )
                integer_math = duplicate_elements.o.duplicate_index // 2 + 1
                vector_math = combine_xyz.o.vector * ((duplicate_elements.o.duplicate_index.modulo(2) * 2.0 - 1.0) * integer_math * math_2)
                set_position_1 = duplicate_elements >> g.SetPosition(offset=vector_math)
            with g.Frame("Drop points outside, near the outline, crowded or on grid"):
                delete_geometry_1 = (
                    set_position_1
                    >> g.DeleteGeometry.point(selection=~compare | (geometry_proximity.o.distance < (integer_math * math_2 * 0.75).max(math_3)))
                    >> g.MergeByDistance(distance=math_3)
                    >> g.DeleteGeometry.point(selection=geometry_proximity_1.o.is_valid & (geometry_proximity_1.o.distance < math_3))
                )
        with g.Frame("6. Triangulate the outline, rows and grid corners"):
            with g.Frame("Single-point curves become extra vertices inside Fill Curve"):
                points_to_curves = g.PointsToCurves(points=g.JoinGeometry(geometry=(g.MeshToPoints(mesh=delete_geometry), delete_geometry_1)), curve_group_id=g.Index())
            fill_curve_1 = (
                g.JoinGeometry(geometry=(mesh_to_curve_1, points_to_curves))
                >> g.FillCurve()
            )
            with g.Frame("Make every face point up (+Z)"):
                flip_faces = (
                    fill_curve_1
                    >> g.FlipFaces(selection=g.Normal().o.normal.z < 0.0)
                )
            with g.Frame("Remove triangles over grid cells (the cells replace them)"):
                delete_geometry_2 = (
                    flip_faces
                    >> g.DeleteGeometry.face(selection=geometry_proximity_1.o.is_valid & (geometry_proximity_1.o.distance < math_1))
                )
        with g.Frame("7. Pair border triangles into convex quads"):
            join_geometry = A3DTrianglesToQuads(Mesh=delete_geometry_2).o.mesh
        with g.Frame("Join the border with the grid and weld shared vertices"):
            merge_by_distance = (
                g.JoinGeometry(geometry=(join_geometry, delete_geometry))
                >> g.MergeByDistance(distance=math_1)
            )
            with g.Frame("Make every face point up (+Z)"):
                flip_faces_1 = (
                    merge_by_distance
                    >> g.FlipFaces(selection=g.Normal().o.normal.z < 0.0)
                )
        with g.Frame("8. Split faces into quads (tri -> 3, quad -> 4), no smoothing"):
            set_position_3 = A3DLinearFaceSubdivision(Mesh=flip_faces_1).o.mesh
        with g.Frame("9. Snap the boundary onto the original curve"):
            evaluate_on_domain_1 = g.Compare.integer.equal(g.EdgeNeighbors(), 1).o.result.edge.evaluate()
            set_position_4 = (
                set_position_3
                >> g.SetPosition(selection=evaluate_on_domain_1, position=g.GeometryProximity(geometry=g.CurveToMesh(curve=set_position), target_element="EDGES").o.position)
            )
        with g.Frame("10. Relax: move inner vertices to their neighbour average"):
            relaxed = A3DRelaxPositions(Geometry=set_position_4, Selection=~evaluate_on_domain_1, Iterations=relax_iterations).o.geometry

        relaxed >> mesh
