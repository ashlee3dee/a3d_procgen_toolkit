from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DPackCurves(CustomGeometryGroup):
    _name = "A3D_Pack Curves"
    _color_tag = "GEOMETRY"
    _tree_properties = {"description": "Packs curves across a target surface through cost-driven path growth.", "default_group_node_width": 200, "node_tool_idname": "geometry.a3d_pack_curves", "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        geometry = tree.inputs.geometry("Geometry", description="Geometry to pack curves onto")
        selection = tree.inputs.boolean("Selection", True, description="Parts of the geometry to pack curves onto", hide_value=True)
        base_path_cost = tree.inputs.float("Base Path Cost", 1.0, description="Starting cost of each path")
        path_cost_increment = tree.inputs.float("Path Cost Increment", 1.0, description="Cost added per step along a path", min_value=-10_000.0, max_value=10_000.0)
        _vertex_group = tree.inputs.string("Vertex Group", "", description="Name of the vertex group that limits the packing")
        max_curves = tree.inputs.integer("Max Curves", 32, description="Maximum number of curves to generate")
        seed = tree.inputs.integer("Seed", 0, description="Random seed", min_value=-10000, max_value=10000)
        with tree.inputs.panel("Panel"):
            panel = tree.inputs.boolean("Panel", False, description="Restrict packing to the target panel", is_panel_toggle=True)
            target_position = tree.inputs.vector("Target Position", (0.0, 0.0, 0.0), description="Position the curves are packed toward", hide_value=True, default_input="POSITION")
        curve = tree.outputs.geometry("Curve", description="Packed curves")

        with g.Frame():
            separate_geometry = (
                geometry
                >> g.StoreNamedAttribute.edge.float(name="edge_cost", value=base_path_cost)
                >> g.SeparateGeometry.point(selection=selection)
            )
        sort_elements = (
            separate_geometry
            >> g.SortElements.point(group_id=g.MeshIsland().o.island_index, sort_weight=g.RandomValue.float())
        )
        with g.Frame("Store Global Index"):
            store_named_attribute = (
                sort_elements
                >> g.StoreNamedAttribute.point.integer(name="global_index", value=g.Index())
            )
        repeat_zone = g.RepeatZone(max_curves)
        repeat_zone.output.node.inspection_index = 1
        geometry_1 = repeat_zone.items.geometry(store_named_attribute, "Geometry")
        curves = repeat_zone.items.geometry(name="Curves")
        with g.Frame("Select Random Island"):
            mesh_island = g.MeshIsland()
            random_value = g.RandomValue.integer(max=mesh_island.o.island_count - 1, id=repeat_zone.iteration, seed=seed)
            compare = g.Compare.integer.equal(mesh_island.o.island_index, random_value)
        with g.Frame("Mesh Island Index Offset"):
            separate_geometry_1 = g.SeparateGeometry.point(geometry_1.current, compare)
            sample_index = g.SampleIndex.point.integer(separate_geometry_1.o.selection, g.NamedAttribute.integer("global_index").o.attribute)
            integer_math = sample_index.o.value + (g.DomainSize(geometry=separate_geometry_1.o.selection).o.point_count - 1)
        with g.Frame("Select Start Vertex"):
            compare_1 = g.Compare.integer.equal(g.Index(), g.RandomValue.integer(sample_index, integer_math, repeat_zone.iteration, seed))
        with g.Frame("Select End Vertex"):
            random_value_1 = g.RandomValue.integer(sample_index, integer_math, repeat_zone.iteration, g.Math.multiply_add(seed, 2.0, 1.0))
            sample_index_1 = g.SampleIndex.point.integer(separate_geometry_1.o.selection, g.NamedAttribute.integer("global_index").o.attribute, g.SampleNearest.point(separate_geometry_1.o.selection, target_position))
            compare_2 = g.Compare.integer.equal(g.Index(), panel.switch.integer(random_value_1, sample_index_1))
        with g.Frame("Generate Edge Paths"):
            shortest_edge_paths = g.ShortestEdgePaths(end_vertex=compare_2, edge_cost=g.NamedAttribute.float("edge_cost").o.attribute)
        with g.Frame("Increment Path Cost"):
            edge_paths_to_selection = g.EdgePathsToSelection(start_vertices=compare_1, next_vertex_index=shortest_edge_paths.o.next_vertex_index)
            store_named_attribute_1 = g.StoreNamedAttribute.edge.float(geometry_1.current, edge_paths_to_selection, "edge_cost", path_cost_increment + g.NamedAttribute.float("edge_cost").o.attribute)
        edge_paths_to_curves = g.EdgePathsToCurves(mesh=geometry_1.current, start_vertices=compare_1, next_vertex_index=shortest_edge_paths.o.next_vertex_index)
        with g.Frame("FIFO: NEW ➡ OLD"):
            join_geometry = g.JoinGeometry(geometry=(curves.current, edge_paths_to_curves))
        store_named_attribute_1 >> geometry_1.next
        join_geometry >> curves.next

        curves.result >> curve