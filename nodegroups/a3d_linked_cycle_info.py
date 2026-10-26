from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


def _integer(name):
    return g.NamedAttribute.integer("_a3d_cycle_" + name).o.attribute


class A3DLinkedCycleInfo(CustomGeometryGroup):
    _name = "A3D_Linked Cycle Info"
    _color_tag = "GEOMETRY"
    _tree_properties = {"description": "Labels and ranks disjoint successor-index cycles by pointer doubling, without welding their points.", "default_group_node_width": 240}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        points = tree.inputs.geometry("Points", description="One mesh or point-cloud component; point order and topology are retained")
        successor = tree.inputs.integer("Next Index", description="Point-domain successor indices defining a permutation: disjoint directed cycles", hide_value=True)
        seed = tree.inputs.integer("Seed ID", description="Unique nonnegative point labels; the minimum label chooses each cycle's root", default_input="INDEX", hide_value=True)
        output = tree.outputs.geometry("Points", description="Input geometry carrying anonymous Cycle ID, Rank and Size fields; internal attributes are removed")
        cycle_id = tree.outputs.integer("Cycle ID", description="Smallest Seed ID on the cycle; -1 for invalid input")
        rank = tree.outputs.integer("Rank", description="Number of successor steps to the root, with root rank zero; -1 for invalid input")
        size = tree.outputs.integer("Size", description="Number of points in this cycle; zero for invalid input")
        valid_output = tree.outputs.boolean("Valid", description="Nonempty input, in-range successor permutation, and unique nonnegative Seed IDs", structure_type="SINGLE")
        with g.Frame("1. Freeze successor indices and unique point labels"):
            count = g.DomainSize(points).o.point_count + g.DomainSize(points, component="POINTCLOUD").o.point_count
            initial = points >> g.StoreNamedAttribute.point.integer(name="_a3d_cycle_next", value=successor) >> g.StoreNamedAttribute.point.integer(name="_a3d_cycle_seed", value=seed)
            unique_next = g.AccumulateField.point.integer(group_index=_integer("next")).o.total == 1
            unique_seed = g.AccumulateField.point.integer(group_index=_integer("seed")).o.total == 1
            bounded = (_integer("next") >= 0) & (_integer("next") < count) & (_integer("seed") >= 0)
            valid = (count > 0) & (g.AttributeStatistic.point.float(initial, attribute=(bounded & unique_next & unique_seed).switch.float(0.0, 1.0)).o.min > 0.5)
            rounds = valid.switch.integer(0, g.FloatToInteger(float=(g.IntegerMath.maximum(count, 2).o.value + 0.0).log(2.0).ceil()).o.integer + 1)
            initial = initial >> g.StoreNamedAttribute.point.integer(name="_a3d_cycle_label", value=_integer("seed")) >> g.StoreNamedAttribute.point.integer(name="_a3d_cycle_jump", value=_integer("next"))
        with g.Frame("2. Pointer doubling finds the minimum cycle label"):
            repeat = g.RepeatZone(rounds)
            state = repeat.items.geometry("Points", initial)
            other_label = g.SampleIndex.point.integer(state.current, _integer("label"), _integer("jump")).o.value
            jump = g.SampleIndex.point.integer(state.current, _integer("jump"), _integer("jump")).o.value
            (state.current >> g.StoreNamedAttribute.point.integer(name="_a3d_cycle_label", value=g.IntegerMath.minimum(_integer("label"), other_label)) >> g.StoreNamedAttribute.point.integer(name="_a3d_cycle_jump", value=jump)) >> state.next
        with g.Frame("3. Cut at each root, then double distances to the root"):
            root = _integer("seed") == _integer("label")
            cut = state.result >> g.StoreNamedAttribute.point.integer(name="_a3d_cycle_jump", value=root.switch.integer(_integer("next"), g.Index())) >> g.StoreNamedAttribute.point.integer(name="_a3d_cycle_rank", value=root.switch.integer(1, 0))
            order_repeat = g.RepeatZone(rounds)
            ordered = order_repeat.items.geometry("Points", cut)
            distance = g.SampleIndex.point.integer(ordered.current, _integer("rank"), _integer("jump")).o.value
            next_jump = g.SampleIndex.point.integer(ordered.current, _integer("jump"), _integer("jump")).o.value
            (ordered.current >> g.StoreNamedAttribute.point.integer(name="_a3d_cycle_rank", value=_integer("rank") + distance) >> g.StoreNamedAttribute.point.integer(name="_a3d_cycle_jump", value=next_jump)) >> ordered.next
        with g.Frame("4. Capture cycle fields and remove temporary attributes"):
            capture = g.CaptureAttribute.point(geometry=ordered.result)
            labels = capture.items.integer("Cycle ID", valid.switch.integer(-1, _integer("label")))
            ranks = capture.items.integer("Rank", valid.switch.integer(-1, _integer("rank")))
            sizes = capture.items.integer("Size", valid.switch.integer(0, g.AccumulateField.point.integer(group_index=_integer("label")).o.total))
            clean = capture.o.geometry
            for name in ("next", "seed", "label", "jump", "rank"):
                clean = g.RemoveNamedAttribute(geometry=clean, name="_a3d_cycle_" + name)
            clean >> output
            labels.output >> cycle_id
            ranks.output >> rank
            sizes.output >> size
            valid >> valid_output
