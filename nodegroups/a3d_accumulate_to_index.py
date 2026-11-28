from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DAccumulateToIndex(CustomGeometryGroup):
    _name = "A3D_Accumulate to Index"
    _color_tag = "GEOMETRY"
    _tree_properties = {"description": "Sums point contributions by destination index, retaining a zero-valued result for every destination.", "default_group_node_width": 240}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        points = tree.inputs.geometry("Contributions", description="Point cloud of contribution records; each point may add to one destination")
        target = tree.inputs.integer("Target Index", description="Destination point index; out-of-range records are ignored", hide_value=True)
        value = tree.inputs.vector("Vector", description="Vector contribution per record", hide_value=True)
        weight = tree.inputs.float("Value", description="Scalar contribution per record", hide_value=True)
        count = tree.inputs.integer("Count", 0, min_value=0, description="Number of destinations, including destinations receiving no contributions", structure_type="SINGLE", force_non_field=True)
        output = tree.outputs.geometry("Points", description="Count points at the origin, sorted by destination index, carrying anonymous sum fields")
        sum_vector = tree.outputs.vector("Vector", description="Sum of vector contributions at this destination")
        sum_value = tree.outputs.float("Value", description="Sum of scalar contributions at this destination")
        records = tree.outputs.integer("Contributors", description="Number of accepted contribution records at this destination")
        with g.Frame("1. Freeze fields and reject invalid destination indices"):
            contributions = points >> g.StoreNamedAttribute.point.integer(name="_a3d_accumulate_target", value=target) >> g.StoreNamedAttribute.point.vector(name="_a3d_accumulate_vector", value=value) >> g.StoreNamedAttribute.point.float(name="_a3d_accumulate_value", value=weight) >> g.StoreNamedAttribute.point.integer(name="_a3d_accumulate_count", value=1) >> g.StoreNamedAttribute.point.boolean(name="_a3d_accumulate_seed", value=False)
            destination = g.NamedAttribute.integer("_a3d_accumulate_target").o.attribute
            contributions = g.DeleteGeometry.point(contributions, (destination < 0) | (destination >= count))
        with g.Frame("2. Seed every destination with one zero-valued record"):
            seeds = g.Points(count=count) >> g.StoreNamedAttribute.point.integer(name="_a3d_accumulate_target", value=g.Index()) >> g.StoreNamedAttribute.point.vector(name="_a3d_accumulate_vector") >> g.StoreNamedAttribute.point.float(name="_a3d_accumulate_value") >> g.StoreNamedAttribute.point.integer(name="_a3d_accumulate_count") >> g.StoreNamedAttribute.point.boolean(name="_a3d_accumulate_seed", value=True)
            joined = g.JoinGeometry(geometry=(seeds, contributions))
            joined = g.SortElements.point(joined, sort_weight=g.NamedAttribute.integer("_a3d_accumulate_target").o.attribute)
        with g.Frame("3. Accumulate by destination and retain only seed records"):
            capture = g.CaptureAttribute.point(geometry=joined)
            vector_total = capture.items.vector("Vector", g.NamedAttribute.vector("_a3d_accumulate_vector").o.attribute.point.total(g.NamedAttribute.integer("_a3d_accumulate_target").o.attribute))
            scalar_total = capture.items.float("Value", g.NamedAttribute.float("_a3d_accumulate_value").o.attribute.point.total(g.NamedAttribute.integer("_a3d_accumulate_target").o.attribute))
            record_total = capture.items.integer("Contributors", g.NamedAttribute.integer("_a3d_accumulate_count").o.attribute.point.total(g.NamedAttribute.integer("_a3d_accumulate_target").o.attribute))
            clean = g.DeleteGeometry.point(capture.o.geometry, ~g.NamedAttribute.boolean("_a3d_accumulate_seed").o.attribute)
            for name in ("target", "vector", "value", "count", "seed"):
                clean = g.RemoveNamedAttribute(geometry=clean, name="_a3d_accumulate_" + name)
            clean >> output
            vector_total.output >> sum_vector
            scalar_total.output >> sum_value
            record_total.output >> records
