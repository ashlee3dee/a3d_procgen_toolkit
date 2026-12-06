from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from .a3d_polygon_metrics_2d import A3DPolygonMetrics2D
from .a3d_curve_frontage import A3DCurveFrontage
from .a3d_oriented_bounds_2d import A3DOrientedBounds2D
from .a3d_planarize_polygons import A3DPlanarizePolygons


class A3DLotSubdivision(CustomGeometryGroup):
    _name = "A3D_Lot Subdivision"
    _color_tag = "GEOMETRY"
    _tree_properties = {"description": "Recursively divides horizontal polygons into smaller lots at their original elevations, optionally preserving boundary access. Holes are not supported.", "default_group_node_width": 220}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        curve = tree.inputs.geometry("Curve", description="Horizontal polygon curves or mesh boundaries. Each outline is independent without holes and retains its constant Z elevation")
        max_area = tree.inputs.float("Max Area", 200.0, description="Target maximum lot area. Lots may remain larger when Min Area, Min Frontage or Max Depth prevents a valid split", min_value=0.0)
        min_area = tree.inputs.float("Min Area", 60.0, description="Smallest lot a cut may create. Cuts that would leave a lot below this area are rejected, so a lot can stay above Max Area when no valid cut exists. Lots under twice this area are never split", min_value=0.0)
        split_variation = tree.inputs.float("Split Variation", 0.25, description="Random offset of each cut from the middle of the lot. 0 always splits in half, 1 allows any cut that keeps both lots above Min Area", min_value=0.0, max_value=1.0, subtype="FACTOR")
        seed = tree.inputs.integer("Seed", 0, description="Seed for the random cut positions")
        max_depth = tree.inputs.integer("Max Depth", 8, description="Maximum number of times a lot can be split. A polygon yields at most 2^Max Depth lots", min_value=1)
        align_to_longest_edge = tree.inputs.boolean("Align to Longest Edge", True, description="Use edge-aligned cuts. Require Frontage searches oriented bounds and original street-edge directions; otherwise the longest lot edge is used. Disable for world-axis cuts", structure_type="SINGLE", force_non_field=True)
        require_frontage = tree.inputs.boolean("Require Frontage", False, description="Search alternative cuts and reject any creating a lot with less than Min Frontage along the original polygon boundary. All outer edges count as roads", structure_type="SINGLE", force_non_field=True)
        min_frontage = tree.inputs.float("Min Frontage", 3.0, description="Minimum total shared road-boundary length for children of frontage-aware cuts. Ignored when Require Frontage is disabled. A corner-only contact does not count", min_value=0.0, subtype="DISTANCE")
        lots = tree.outputs.geometry("Lots", description="Closed counter-clockwise polygon curves at their source polygon elevations, one per lot, with Lot ID and Source Index fields")
        faces = tree.outputs.geometry("Faces", description="The lots as filled n-gon faces at their source polygon elevations, with Lot ID and Source Index fields")
        lot_id = tree.outputs.integer("Lot ID", description="Unique index of each lot. Available on both the curves and the faces")
        source_index = tree.outputs.integer("Source Index", description="Index of the input curve each lot was cut from. Available on both the curves and the faces")

        with g.Frame("1. Prepare: flatten to XY and remember the source"):
            prepared = A3DPlanarizePolygons(Geometry=curve)
            store_named_attribute = (
                prepared.o.curves
                >> g.StoreNamedAttribute.spline.integer(name="source_index", value=g.Index())
            )
        with g.Frame("Read the source index of the current lot"):
            named_attribute = g.NamedAttribute.integer("source_index")
        repeat_zone = g.RepeatZone(max_depth)
        geometry = repeat_zone.items.geometry(store_named_attribute, "Geometry")
        for_each = g.ForEachGeometryElementZone(geometry=geometry.current, domain="CURVE")
        source = for_each.items.integer(named_attribute.o.attribute, "Source")
        with g.Frame("2. Measure the lot (runs once per lot)"):
            with g.Frame("Edge vectors: each point to the next (XY)"):
                position_1 = g.Position()
                evaluate_at_index = position_1.o.position.point.at(g.OffsetPointInCurve(offset=1).o.point_index)
                vector_math = evaluate_at_index - position_1
                vector_math_1 = vector_math.length()
            with g.Frame("Longest edge: orients the cuts"):
                math_1 = g.AttributeStatistic.point.float(for_each.input.o.element, attribute=vector_math_1).o.max * 0.9999
                attribute_statistic = g.AttributeStatistic.point.float(for_each.input.o.element, attribute=(vector_math_1 >= math_1).switch.float(10_000_000_000.0, g.Index().o.index + 0.0))
                sample_index = g.SampleIndex.point.vector(for_each.input.o.element, vector_math, g.FloatToInteger(float=attribute_statistic.o.min))
            with g.Frame("Lot area (shoelace formula)"):
                math_3 = g.SampleIndex.spline.float(for_each.input.o.element, A3DPolygonMetrics2D().o.area, 0).o.value
            with g.Frame("Lot axes: U = longest edge, V = perpendicular"):
                switch = align_to_longest_edge.switch.vector((1.0, 0.0, 0.0), sample_index.o.value.normalize())
                combine_xyz = g.CombineXYZ(x=switch.y * -1.0, y=switch.x)
            with g.Frame("Lot size along U and V"):
                attribute_statistic_1 = g.AttributeStatistic.point.float(for_each.input.o.element, attribute=position_1.o.position.dot(switch))
                math_4 = attribute_statistic_1.o.max - attribute_statistic_1.o.min
                attribute_statistic_2 = g.AttributeStatistic.point.float(for_each.input.o.element, attribute=position_1.o.position.dot(combine_xyz))
                math_5 = attribute_statistic_2.o.max - attribute_statistic_2.o.min
                compare = math_4 >= math_5
        with g.Frame("3. Find the cut line (perpendicular to the longer side)"):
            with g.Frame("Cut direction"):
                math_6 = math_4.max(math_5)
                switch_1 = compare.switch.vector(combine_xyz, switch)
                combine_xyz_1 = g.CombineXYZ(x=switch_1.y * -1.0, y=switch_1.x)
                switch_2 = compare.switch.float(attribute_statistic_2.o.min, attribute_statistic_1.o.min)
                switch_3 = compare.switch.float((attribute_statistic_1.o.min + attribute_statistic_1.o.max) * -0.5, (attribute_statistic_2.o.min + attribute_statistic_2.o.max) * 0.5)
            with g.Frame("Cut position (random, respects Min Area)"):
                math_7 = g.RandomValue.float(-1.0, id=for_each.index, seed=seed + repeat_zone.iteration * 7919).o.value * split_variation
                math_8 = switch_2 + (0.5 + math_7 * (0.5 - min_area / math_3.max(0.000001)).max(0.0)) * math_6
            with g.Frame("Cutter box sizes (cover the whole lot)"):
                math_9 = (math_4 + math_5) * 2.0 + 2.0
                math_10 = math_6 * 0.5 + 1.0
        with g.Frame("4. Cut the lot with a boolean (handles concave lots)"):
            with g.Frame("Cutter box: side in front of the cut line"):
                position_2 = g.Position().o.position
                vector_math_2 = switch_1 * (math_8 + math_9 * 0.5 * 1.0) + combine_xyz_1.o.vector * switch_3 + switch_1 * (position_2.x * math_9)
                vector_math_3 = vector_math_2 + combine_xyz_1.o.vector * (position_2.y * math_9) + g.CombineXYZ(z=position_2.z * math_10 * 4.0)
                set_position = g.SetPosition(geometry=g.Cube(), position=vector_math_3)
            with g.Frame("Cutter box: side behind the cut line"):
                position_3 = g.Position().o.position
                vector_math_4 = switch_1 * (math_8 + math_9 * 0.5 * -1.0) + combine_xyz_1.o.vector * switch_3 + switch_1 * (position_3.x * math_9)
                vector_math_5 = vector_math_4 + combine_xyz_1.o.vector * (position_3.y * math_9) + g.CombineXYZ(z=position_3.z * math_10 * 4.0)
                set_position_1 = g.SetPosition(geometry=g.Cube(), position=vector_math_5)
            with g.Frame("Lot solid: extrude into a closed prism"):
                flip_faces = g.FlipFaces(mesh=g.FillCurve(curve=for_each.input.o.element, mode="N-gons"), selection=g.Normal().o.normal.z < 0.0)
                extrude_mesh = g.ExtrudeMesh(mesh=flip_faces, offset_scale=math_10, offset=(0.0, 0.0, 1.0), individual=False)
                merge_by_distance = g.MergeByDistance(geometry=g.JoinGeometry(geometry=(extrude_mesh, g.FlipFaces(mesh=flip_faces))), distance=math_6 * 0.000001)
            with g.Frame("Boolean: keep the lot inside each cutter box"):
                join_geometry = g.JoinGeometry(geometry=(g.MeshBoolean(mesh_2=(set_position, merge_by_distance), operation="INTERSECT"), g.MeshBoolean(mesh_2=(set_position_1, merge_by_distance), operation="INTERSECT")))
            with g.Frame("Extract outlines of the cut pieces"):
                with g.Frame("Keep upward faces (piece footprints)"):
                    delete_geometry = (
                        join_geometry
                        >> g.DeleteGeometry.face(selection=g.Normal().o.normal.z < 0.5)
                    )
                with g.Frame("Trace boundaries into closed curves"):
                    mesh_to_curve = (
                        delete_geometry
                        >> g.MeshToCurve(selection=g.Compare.integer.equal(g.EdgeNeighbors(), 1))
                    )
                with g.Frame("Remove leftover points on straight lines"):
                    position_4 = g.Position()
                    vector_math_6 = position_4.o.position - position_4.o.position.point.at(g.OffsetPointInCurve(offset=-1).o.point_index)
                    vector_math_7 = position_4.o.position.point.at(g.OffsetPointInCurve(offset=1).o.point_index) - position_4
                    compare_1 = vector_math_6.cross(vector_math_7).length() <= vector_math_6.length() * vector_math_7.length() * 0.001
                    delete_geometry_1 = (
                        mesh_to_curve
                        >> g.DeleteGeometry.point(selection=compare_1)
                    )
                with g.Frame("Flatten prism outlines to XY; keep source index"):
                    store_named_attribute_1 = (
                        delete_geometry_1
                        >> g.SetPosition(position=g.CombineXYZ(x=position_4.o.position.x, y=position_4.o.position.y))
                        >> g.StoreNamedAttribute.spline.integer(name="source_index", value=source.output)
                    )
        with g.Frame("5. Frontage mode: search street-connected cuts"):
            edge_vertices = g.EdgeVertices()
            with g.Frame("Only this lot's original outline counts as road"):
                compare_2 = g.Compare.integer.equal(g.NamedAttribute.integer("source_index").o.attribute, source.output)
                separate_geometry = g.SeparateGeometry.spline(store_named_attribute, compare_2)
                curve_to_mesh = g.CurveToMesh(curve=separate_geometry.o.selection)
                domain_size = g.DomainSize(geometry=curve_to_mesh)
                math_11 = math_6.max(1.0) * 0.00001
            position_5 = g.Position().o.position
            position_6 = g.Position().o.position
            a3d_oriented_bounds_2d = A3DOrientedBounds2D(Geometry=for_each.input.o.element)
            boolean_math = require_frontage & (math_3 > max_area) & (math_3 >= min_area * 2.0) & (math_6 > 0.000001)
            switch_4 = boolean_math.switch.integer(true=align_to_longest_edge.switch.integer(2, domain_size.o.edge_count + 2) * 6)
            repeat_zone_1 = g.RepeatZone(switch_4)
            best_lots = repeat_zone_1.items.geometry(for_each.input.o.element, "Best Lots")
            best_score = repeat_zone_1.items.float(1_000_000_000_000_000_000_000_000_000_000.0, "Best Score")
            float_to_integer = g.FloatToInteger(float=repeat_zone_1.iteration / 6.0, rounding_mode="FLOOR")
            random_value = g.RandomValue.float(-0.24, 0.24, for_each.index, seed + repeat_zone.iteration * 7919 + float_to_integer)
            index_switch = g.IndexSwitch.float(repeat_zone_1.iteration.modulo(6), (0.5 + random_value.o.value * split_variation, 0.5, 0.4, 0.6, 0.3, 0.7))
            switch_5 = g.Compare.integer.equal(float_to_integer, 0).o.result.switch.vector(align_to_longest_edge.switch.vector((0.0, 1.0, 0.0), a3d_oriented_bounds_2d.o.axis_v), align_to_longest_edge.switch.vector((1.0, 0.0, 0.0), a3d_oriented_bounds_2d.o.axis_u))
            sample_index_1 = g.SampleIndex.edge.vector(curve_to_mesh, edge_vertices.o.position_2 - edge_vertices.o.position_1, g.IntegerMath.maximum(float_to_integer.o.integer - 2))
            switch_6 = (float_to_integer < 2).switch.vector(sample_index_1.o.value.normalize(), switch_5)
            combine_xyz_2 = g.CombineXYZ(x=switch_6.y * -1.0, y=switch_6.x)
            attribute_statistic_3 = g.AttributeStatistic.point.float(for_each.input.o.element, attribute=g.Position().o.position.dot(switch_6))
            math_12 = attribute_statistic_3.o.min + index_switch.o.output * (attribute_statistic_3.o.max - attribute_statistic_3.o.min)
            attribute_statistic_4 = g.AttributeStatistic.point.float(for_each.input.o.element, attribute=g.Position().o.position.dot(combine_xyz_2))
            math_13 = (attribute_statistic_4.o.min + attribute_statistic_4.o.max) * 0.5
            vector_math_8 = switch_6 * (math_12 + math_9 * 0.5 * 1.0) + combine_xyz_2.o.vector * math_13 + switch_6 * (position_5.x * math_9)
            vector_math_9 = vector_math_8 + combine_xyz_2.o.vector * (position_5.y * math_9) + g.CombineXYZ(z=position_5.z * math_10 * 4.0)
            mesh_boolean = g.MeshBoolean(mesh_2=(g.SetPosition(geometry=g.Cube(), position=vector_math_9), merge_by_distance), operation="INTERSECT")
            vector_math_10 = switch_6 * (math_12 + math_9 * 0.5 * -1.0) + combine_xyz_2.o.vector * math_13 + switch_6 * (position_6.x * math_9)
            vector_math_11 = vector_math_10 + combine_xyz_2.o.vector * (position_6.y * math_9) + g.CombineXYZ(z=position_6.z * math_10 * 4.0)
            mesh_boolean_1 = g.MeshBoolean(mesh_2=(g.SetPosition(geometry=g.Cube(), position=vector_math_11), merge_by_distance), operation="INTERSECT")
            join_geometry_1 = g.JoinGeometry(geometry=(mesh_boolean, mesh_boolean_1))
            with g.Frame("Keep upward faces (piece footprints)"):
                delete_geometry_2 = (
                    join_geometry_1
                    >> g.DeleteGeometry.face(selection=g.Normal().o.normal.z < 0.5)
                )
            mesh_to_curve_1 = (
                delete_geometry_2
                >> g.MeshToCurve(selection=g.Compare.integer.equal(g.EdgeNeighbors(), 1))
            )
            with g.Frame("Remove leftover points on straight lines"):
                position_7 = g.Position()
                vector_math_12 = position_7.o.position - position_7.o.position.point.at(g.OffsetPointInCurve(offset=-1).o.point_index)
                vector_math_13 = position_7.o.position.point.at(g.OffsetPointInCurve(offset=1).o.point_index) - position_7
                compare_3 = vector_math_12.cross(vector_math_13).length() <= vector_math_12.length() * vector_math_13.length() * 0.001
                delete_geometry_3 = (
                    mesh_to_curve_1
                    >> g.DeleteGeometry.point(selection=compare_3)
                )
            with g.Frame("Flatten prism outlines to XY; keep source index"):
                store_named_attribute_2 = (
                    delete_geometry_3
                    >> g.SetPosition(position=g.CombineXYZ(x=position_7.o.position.x, y=position_7.o.position.y))
                    >> g.StoreNamedAttribute.spline.integer(name="source_index", value=source.output)
                )
            a3d_curve_frontage = A3DCurveFrontage(Curves=store_named_attribute_2, Boundary=separate_geometry.o.selection, **{"Min Frontage": min_frontage}, Tolerance=math_11)
            for_each_1 = g.ForEachGeometryElementZone(geometry=a3d_curve_frontage.o.curves, domain="CURVE")
            curve_1 = for_each_1.generated_items.geometry(for_each_1.input.o.element, "Curve")
            area = for_each_1.generated_items.float(name="Area", domain="CURVE")
            weighted_shape = for_each_1.generated_items.float(name="Weighted Shape", domain="CURVE")
            a3d_oriented_bounds_2d_1 = A3DOrientedBounds2D(Geometry=for_each_1.input.o.element)
            math_15 = g.SampleIndex.spline.float(for_each_1.input.o.element, A3DPolygonMetrics2D().o.area, 0).o.value
            math_16 = a3d_oriented_bounds_2d_1.o.size_u.max(a3d_oriented_bounds_2d_1.o.size_v) / a3d_oriented_bounds_2d_1.o.size_u.min(a3d_oriented_bounds_2d_1.o.size_v).max(0.000001)
            math_15 >> area.input
            math_16 * math_15 >> weighted_shape.input
            store_named_attribute_3 = g.StoreNamedAttribute.spline.float(curve_1.output, name="_a3d_child_area", value=area.output)
            store_named_attribute_4 = g.StoreNamedAttribute.spline.float(store_named_attribute_3, name="_a3d_child_shape", value=weighted_shape.output)
            with g.Frame("Reject inland children; prefer balanced compact lots"):
                attribute_statistic_5 = g.AttributeStatistic.spline.float(store_named_attribute_4, attribute=g.NamedAttribute.float("_a3d_child_area").o.attribute)
                attribute_statistic_6 = g.AttributeStatistic.spline.float(store_named_attribute_4, attribute=g.NamedAttribute.float("_a3d_child_shape").o.attribute)
                attribute_statistic_7 = g.AttributeStatistic.spline.float(store_named_attribute_4, attribute=g.NamedAttribute.boolean("a3d_has_frontage").o.attribute.switch.float(true=1.0))
                boolean_math_1 = (g.DomainSize(geometry=store_named_attribute_4, component="CURVE").o.spline_count >= 2) & (attribute_statistic_7.o.min > 0.5)
                math_17 = (attribute_statistic_5.o.max + attribute_statistic_6.o.sum * 0.1) / math_3.max(0.000001)
                boolean_math_2 = boolean_math_1 & (attribute_statistic_5.o.min >= min_area * 0.999) & (switch_6.length() > 0.5)
                boolean_math_3 = boolean_math_2 & (math_17 < best_score.current)
                switch_7 = boolean_math_3.switch.float(best_score.current, math_17)
                switch_8 = boolean_math_3.switch.geometry(best_lots.current, store_named_attribute_4)
            switch_8 >> best_lots.next
            switch_7 >> best_score.next
        with g.Frame("6. Decide: keep the cut, or leave the lot as it is"):
            with g.Frame("Reject slivers (pieces under Min Area)"):
                attribute_statistic_8 = g.AttributeStatistic.spline.float(store_named_attribute_1, attribute=A3DPolygonMetrics2D().o.area)
                compare_4 = attribute_statistic_8.o.min >= min_area * 0.999
            with g.Frame("Split only lots over Max Area"):
                switch_9 = require_frontage.switch.geometry(compare_4.switch.geometry(for_each.input.o.element, store_named_attribute_1), best_lots.result)
                switch_10 = ((math_3 > max_area) & (math_3 >= min_area * 2.0) & (math_6 > 0.000001)).switch.geometry(for_each.input.o.element, switch_9)
        geometry_result = for_each.generated_items.geometry(switch_10, "Geometry")
        geometry_result.output >> geometry.next
        with g.Frame("7. Finish: orient, number and fill the lots"):
            with g.Frame("Make lots counter-clockwise"):
                reverse_curve = (
                    geometry.result
                    >> g.ReverseCurve(selection=A3DPolygonMetrics2D().o.winding < 0.0)
                )
            with g.Frame("Number the lots"):
                store_named_attribute_5 = (
                    reverse_curve
                    >> g.StoreNamedAttribute.spline.integer(name="lot_id", value=g.Index())
                )
            with g.Frame("Field outputs"):
                named_attribute_1 = g.NamedAttribute.integer("lot_id")
                named_attribute_2 = g.NamedAttribute.integer("source_index")
            with g.Frame("Remove internal cut-scoring and frontage attributes"):
                remove_named_attribute = (
                    g.RemoveNamedAttribute(geometry=store_named_attribute_5, name="_a3d_child_area")
                    >> g.RemoveNamedAttribute(name="_a3d_child_shape")
                    >> g.RemoveNamedAttribute(name="a3d_frontage_length")
                    >> g.RemoveNamedAttribute(name="a3d_has_frontage")
                )
            switch_11 = require_frontage.switch.geometry(store_named_attribute_5, remove_named_attribute)
            with g.Frame("Fill each 2D lot (with Lot ID and Source Index)"):
                for_each_2 = g.ForEachGeometryElementZone(geometry=switch_11, domain="CURVE")
                source_1 = for_each_2.items.integer(g.NamedAttribute.integer("source_index").o.attribute, "Source")
                filled = for_each_2.generated_items.geometry(
                    g.FillCurve(curve=for_each_2.input.o.element, mode="N-gons")
                    >> g.SetPosition(offset=g.CombineXYZ(z=g.SampleIndex.point.vector(prepared.o.height_reference, g.Position(), source_1.output).o.value.z)),
                    "Faces",
                )
                lot_id_1 = for_each_2.generated_items.integer(name="Lot ID", domain="FACE")
                source_index_1 = for_each_2.generated_items.integer(name="Source Index", domain="FACE")
                for_each_2.index >> lot_id_1.input
                source_1.output >> source_index_1.input
                (
                    g.StoreNamedAttribute.face.integer(filled.output, name="lot_id", value=lot_id_1.output)
                    >> g.StoreNamedAttribute.face.integer(name="source_index", value=source_index_1.output)
                    >> faces
                )

        with g.Frame("8. Restore each lot's source polygon elevation"):
            elevation = g.SampleIndex.point.vector(prepared.o.height_reference, g.Position(), g.NamedAttribute.integer("source_index").o.attribute).o.value.z
            g.SetPosition(geometry=switch_11, offset=g.CombineXYZ(z=elevation)) >> lots
        named_attribute_1 >> lot_id
        named_attribute_2 >> source_index
