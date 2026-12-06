from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DMinimumSpanningTree(CustomGeometryGroup):
    _name = "A3D_Minimum Spanning Tree"
    _color_tag = "GEOMETRY"
    _tree_properties = {"description": "Finds a minimum-weight tree connecting all vertices of a connected mesh.", "default_group_node_width": 220}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        mesh = tree.inputs.geometry("Mesh", description="Mesh whose edges form a connected graph, such as a triangulated mesh")
        weight = tree.inputs.float("Weight", 1.0, description="Per-edge weight to minimize. Ignored when Use Edge Length is enabled", hide_value=True)
        use_edge_length = tree.inputs.boolean("Use Edge Length", True, description="Weight each edge by its length", structure_type="SINGLE", force_non_field=True)
        start_vertex = tree.inputs.integer("Start Vertex", 0, description="Vertex the tree grows from. Only the component containing it is spanned", min_value=0)
        mesh_1 = tree.outputs.geometry("Mesh", description="Edges of the minimum spanning tree")
        total_weight = tree.outputs.float("Total Weight", description="Sum of the weights of the tree edges")

        edge_vertices = g.EdgeVertices()
        edge_vertices_1 = g.EdgeVertices()
        edge_vertices_2 = g.EdgeVertices()
        edge_vertices_3 = g.EdgeVertices()
        named_attribute = g.NamedAttribute.boolean("mst_in_tree")
        boolean_math = named_attribute.o.attribute.point.at(edge_vertices.o.vertex_index_1) ^ named_attribute.o.attribute.point.at(edge_vertices.o.vertex_index_2)
        named_attribute_1 = g.NamedAttribute.boolean("mst_edge")
        store_named_attribute = (
            mesh
            >> g.StoreNamedAttribute.point.boolean(name="mst_in_tree", value=g.Compare.integer.equal(g.Index(), start_vertex))
            >> g.StoreNamedAttribute.edge.boolean(name="mst_edge")
        )
        repeat_zone = g.RepeatZone(g.DomainSize(geometry=mesh).o.point_count - 1)
        geometry = repeat_zone.items.geometry(store_named_attribute, "Geometry")
        switch = use_edge_length.switch.float(weight, edge_vertices_2.o.position_1.distance(edge_vertices_2.o.position_2))
        switch_1 = boolean_math.switch.float(10_000_000_000.0, switch)
        switch_2 = (boolean_math & (switch_1 <= switch_1.edge.min())).switch.float(20_000_000_000.0, g.Index().o.index + 0.0)
        attribute_statistic = g.AttributeStatistic.edge.float(geometry.current, attribute=switch_2)
        compare = attribute_statistic.o.min < 10_000_000_000.0
        float_to_integer = g.FloatToInteger(float=attribute_statistic.o.min)
        boolean_math_1 = g.NamedAttribute.boolean("mst_edge").o.attribute | g.Compare.integer.equal(g.Index(), float_to_integer).o.result & compare
        compare_1 = g.Compare.integer.equal(g.Index(), edge_vertices_1.o.vertex_index_1.edge.at(float_to_integer))
        compare_2 = g.Compare.integer.equal(g.Index(), edge_vertices_1.o.vertex_index_2.edge.at(float_to_integer))
        boolean_math_2 = g.NamedAttribute.boolean("mst_in_tree").o.attribute | compare & (compare_1.o.result | compare_2)
        store_named_attribute_1 = g.StoreNamedAttribute.edge.boolean(geometry.current, name="mst_edge", value=boolean_math_1)
        store_named_attribute_2 = g.StoreNamedAttribute.point.boolean(store_named_attribute_1, name="mst_in_tree", value=boolean_math_2)
        store_named_attribute_2 >> geometry.next
        delete_geometry = g.DeleteGeometry.edge(geometry.result, ~named_attribute_1.o.attribute)
        with g.Frame():
            (
                delete_geometry
                >> g.RemoveNamedAttribute(name="mst_edge")
                >> g.RemoveNamedAttribute(name="mst_in_tree")
                >> mesh_1
            )
        switch_3 = use_edge_length.switch.float(weight, edge_vertices_3.o.position_1.distance(edge_vertices_3.o.position_2))
        attribute_statistic_1 = g.AttributeStatistic.edge.float(geometry.result, named_attribute_1.o.attribute, switch_3)

        attribute_statistic_1.o.sum >> total_weight