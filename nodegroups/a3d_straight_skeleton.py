from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from ._wavefront_builders import initialize_wavefront, vertex_kinematics, edge_event_times, apply_edge_event, apply_split_event
from .a3d_planarize_polygons import A3DPlanarizePolygons


class A3DStraightSkeleton(CustomGeometryGroup):
    _name = "A3D_Straight Skeleton"
    _color_tag = "GEOMETRY"
    _tree_properties = {"description": "Traces the inward collapse of horizontal polygons to form straight skeletons at their original elevations. Holes are not supported.", "default_group_node_width": 220}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        curve = tree.inputs.geometry("Curve", description="Horizontal polygon curves or mesh boundaries at arbitrary Z elevations. Each outline is independent and must have constant Z; holes are not supported")
        include_boundary = tree.inputs.boolean("Include Boundary", True, description="Add the polygon outline to the skeleton. These edges have Is Boundary set")
        tolerance = tree.inputs.float("Tolerance", 0.00001, description="Distance below which events and points are treated as coincident. Raised automatically for large polygons to stay above float precision", min_value=0.0, subtype="DISTANCE")
        skeleton = tree.outputs.geometry("Skeleton", description="Skeleton edges at source polygon elevations, with relative 'offset' point and 'is_boundary' edge attributes")
        offset = tree.outputs.float("Offset", description="Offset (time) at which each skeleton point is reached: the distance inward from the polygon outline. Use it as height for roofs")
        facet_a = tree.outputs.integer("Facet A", description="On skeleton edges, the roof facet on one side: the index of the curve point its polygon edge starts from. -1 outside the polygon")
        facet_b = tree.outputs.integer("Facet B", description="On skeleton edges, the roof facet on the other side. Outline edges have only Facet A")
        is_boundary = tree.outputs.boolean("Is Boundary", description="True on the polygon outline edges (requires Include Boundary)")

        with g.Frame("1. Prepare independent polygon loops"):
            boolean_math = ~g.Compare.integer.equal(g.NamedAttribute.integer("sk_next").o.attribute, g.Index()).o.result
            boolean_math_1 = g.NamedAttribute.boolean("sk_dead").o.attribute | g.NamedAttribute.boolean("sk_collapsed").o.attribute
            named_attribute = g.NamedAttribute.float("offset")
            named_attribute_1 = g.NamedAttribute.boolean("is_boundary")
            named_attribute_2 = g.NamedAttribute.integer("facet_a")
            named_attribute_3 = g.NamedAttribute.integer("facet_b")
            with g.Frame("Collect polygons and record their elevations"):
                prepared = A3DPlanarizePolygons(Geometry=curve)
                store_named_attribute = g.StoreNamedAttribute.spline.integer(prepared.o.curves, name="sk_first_point", value=g.PointsOfCurve().o.point_index)
            for_each = g.ForEachGeometryElementZone(geometry=store_named_attribute, domain="CURVE")
            sample_index = g.SampleIndex.spline.integer(for_each.input.o.element, g.NamedAttribute.integer("sk_first_point").o.attribute)
            store_named_attribute_1 = (
                g.CurveToMesh(curve=for_each.input.o.element)
                >> g.DeleteGeometry.point(selection=~include_boundary)
                >> g.StoreNamedAttribute.point.float(name="offset")
                >> g.StoreNamedAttribute.edge.boolean(name="is_boundary", value=True)
                >> g.StoreNamedAttribute.edge.integer(name="facet_a", value=g.EdgeVertices().o.vertex_index_1)
                >> g.StoreNamedAttribute.edge.integer(name="facet_b", value=-1)
            )
            with g.Frame("Initialize oriented wavefront loops"):
                store_named_attribute_4 = initialize_wavefront(for_each.input.o.element)
                accumulate_field_2 = g.NamedAttribute.boolean("sk_dead").o.attribute.switch.integer(1).point.trailing()
        with g.Frame("2. Simulate wavefront events"):
            bounding_box = g.BoundingBox(geometry=store_named_attribute_4)
            integer_math_1 = g.DomainSize(geometry=store_named_attribute_4, component="POINTCLOUD").o.point_count * 4 + 4
            repeat_zone = g.RepeatZone(integer_math_1)
            wavefront = repeat_zone.items.geometry(store_named_attribute_4, "Wavefront")
            skeleton_1 = repeat_zone.items.geometry(name="Skeleton")
            offset_1 = repeat_zone.items.float(name="Offset")
            with g.Frame("Shared wavefront velocities and edge-event times"):
                store_named_attribute_5 = vertex_kinematics(wavefront.current)
                store_named_attribute_6 = edge_event_times(store_named_attribute_5)
            domain_size = g.DomainSize(geometry=wavefront.current, component="POINTCLOUD")
            domain_size_1 = g.DomainSize(geometry=wavefront.current, component="POINTCLOUD")
            domain_size_2 = g.DomainSize(geometry=wavefront.current, component="POINTCLOUD")
            integer_math_2 = g.Index().o.index // domain_size.o.point_count
            integer_math_3 = g.Index().o.index - integer_math_2 * domain_size.o.point_count
            math_2 = tolerance.max((bounding_box.o.max - bounding_box.o.min).length() * 0.00001)
            math_2.node.mute = True
            math_3 = math_2 * -1.0
            math_4 = math_2 * 2.0
            attribute_statistic = g.AttributeStatistic.point.float(store_named_attribute_6, attribute=g.NamedAttribute.float("sk_tedge").o.attribute)
            sample_index_6 = g.SampleIndex.point.vector(store_named_attribute_6, g.NamedAttribute.vector("sk_dir").o.attribute, integer_math_3)
            sample_index_7 = g.SampleIndex.point.integer(store_named_attribute_6, g.NamedAttribute.integer("sk_next").o.attribute, integer_math_3)
            sample_index_8 = g.SampleIndex.point.vector(store_named_attribute_6, g.Position(), integer_math_3)
            sample_index_9 = g.SampleIndex.point.vector(store_named_attribute_6, g.NamedAttribute.vector("sk_vel").o.attribute, integer_math_3)
            sample_index_10 = g.SampleIndex.point.vector(store_named_attribute_6, g.NamedAttribute.vector("sk_vel").o.attribute, sample_index_7)
            combine_xyz = g.CombineXYZ(x=sample_index_6.o.value.y * -1.0, y=sample_index_6.o.value.x)
            store_named_attribute_7 = g.StoreNamedAttribute.point.integer(store_named_attribute_6, name="sk_idx", value=g.Index())
            delete_geometry = g.DeleteGeometry.point(store_named_attribute_7, ~g.NamedAttribute.boolean("sk_reflex").o.attribute)
            domain_size_3 = g.DomainSize(geometry=delete_geometry, component="POINTCLOUD")
            points = g.Points(count=domain_size_3.o.point_count * domain_size.o.point_count)
            sample_index_11 = g.SampleIndex.point.vector(delete_geometry, g.Position(), integer_math_2)
            sample_index_12 = g.SampleIndex.point.vector(delete_geometry, g.NamedAttribute.vector("sk_vel").o.attribute, integer_math_2)
            sample_index_13 = g.SampleIndex.point.integer(delete_geometry, g.NamedAttribute.integer("sk_prev").o.attribute, integer_math_2)
            sample_index_14 = g.SampleIndex.point.integer(delete_geometry, g.NamedAttribute.integer("sk_next").o.attribute, integer_math_2)
            sample_index_15 = g.SampleIndex.point.integer(delete_geometry, g.NamedAttribute.integer("sk_idx").o.attribute, integer_math_2)
            boolean_math_2 = g.Compare.integer.not_equal(integer_math_3, sample_index_15).o.result & g.Compare.integer.not_equal(integer_math_3, sample_index_13)
            boolean_math_3 = boolean_math_2 & g.Compare.integer.not_equal(integer_math_3, sample_index_14) & g.Compare.integer.not_equal(sample_index_7, sample_index_13)
            switch_5 = (domain_size_1.o.point_count > 0).switch.float(1_000_000_000_000_000_000_000_000_000_000.0, attribute_statistic.o.min)
            switch_6 = (g.NamedAttribute.float("sk_tedge").o.attribute <= switch_5).switch.float(2_000_000_000.0, g.Index().o.index + 0.0)
            float_to_integer = g.FloatToInteger(float=g.AttributeStatistic.point.float(store_named_attribute_6, attribute=switch_6).o.min)
            compare_2 = g.Compare.integer.equal(g.Index(), float_to_integer)
            vector_math_4 = (sample_index_11.o.value - sample_index_8).dot(combine_xyz)
            math_5 = 1.0 - sample_index_12.o.value.dot(combine_xyz)
            math_6 = vector_math_4 / math_5.max(0.000000001)
            vector_math_5 = sample_index_11.o.value + sample_index_12.o.value * math_6
            vector_math_6 = (vector_math_5 - (sample_index_8.o.value + sample_index_9.o.value * math_6)).dot(sample_index_6)
            boolean_math_4 = boolean_math_3 & (math_5 > 0.000001) & (vector_math_4 > math_3) & (math_6 > math_3) & (vector_math_6 > math_3)
            vector_math_7 = g.SampleIndex.point.vector(store_named_attribute_6, g.Position(), sample_index_7).o.value + sample_index_10.o.value * math_6
            switch_7 = (boolean_math_4 & ((vector_math_7 - vector_math_5).dot(sample_index_6) > math_3)).switch.float(1_000_000_000_000_000_000_000_000_000_000.0, math_6.max(0.0))
            switch_8 = (domain_size_3.o.point_count * domain_size_1.o.point_count > 0).switch.float(1_000_000_000_000_000_000_000_000_000_000.0, g.AttributeStatistic.point.float(points, attribute=switch_7).o.min)
            compare_3 = switch_5 <= switch_8
            boolean_math_5 = (switch_5 < 100_000_000_000_000_000_000_000_000_000.0) | (switch_8 < 100_000_000_000_000_000_000_000_000_000.0)
            boolean_math_6 = boolean_math_5 & compare_3
            switch_9 = boolean_math_5.switch.float(true=compare_3.switch.float(switch_8, switch_5).max(0.0))
            math_7 = offset_1.current + switch_9
            attribute_statistic_1 = g.AttributeStatistic.point.float(points, attribute=(switch_7 <= switch_8).switch.float(2_000_000_000.0, g.Index().o.index + 0.0))
            float_to_integer_1 = g.FloatToInteger(float=attribute_statistic_1.o.min)
            integer_math_4 = float_to_integer_1.o.integer // domain_size_1.o.point_count
            integer_math_5 = float_to_integer_1.o.integer - integer_math_4 * domain_size_1.o.point_count
            sample_index_16 = g.SampleIndex.point.integer(delete_geometry, g.NamedAttribute.integer("sk_idx").o.attribute, integer_math_4)
            compare_4 = g.Compare.integer.equal(g.Index(), sample_index_16)
            switch_10 = boolean_math_6.switch.integer(sample_index_16, float_to_integer)
            with g.Frame("Shared edge-collapse or reflex-split updates"):
                store_named_attribute_8, switch_13 = apply_edge_event(store_named_attribute_6, float_to_integer, switch_9, math_7, math_2)
                set_position_1, store_named_attribute_9, store_named_attribute_10 = apply_split_event(store_named_attribute_6, sample_index_16, integer_math_5, switch_9, math_7)
            switch_14 = (boolean_math_5 & ~compare_3).switch.geometry(boolean_math_6.switch.geometry(set_position_1, store_named_attribute_8), g.JoinGeometry(geometry=(store_named_attribute_9, store_named_attribute_10)))
            sample_index_34 = g.SampleIndex.point.integer(switch_14, g.NamedAttribute.integer("sk_next").o.attribute, g.NamedAttribute.integer("sk_next").o.attribute)
            boolean_math_9 = g.Compare.integer.equal(sample_index_34, g.Index()).o.result & boolean_math & (g.Index() < g.NamedAttribute.integer("sk_next").o.attribute)
            sample_index_35 = g.SampleIndex.point.integer(switch_14, g.NamedAttribute.integer("sk_next").o.attribute, sample_index_34)
            sample_index_36 = g.SampleIndex.point.vector(switch_14, g.Position(), g.NamedAttribute.integer("sk_next").o.attribute)
            sample_index_37 = g.SampleIndex.point.vector(switch_14, g.Position(), sample_index_34)
            boolean_math_10 = g.Compare.integer.equal(sample_index_35, g.Index()).o.result & ((g.Position().o.position - sample_index_36).length() <= math_2)
            boolean_math_11 = boolean_math_10 & ((g.Position().o.position - sample_index_37).length() <= math_2) & ((sample_index_36.o.value - sample_index_37).length() <= math_2)
            store_named_attribute_11 = (
                g.StoreNamedAttribute.point.boolean(switch_14, name="sk_collapsed", value=g.Compare.integer.equal(sample_index_34, g.Index()).o.result | boolean_math_11)
                >> g.StoreNamedAttribute.point.boolean(name="sk_link_start", value=boolean_math_9)
                >> g.StoreNamedAttribute.point.vector(name="sk_link_end", value=sample_index_36)
                >> g.StoreNamedAttribute.point.boolean(name="sk_dead", value=boolean_math_1)
            )
            sample_index_38 = g.SampleIndex.point.integer(store_named_attribute_11, g.NamedAttribute.integer("sk_eid").o.attribute, g.NamedAttribute.integer("sk_prev").o.attribute)
            sample_index_39 = g.SampleIndex.point.integer(store_named_attribute_11, accumulate_field_2, g.NamedAttribute.integer("sk_next").o.attribute)
            sample_index_40 = g.SampleIndex.point.integer(store_named_attribute_11, accumulate_field_2, g.NamedAttribute.integer("sk_prev").o.attribute)
            store_named_attribute_12 = g.StoreNamedAttribute.point.integer(store_named_attribute_11, name="sk_fin", value=sample_index_38)
            store_named_attribute_13 = g.StoreNamedAttribute.point.integer(store_named_attribute_12, name="sk_fout", value=g.NamedAttribute.integer("sk_eid").o.attribute)
            delete_geometry_1 = (
                g.StoreNamedAttribute.point.integer(store_named_attribute_11, name="sk_next", value=sample_index_39)
                >> g.StoreNamedAttribute.point.integer(name="sk_prev", value=sample_index_40)
                >> g.DeleteGeometry.point(selection=g.NamedAttribute.boolean("sk_dead").o.attribute)
            )
            set_position_2 = g.SetPosition(geometry=store_named_attribute_6, offset=g.NamedAttribute.vector("sk_vel").o.attribute * switch_9)
            sample_index_41 = g.SampleIndex.point.integer(set_position_2, g.NamedAttribute.integer("sk_next").o.attribute, float_to_integer)
            sample_index_42 = g.SampleIndex.point.vector(set_position_2, g.Position(), sample_index_41)
            sample_index_43 = g.SampleIndex.point.vector(set_position_2, g.NamedAttribute.vector("sk_start").o.attribute, switch_10)
            sample_index_44 = g.SampleIndex.point.float(set_position_2, g.NamedAttribute.float("sk_start_t").o.attribute, switch_10)
            sample_index_45 = g.SampleIndex.point.integer(set_position_2, g.NamedAttribute.integer("sk_prev").o.attribute, switch_10)
            sample_index_46 = g.SampleIndex.point.integer(set_position_2, g.NamedAttribute.integer("sk_eid").o.attribute, sample_index_45)
            sample_index_47 = g.SampleIndex.point.integer(set_position_2, g.NamedAttribute.integer("sk_eid").o.attribute, switch_10)
            sample_index_48 = g.SampleIndex.point.vector(set_position_2, g.NamedAttribute.vector("sk_start").o.attribute, sample_index_41)
            sample_index_49 = g.SampleIndex.point.float(set_position_2, g.NamedAttribute.float("sk_start_t").o.attribute, sample_index_41)
            sample_index_50 = g.SampleIndex.point.integer(set_position_2, g.NamedAttribute.integer("sk_prev").o.attribute, sample_index_41)
            sample_index_51 = g.SampleIndex.point.integer(set_position_2, g.NamedAttribute.integer("sk_eid").o.attribute, sample_index_50)
            sample_index_52 = g.SampleIndex.point.integer(set_position_2, g.NamedAttribute.integer("sk_eid").o.attribute, sample_index_41)
            sample_index_53 = g.SampleIndex.point.integer(set_position_2, g.NamedAttribute.integer("sk_prev").o.attribute, float_to_integer)
            sample_index_54 = g.SampleIndex.point.integer(set_position_2, g.NamedAttribute.integer("sk_eid").o.attribute, sample_index_53)
            sample_index_55 = g.SampleIndex.point.integer(set_position_2, g.NamedAttribute.integer("sk_eid").o.attribute, float_to_integer)
            sample_index_56 = g.SampleIndex.point.integer(set_position_2, g.NamedAttribute.integer("sk_prev").o.attribute, sample_index_41)
            sample_index_57 = g.SampleIndex.point.integer(set_position_2, g.NamedAttribute.integer("sk_eid").o.attribute, sample_index_56)
            sample_index_58 = g.SampleIndex.point.integer(set_position_2, g.NamedAttribute.integer("sk_eid").o.attribute, sample_index_41)
            store_named_attribute_14 = (
                g.MeshLine.end_points(boolean_math_6.switch.integer(true=2), g.SampleIndex.point.vector(set_position_2, g.Position(), float_to_integer), switch_13)
                >> g.StoreNamedAttribute.point.float(name="offset", value=g.Compare.integer.equal(g.Index(), 0).o.result.switch.float(math_7, math_7))
                >> g.StoreNamedAttribute.edge.integer(name="facet_a", value=sample_index_54)
                >> g.StoreNamedAttribute.edge.integer(name="facet_b", value=sample_index_55)
            )
            store_named_attribute_15 = (
                g.MeshLine.end_points(boolean_math_6.switch.integer(true=2), sample_index_42, switch_13)
                >> g.StoreNamedAttribute.point.float(name="offset", value=g.Compare.integer.equal(g.Index(), 0).o.result.switch.float(math_7, math_7))
                >> g.StoreNamedAttribute.edge.integer(name="facet_a", value=sample_index_57)
                >> g.StoreNamedAttribute.edge.integer(name="facet_b", value=sample_index_58)
            )
            store_named_attribute_16 = (
                g.MeshLine.end_points(boolean_math_5.switch.integer(true=2), sample_index_43, g.SampleIndex.point.vector(set_position_2, g.Position(), switch_10))
                >> g.StoreNamedAttribute.point.float(name="offset", value=g.Compare.integer.equal(g.Index(), 0).o.result.switch.float(math_7, sample_index_44))
                >> g.StoreNamedAttribute.edge.integer(name="facet_a", value=sample_index_46)
                >> g.StoreNamedAttribute.edge.integer(name="facet_b", value=sample_index_47)
            )
            store_named_attribute_17 = (
                g.MeshLine.end_points(boolean_math_6.switch.integer(true=2), sample_index_48, sample_index_42)
                >> g.StoreNamedAttribute.point.float(name="offset", value=g.Compare.integer.equal(g.Index(), 0).o.result.switch.float(math_7, sample_index_49))
                >> g.StoreNamedAttribute.edge.integer(name="facet_a", value=sample_index_51)
                >> g.StoreNamedAttribute.edge.integer(name="facet_b", value=sample_index_52)
            )
            extrude_mesh = (
                g.DeleteGeometry.point(store_named_attribute_13, ~g.NamedAttribute.boolean("sk_collapsed").o.attribute)
                >> g.PointsToVertices()
                >> g.ExtrudeMesh.vertices(offset=g.NamedAttribute.vector("sk_start").o.attribute - g.Position())
            )
            switch_15 = extrude_mesh.o.top.switch.float(math_7, g.NamedAttribute.float("sk_start_t").o.attribute)
            store_named_attribute_18 = (
                extrude_mesh
                >> g.StoreNamedAttribute.point.float(name="offset", value=switch_15)
                >> g.StoreNamedAttribute.edge.integer(name="facet_a", value=g.NamedAttribute.integer("sk_fin").o.attribute)
                >> g.StoreNamedAttribute.edge.integer(name="facet_b", value=g.NamedAttribute.integer("sk_fout").o.attribute)
            )
            store_named_attribute_19 = (
                g.DeleteGeometry.point(store_named_attribute_13, ~g.NamedAttribute.boolean("sk_link_start").o.attribute)
                >> g.PointsToVertices()
                >> g.ExtrudeMesh.vertices(offset=g.NamedAttribute.vector("sk_link_end").o.attribute - g.Position())
                >> g.StoreNamedAttribute.point.float(name="offset", value=math_7)
                >> g.StoreNamedAttribute.edge.integer(name="facet_a", value=g.NamedAttribute.integer("sk_fin").o.attribute)
                >> g.StoreNamedAttribute.edge.integer(name="facet_b", value=g.NamedAttribute.integer("sk_fout").o.attribute)
            )
            join_geometry = g.JoinGeometry(geometry=(skeleton_1.current, store_named_attribute_16, store_named_attribute_17, store_named_attribute_14, store_named_attribute_15, store_named_attribute_18, store_named_attribute_19))
            delete_geometry_1 >> wavefront.next
            join_geometry >> skeleton_1.next
            math_7 >> offset_1.next
        with g.Frame("3. Reconstruct results and restore polygon elevations"):
            sample_index_59 = g.SampleIndex.point.integer(wavefront.result, g.NamedAttribute.integer("sk_eid").o.attribute, g.NamedAttribute.integer("sk_prev").o.attribute)
            extrude_mesh_1 = (
                g.StoreNamedAttribute.point.integer(wavefront.result, name="sk_fin", value=sample_index_59)
                >> g.StoreNamedAttribute.point.integer(name="sk_fout", value=g.NamedAttribute.integer("sk_eid").o.attribute)
                >> g.PointsToVertices()
                >> g.ExtrudeMesh.vertices(offset=g.NamedAttribute.vector("sk_start").o.attribute - g.Position())
            )
            switch_16 = extrude_mesh_1.o.top.switch.float(offset_1.result, g.NamedAttribute.float("sk_start_t").o.attribute)
            store_named_attribute_20 = (
                extrude_mesh_1
                >> g.StoreNamedAttribute.point.float(name="offset", value=switch_16)
                >> g.StoreNamedAttribute.edge.integer(name="facet_a", value=g.NamedAttribute.integer("sk_fin").o.attribute)
                >> g.StoreNamedAttribute.edge.integer(name="facet_b", value=g.NamedAttribute.integer("sk_fout").o.attribute)
            )
            with g.Frame("Facets to input point indices"):
                named_attribute_4 = g.NamedAttribute.integer("facet_a")
                named_attribute_5 = g.NamedAttribute.integer("facet_b")
                switch_17 = (named_attribute_4.o.attribute >= 0).switch.integer(named_attribute_4.o.attribute, named_attribute_4.o.attribute + sample_index)
                switch_18 = (named_attribute_5.o.attribute >= 0).switch.integer(named_attribute_5.o.attribute, named_attribute_5.o.attribute + sample_index)
                store_named_attribute_21 = (
                    g.JoinGeometry(geometry=(skeleton_1.result, store_named_attribute_20, store_named_attribute_1))
                    >> g.MergeByDistance(distance=math_2)
                    >> g.StoreNamedAttribute.edge.integer(name="facet_a", value=switch_17)
                    >> g.StoreNamedAttribute.edge.integer(name="facet_b", value=switch_18)
                )
            with g.Frame("Restore source elevation; keep offset relative"):
                elevation = g.SampleIndex.point.vector(prepared.o.height_reference, g.Position(), for_each.index).o.value.z
                elevated = for_each.generated_items.geometry(g.SetPosition(geometry=store_named_attribute_21, offset=g.CombineXYZ(z=elevation)), "Skeleton")
            remove_named_attribute = g.RemoveNamedAttribute(geometry=elevated.output, name="sk_first_point")

            remove_named_attribute >> skeleton
            named_attribute >> offset
            named_attribute_2 >> facet_a
            named_attribute_3 >> facet_b
            named_attribute_1 >> is_boundary
