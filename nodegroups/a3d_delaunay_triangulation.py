from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DDelaunayTriangulation(CustomGeometryGroup):
    _name = "A3D_Delaunay Triangulation"
    _color_tag = "GEOMETRY"
    _tree_properties = {"description": "Creates a Delaunay triangulation of points in the XY plane.", "default_group_node_width": 240}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        points = tree.inputs.geometry("Points", description="Input point positions (XY triangulation)")
        geometry = tree.outputs.geometry("Geometry", description="Delaunay triangle mesh")

        integer_math = g.Index().o.index // 3
        integer_math_1 = g.Index().o.index.modulo(3)
        named_attribute = g.NamedAttribute.integer("_dt_a")
        named_attribute_1 = g.NamedAttribute.integer("_dt_b")
        named_attribute_2 = g.NamedAttribute.integer("_dt_c")
        named_attribute_3 = g.NamedAttribute.integer("_dt_ea")
        named_attribute_4 = g.NamedAttribute.integer("_dt_eb")
        named_attribute_5 = g.NamedAttribute.integer("_dt_ea")
        named_attribute_6 = g.NamedAttribute.integer("_dt_eb")
        separate_components = g.SeparateComponents(geometry=points)
        merge_by_distance = (
            g.JoinGeometry(geometry=(separate_components >> g.MeshToPoints(), separate_components.o.point_cloud))
            >> g.PointsToVertices()
            >> g.MergeByDistance(distance=0.000001)
        )
        bounding_box = g.BoundingBox(geometry=merge_by_distance)
        domain_size = g.DomainSize(geometry=merge_by_distance)
        boolean_math = (g.NamedAttribute.integer("_dt_a").o.attribute >= domain_size.o.point_count) | (g.NamedAttribute.integer("_dt_b").o.attribute >= domain_size.o.point_count)
        boolean_math_1 = boolean_math | (g.NamedAttribute.integer("_dt_c").o.attribute >= domain_size.o.point_count)
        math_1 = g.Math.minimum(named_attribute_3.o.attribute, named_attribute_4.o.attribute).o.value * (domain_size.o.point_count + 3)
        accumulate_field = g.AccumulateField.point.integer(group_index=math_1 + g.Math.maximum(named_attribute_3.o.attribute, named_attribute_4.o.attribute))
        store_named_attribute = (
            g.Points()
            >> g.StoreNamedAttribute.point.integer(name="_dt_a", value=domain_size.o.point_count)
            >> g.StoreNamedAttribute.point.integer(name="_dt_b", value=domain_size.o.point_count + 1)
            >> g.StoreNamedAttribute.point.integer(name="_dt_c", value=domain_size.o.point_count + 2)
        )
        repeat_zone = g.RepeatZone(domain_size.o.point_count)
        triangles = repeat_zone.items.geometry("Triangles", store_named_attribute)
        vector = (bounding_box.o.min + bounding_box.o.max) * 0.5
        vector_1 = bounding_box.o.max - bounding_box.o.min
        math_2 = vector_1.x.max(vector_1.y).max(0.00001)
        points_1 = g.Points(position=g.CombineXYZ(x=vector.x - 32.0 * math_2, y=vector.y - 16.0 * math_2, z=vector.z))
        points_2 = g.Points(position=g.CombineXYZ(x=vector.x + 32.0 * math_2, y=vector.y - 16.0 * math_2, z=vector.z))
        join_geometry = g.JoinGeometry(geometry=(points_1, points_2, g.Points(position=g.CombineXYZ(x=vector.x, y=vector.y + 32.0 * math_2, z=vector.z))))
        join_geometry_1 = g.JoinGeometry(geometry=(merge_by_distance, g.PointsToVertices(points=join_geometry)))
        sample_index = g.SampleIndex.point.vector(join_geometry_1, g.Position(), repeat_zone.iteration)
        sample_index_1 = g.SampleIndex.point.vector(join_geometry_1, g.Position(), named_attribute.o.attribute)
        sample_index_2 = g.SampleIndex.point.vector(join_geometry_1, g.Position(), named_attribute_1.o.attribute)
        sample_index_3 = g.SampleIndex.point.vector(join_geometry_1, g.Position(), named_attribute_2.o.attribute)
        sample_index_4 = g.SampleIndex.point.vector(join_geometry_1, g.Position(), named_attribute_5.o.attribute)
        vector_2 = sample_index_1.o.value - sample_index
        vector_3 = sample_index_2.o.value - sample_index
        vector_4 = sample_index_3.o.value - sample_index
        math_3 = (vector_2.x * vector_2.x + vector_2.y * vector_2.y) * (vector_3.x * vector_4.y - vector_3.y * vector_4.x)
        math_4 = (vector_3.x * vector_3.x + vector_3.y * vector_3.y) * (vector_2.x * vector_4.y - vector_2.y * vector_4.x)
        math_5 = (vector_4.x * vector_4.x + vector_4.y * vector_4.y) * (vector_2.x * vector_3.y - vector_2.y * vector_3.x)
        math_6 = math_3 - math_4 + math_5
        vector_5 = sample_index_2.o.value - sample_index_1
        vector_6 = sample_index_3.o.value - sample_index_1
        switch = (vector_5.x * vector_6.y - vector_5.y * vector_6.x > 0.0).switch.float(math_6 * -1.0, math_6)
        vector_7 = sample_index_2.o.value - sample_index_1
        vector_8 = sample_index_3.o.value - sample_index_1
        boolean_math_2 = (switch > 0.0) & (vector_7.x * vector_8.y - vector_7.y * vector_8.x != 0.0)
        separate_geometry = g.SeparateGeometry.point(triangles.current, boolean_math_2)
        store_named_attribute_1 = g.StoreNamedAttribute.point.integer(separate_geometry.o.selection, name="_dt_ea", value=named_attribute.o.attribute)
        store_named_attribute_2 = g.StoreNamedAttribute.point.integer(store_named_attribute_1, name="_dt_eb", value=named_attribute_1.o.attribute)
        store_named_attribute_3 = g.StoreNamedAttribute.point.integer(separate_geometry.o.selection, name="_dt_ea", value=named_attribute_1.o.attribute)
        store_named_attribute_4 = g.StoreNamedAttribute.point.integer(store_named_attribute_3, name="_dt_eb", value=named_attribute_2.o.attribute)
        store_named_attribute_5 = g.StoreNamedAttribute.point.integer(separate_geometry.o.selection, name="_dt_ea", value=named_attribute_2.o.attribute)
        store_named_attribute_6 = g.StoreNamedAttribute.point.integer(store_named_attribute_5, name="_dt_eb", value=named_attribute.o.attribute)
        vector_math = g.SampleIndex.point.vector(join_geometry_1, g.Position(), named_attribute_6.o.attribute).o.value - sample_index_4
        vector_9 = sample_index.o.value - sample_index_4
        math_7 = vector_math.x * vector_9.y - vector_math.y * vector_9.x
        switch_1 = (math_7 > 0.0).switch.integer(named_attribute_6.o.attribute, named_attribute_5.o.attribute)
        switch_2 = (math_7 > 0.0).switch.integer(named_attribute_5.o.attribute, named_attribute_6.o.attribute)
        delete_geometry = (
            g.JoinGeometry(geometry=(store_named_attribute_2, store_named_attribute_4, store_named_attribute_6))
            >> g.SeparateGeometry.point(selection=g.Compare.integer.equal(accumulate_field.o.total, 1))
            >> g.StoreNamedAttribute.point.integer(name="_dt_a", value=switch_1)
            >> g.StoreNamedAttribute.point.integer(name="_dt_b", value=switch_2)
            >> g.StoreNamedAttribute.point.integer(name="_dt_c", value=repeat_zone.iteration)
            >> g.DeleteGeometry.point(selection=math_7 == 0.0)
        )
        join_geometry_2 = g.JoinGeometry(geometry=(g.SeparateGeometry.point(triangles.current, boolean_math_2).o.inverted, delete_geometry))
        join_geometry_2 >> triangles.next
        delete_geometry_1 = (
            triangles.result
            >> g.DeleteGeometry.point(selection=boolean_math_1)
        )
        sample_index_5 = g.SampleIndex.point.integer(delete_geometry_1, g.NamedAttribute.integer("_dt_a").o.attribute, integer_math)
        sample_index_6 = g.SampleIndex.point.integer(delete_geometry_1, g.NamedAttribute.integer("_dt_b").o.attribute, integer_math)
        sample_index_7 = g.SampleIndex.point.integer(delete_geometry_1, g.NamedAttribute.integer("_dt_c").o.attribute, integer_math)
        switch_3 = g.Compare.integer.equal(integer_math_1, 1).o.result.switch.integer(sample_index_7, sample_index_6)
        switch_4 = g.Compare.integer.equal(integer_math_1, 0).o.result.switch.integer(switch_3, sample_index_5)
        (
            g.InstanceOnPoints(points=delete_geometry_1, instance=g.MeshCircle.n_gon(3))
            >> g.RealizeInstances()
            >> g.SetPosition(position=g.SampleIndex.point.vector(join_geometry_1, g.Position(), switch_4))
            >> g.StoreNamedAttribute.point.integer(name="_dt_source_index", value=switch_4)
            >> g.MergePoints(merge_id=g.NamedAttribute.integer("_dt_source_index").o.attribute)
            >> geometry
        )