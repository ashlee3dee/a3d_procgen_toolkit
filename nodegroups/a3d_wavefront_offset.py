from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from ._wavefront_builders import initialize_wavefront, vertex_kinematics, edge_event_times, apply_edge_event, apply_split_event
from .a3d_linked_cycle_info import A3DLinkedCycleInfo
from .a3d_planarize_polygons import A3DPlanarizePolygons


class A3DWavefrontOffset(CustomGeometryGroup):
    _name = "A3D_Wavefront Offset"
    _color_tag = "GEOMETRY"
    _tree_properties = {"description": "Offsets horizontal polygon outlines with sharp corners, preserving each polygon elevation while splitting or removing collapsed loops. Holes are not supported.", "default_group_node_width": 220}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        curve = tree.inputs.geometry("Curve", description="Horizontal polygon curves or mesh boundaries at arbitrary Z elevations. Each outline is independent and must have constant Z; holes are not supported")
        distance = tree.inputs.float("Distance", 0.1, description="How far the wavefront moves from the outline before stopping. Positive values inset (shrink) the polygons, negative values outset (grow) them", subtype="DISTANCE")
        tolerance = tree.inputs.float("Tolerance", 0.00001, description="Distance below which events and points are treated as coincident. Raised automatically for large polygons to stay above float precision", min_value=0.0, subtype="DISTANCE")
        curves = tree.outputs.geometry("Curves", description="Closed curves of the offset loops, at their source polygon elevations, with the same winding as the input polygons. Empty when every loop has collapsed, which can only happen when insetting")

        with g.Frame("1. Prepare independent polygon loops"):
            with g.Frame("Collect horizontal polygons at their own heights"):
                prepared = A3DPlanarizePolygons(Geometry=curve)
            for_each = g.ForEachGeometryElementZone(geometry=prepared.o.curves, domain="CURVE")
            with g.Frame("Initialize oriented wavefront loops"):
                store_named_attribute_2 = initialize_wavefront(for_each.input.o.element, distance < 0.0, remember_winding=True)
            boolean_math_1 = g.NamedAttribute.boolean("sk_dead").o.attribute | g.NamedAttribute.boolean("sk_collapsed").o.attribute
            accumulate_field_2 = g.NamedAttribute.boolean("sk_dead").o.attribute.switch.integer(1).point.trailing()
        with g.Frame("2. Simulate wavefront events"):
            bounding_box = g.BoundingBox(geometry=store_named_attribute_2)
            integer_math_1 = g.DomainSize(geometry=store_named_attribute_2, component="POINTCLOUD").o.point_count * 2 + 4
            repeat_zone = g.RepeatZone(integer_math_1)
            wavefront = repeat_zone.items.geometry(store_named_attribute_2, "Wavefront")
            offset = repeat_zone.items.float(name="Offset")
            with g.Frame("Shared wavefront velocities and edge-event times"):
                store_named_attribute_3 = vertex_kinematics(wavefront.current)
                store_named_attribute_4 = edge_event_times(store_named_attribute_3)
            domain_size = g.DomainSize(geometry=wavefront.current, component="POINTCLOUD")
            integer_math_2 = g.Index().o.index // domain_size.o.point_count
            integer_math_3 = g.Index().o.index - integer_math_2 * domain_size.o.point_count
            math_2 = (abs(distance) - offset.current).max(0.0)
            sample_index_5 = g.SampleIndex.point.vector(store_named_attribute_4, g.NamedAttribute.vector("sk_dir").o.attribute, integer_math_3)
            sample_index_6 = g.SampleIndex.point.integer(store_named_attribute_4, g.NamedAttribute.integer("sk_next").o.attribute, integer_math_3)
            sample_index_7 = g.SampleIndex.point.vector(store_named_attribute_4, g.Position(), integer_math_3)
            sample_index_8 = g.SampleIndex.point.vector(store_named_attribute_4, g.NamedAttribute.vector("sk_vel").o.attribute, integer_math_3)
            sample_index_9 = g.SampleIndex.point.vector(store_named_attribute_4, g.NamedAttribute.vector("sk_vel").o.attribute, sample_index_6)
            combine_xyz = g.CombineXYZ(x=sample_index_5.o.value.y * -1.0, y=sample_index_5.o.value.x)
            store_named_attribute_5 = g.StoreNamedAttribute.point.integer(store_named_attribute_4, name="sk_idx", value=g.Index())
            delete_geometry = g.DeleteGeometry.point(store_named_attribute_5, ~(g.NamedAttribute.boolean("sk_reflex").o.attribute & (math_2 > 0.0)))
            domain_size_1 = g.DomainSize(geometry=delete_geometry, component="POINTCLOUD")
            points = g.Points(count=domain_size_1.o.point_count * domain_size.o.point_count)
            sample_index_10 = g.SampleIndex.point.vector(delete_geometry, g.Position(), integer_math_2)
            sample_index_11 = g.SampleIndex.point.vector(delete_geometry, g.NamedAttribute.vector("sk_vel").o.attribute, integer_math_2)
            sample_index_12 = g.SampleIndex.point.integer(delete_geometry, g.NamedAttribute.integer("sk_prev").o.attribute, integer_math_2)
            sample_index_13 = g.SampleIndex.point.integer(delete_geometry, g.NamedAttribute.integer("sk_next").o.attribute, integer_math_2)
            sample_index_14 = g.SampleIndex.point.integer(delete_geometry, g.NamedAttribute.integer("sk_idx").o.attribute, integer_math_2)
            boolean_math_2 = g.Compare.integer.not_equal(integer_math_3, sample_index_14).o.result & g.Compare.integer.not_equal(integer_math_3, sample_index_12)
            boolean_math_3 = boolean_math_2 & g.Compare.integer.not_equal(integer_math_3, sample_index_13) & g.Compare.integer.not_equal(sample_index_6, sample_index_12)
            math_3 = tolerance.max((bounding_box.o.max - bounding_box.o.min).length() * 0.00001)
            math_3.node.mute = True
            math_4 = math_3 * -1.0
            vector_math_4 = (sample_index_10.o.value - sample_index_7).dot(combine_xyz)
            math_5 = 1.0 - sample_index_11.o.value.dot(combine_xyz)
            math_6 = vector_math_4 / math_5.max(0.000000001)
            vector_math_5 = sample_index_10.o.value + sample_index_11.o.value * math_6
            vector_math_6 = (vector_math_5 - (sample_index_7.o.value + sample_index_8.o.value * math_6)).dot(sample_index_5)
            boolean_math_4 = boolean_math_3 & (math_5 > 0.000001) & (vector_math_4 > math_4) & (math_6 > math_4) & (vector_math_6 > math_4)
            vector_math_7 = g.SampleIndex.point.vector(store_named_attribute_4, g.Position(), sample_index_6).o.value + sample_index_9.o.value * math_6
            switch_5 = (boolean_math_4 & ((vector_math_7 - vector_math_5).dot(sample_index_5) > math_4)).switch.float(1_000_000_000_000_000_000_000_000_000_000.0, math_6.max(0.0))
            with g.Frame("Select event"):
                domain_size_2 = g.DomainSize(geometry=wavefront.current, component="POINTCLOUD")
                attribute_statistic = g.AttributeStatistic.point.float(store_named_attribute_4, attribute=g.NamedAttribute.float("sk_tedge").o.attribute)
                switch_6 = (domain_size_2.o.point_count > 0).switch.float(1_000_000_000_000_000_000_000_000_000_000.0, attribute_statistic.o.min)
                switch_7 = (g.NamedAttribute.float("sk_tedge").o.attribute <= switch_6).switch.float(2_000_000_000.0, g.Index().o.index + 0.0)
                float_to_integer = g.FloatToInteger(float=g.AttributeStatistic.point.float(store_named_attribute_4, attribute=switch_7).o.min)
                switch_8 = (domain_size_1.o.point_count * domain_size_2.o.point_count > 0).switch.float(1_000_000_000_000_000_000_000_000_000_000.0, g.AttributeStatistic.point.float(points, attribute=switch_5).o.min)
                compare_3 = switch_6 <= switch_8
                boolean_math_5 = (switch_6 < 100_000_000_000_000_000_000_000_000_000.0) | (switch_8 < 100_000_000_000_000_000_000_000_000_000.0)
                math_7 = compare_3.switch.float(switch_8, switch_6).max(0.0)
                boolean_math_6 = boolean_math_5 & (math_7 <= math_2)
                boolean_math_7 = boolean_math_6 & ~compare_3
                boolean_math_8 = boolean_math_6 & compare_3
                switch_9 = boolean_math_6.switch.float(math_2, math_7)
                attribute_statistic_1 = g.AttributeStatistic.point.float(points, attribute=(switch_5 <= switch_8).switch.float(2_000_000_000.0, g.Index().o.index + 0.0))
                float_to_integer_1 = g.FloatToInteger(float=attribute_statistic_1.o.min)
                integer_math_4 = float_to_integer_1.o.integer // domain_size_2.o.point_count
                integer_math_5 = float_to_integer_1.o.integer - integer_math_4 * domain_size_2.o.point_count
                sample_index_15 = g.SampleIndex.point.integer(delete_geometry, g.NamedAttribute.integer("sk_idx").o.attribute, integer_math_4)
            math_8 = offset.current + switch_9
            with g.Frame("Shared edge-collapse or reflex-split updates"):
                store_named_attribute_6, collapse_position = apply_edge_event(store_named_attribute_4, float_to_integer, switch_9, math_8, math_3)
                set_position_1, store_named_attribute_7, store_named_attribute_8 = apply_split_event(store_named_attribute_4, sample_index_15, integer_math_5, switch_9, math_8)
                join_geometry = g.JoinGeometry(geometry=(store_named_attribute_7, store_named_attribute_8))
            switch_13 = boolean_math_7.switch.geometry(boolean_math_8.switch.geometry(set_position_1, store_named_attribute_6), join_geometry)
            sample_index_33 = g.SampleIndex.point.integer(switch_13, g.NamedAttribute.integer("sk_next").o.attribute, g.NamedAttribute.integer("sk_next").o.attribute)
            sample_index_34 = g.SampleIndex.point.integer(switch_13, g.NamedAttribute.integer("sk_next").o.attribute, sample_index_33)
            sample_index_35 = g.SampleIndex.point.vector(switch_13, g.Position(), g.NamedAttribute.integer("sk_next").o.attribute)
            sample_index_36 = g.SampleIndex.point.vector(switch_13, g.Position(), sample_index_33)
            boolean_math_11 = g.Compare.integer.equal(sample_index_34, g.Index()).o.result & ((g.Position().o.position - sample_index_35).length() <= math_3)
            boolean_math_12 = boolean_math_11 & ((g.Position().o.position - sample_index_36).length() <= math_3) & ((sample_index_35.o.value - sample_index_36).length() <= math_3)
            store_named_attribute_9 = g.StoreNamedAttribute.point.boolean(switch_13, name="sk_collapsed", value=g.Compare.integer.equal(sample_index_33, g.Index()).o.result | boolean_math_12)
            store_named_attribute_10 = g.StoreNamedAttribute.point.boolean(store_named_attribute_9, name="sk_dead", value=boolean_math_1)
            sample_index_37 = g.SampleIndex.point.integer(store_named_attribute_10, accumulate_field_2, g.NamedAttribute.integer("sk_next").o.attribute)
            sample_index_38 = g.SampleIndex.point.integer(store_named_attribute_10, accumulate_field_2, g.NamedAttribute.integer("sk_prev").o.attribute)
            delete_geometry_1 = (
                g.StoreNamedAttribute.point.integer(store_named_attribute_10, name="sk_next", value=sample_index_37)
                >> g.StoreNamedAttribute.point.integer(name="sk_prev", value=sample_index_38)
                >> g.DeleteGeometry.point(selection=g.NamedAttribute.boolean("sk_dead").o.attribute)
            )
            delete_geometry_1 >> wavefront.next
            math_8 >> offset.next
        with g.Frame("3. Reconstruct results and restore polygon elevations"):
            with g.Frame("Loops to curves"):
                cycles = A3DLinkedCycleInfo(Points=wavefront.result, **{"Next Index": g.NamedAttribute.integer("sk_next").o.attribute})
                cycle_points = cycles.o.points
                count = g.DomainSize(cycle_points, component="POINTCLOUD").o.point_count
                source_edge = g.SampleIndex.point.integer(cycle_points, g.NamedAttribute.integer("sk_eid").o.attribute, g.Index()).o.value
                clockwise = g.SampleIndex.point.boolean(store_named_attribute_2, g.NamedAttribute.boolean("sk_cw").o.attribute, source_edge).o.value
                rank = g.SampleIndex.point.integer(cycle_points, cycles.o.rank, g.Index()).o.value
                cycle_id = g.SampleIndex.point.integer(cycle_points, cycles.o.cycle_id, g.Index()).o.value
                set_spline_cyclic = g.Points(count=count, position=g.SampleIndex.point.vector(cycle_points, g.Position(), g.Index())) >> g.PointsToCurves(curve_group_id=cycle_id, weight=clockwise.switch.float(rank * -1.0, rank)) >> g.SetSplineCyclic(cyclic=True)
            with g.Frame("Restore source polygon elevation before joining"):
                elevation = g.SampleIndex.point.vector(prepared.o.height_reference, g.Position(), for_each.index).o.value.z
                offset_curve = for_each.generated_items.geometry(g.SetPosition(geometry=set_spline_cyclic, offset=g.CombineXYZ(z=elevation)), "Curve")

            offset_curve.output >> curves
