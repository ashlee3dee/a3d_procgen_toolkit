from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from ._graph_builders import angular_rays
from .a3d_linked_cycle_info import A3DLinkedCycleInfo


class A3DExtractGraphLots(CustomGeometryGroup):
    _name = "A3D_Extract Graph Lots"
    _color_tag = "GEOMETRY"
    _tree_properties = {"description": "Extracts closed lot outlines from an XY road graph while preserving source vertex heights. Crossings must be joined at shared vertices; disconnected stacked networks remain independent.", "default_group_node_width": 220}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        network = tree.inputs.geometry("Network", description="Road network as mesh vertices and edges, embedded without crossings in XY within each connected network. Source vertex Z is retained; disconnected networks may overlap in XY at different elevations")
        minimum_area = tree.inputs.float("Minimum Area", 0.0001, description="Discard zero-area and very small bounded faces", min_value=0.0)
        lot_boundaries = tree.outputs.geometry("Lot Boundaries", description="One cyclic poly spline per bounded XY lot, with each point at its original graph vertex height")

        with g.Frame("1. Half-edges and angular successors"):
            domain_size = g.DomainSize(geometry=network)
            index_1 = g.Index()
            accumulate_field = g.AccumulateField.point.integer(group_index=g.NamedAttribute.integer("lot_origin").o.attribute)
            named_attribute = g.NamedAttribute.integer("lot_dart")
            switch_2 = (accumulate_field.o.trailing > 0).switch.integer(index_1.o.index + accumulate_field.o.total - 1, index_1.o.index - 1)
            switch_3 = (named_attribute.o.attribute >= domain_size.o.edge_count).switch.integer(named_attribute.o.attribute + domain_size.o.edge_count, named_attribute.o.attribute - domain_size.o.edge_count)
            rays = angular_rays(network, {"id": "lot_dart", "origin": "lot_origin", "target": "lot_target", "angle": "lot_angle"}, split_halves=True)
            store_named_attribute = rays >> g.StoreNamedAttribute.point.integer(name="lot_previous", value=switch_2) >> g.StoreNamedAttribute.point.integer(name="lot_sorted_index", value=g.Index())
            sort_elements = g.SortElements.point(store_named_attribute, sort_weight=g.NamedAttribute.integer("lot_dart").o.attribute + 0.0)
            sample_index_3 = g.SampleIndex.point.integer(sort_elements, g.NamedAttribute.integer("lot_sorted_index").o.attribute, switch_3)
            sample_index_4 = g.SampleIndex.point.integer(store_named_attribute, g.NamedAttribute.integer("lot_previous").o.attribute, sample_index_3)
            store_named_attribute_1 = g.StoreNamedAttribute.point.integer(store_named_attribute, name="lot_next", value=sample_index_4)
        with g.Frame("2. Label and rank half-edge cycles"):
            cycle = A3DLinkedCycleInfo(Points=store_named_attribute_1, **{"Next Index": g.NamedAttribute.integer("lot_next").o.attribute, "Seed ID": g.NamedAttribute.integer("lot_dart").o.attribute})
            ordered_darts = cycle.o.points >> g.StoreNamedAttribute.point.integer(name="lot_face", value=cycle.o.cycle_id) >> g.StoreNamedAttribute.point.integer(name="lot_steps", value=cycle.o.rank)
        with g.Frame("3. Bounded faces -> lot curves -> N-gons"):
            accumulate_field_1 = g.AccumulateField.point.integer(group_index=g.NamedAttribute.integer("lot_face").o.attribute)
            sample_index_9 = g.SampleIndex.point.vector(network, g.Position(), g.NamedAttribute.integer("lot_target").o.attribute)
            position = g.Position().o.position
            accumulate_field_2 = ((position.x * sample_index_9.o.value.y - position.y * sample_index_9.o.value.x) * 0.5).point.total(g.NamedAttribute.integer("lot_face").o.attribute)
            (
                ordered_darts
                >> g.DeleteGeometry.point(selection=~((accumulate_field_2 > minimum_area) & (accumulate_field_1.o.total >= 3)))
                >> g.PointsToCurves(curve_group_id=g.NamedAttribute.integer("lot_face").o.attribute, weight=0.0 - (g.NamedAttribute.integer("lot_steps").o.attribute + 0.0))
                >> g.SetSplineCyclic(cyclic=True)
                >> lot_boundaries
            )
