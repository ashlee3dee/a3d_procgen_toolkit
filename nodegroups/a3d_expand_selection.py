from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DExpandSelection(CustomGeometryGroup):
    _name = "A3D_Expand Selection"
    _color_tag = "CONVERTER"
    _tree_properties = {"description": "Grows or shrinks a selection across neighboring geometry elements.", "default_group_node_width": 220}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        selection = tree.inputs.boolean("Selection", False, description="Selection to expand", hide_value=True)
        steps = tree.inputs.integer("Steps", 1, description="Number of steps to grow the selection", min_value=0)
        domain = tree.inputs.menu("Domain", description="Domain to expand across", expanded=True)
        mode = tree.inputs.menu("Mode", description="Whether the selection grows or shrinks", expanded=True)
        probability = tree.inputs.float("Probability", 1.0, description="Chance that each neighbor is included per step", min_value=0.0, max_value=1.0, subtype="FACTOR")
        seed = tree.inputs.integer("Seed", 0, description="Random seed", min_value=-10000, max_value=10000)
        result = tree.outputs.boolean("Result", description="Expanded selection")

        _index_switch = g.IndexSwitch.geometry(items=(None, None))
        with g.Frame():
            menu_switch = g.MenuSwitch.integer(domain, {"Point": 0, "Edge": 1, "Face": 2})
        with g.Frame():
            index_switch_1 = g.IndexSwitch.float(menu_switch.o.output, (g.EvaluateOnDomain.point.float(selection), g.EvaluateOnDomain.edge.float(selection), g.EvaluateOnDomain.face.float(selection)))
        repeat_zone = g.RepeatZone(steps)
        selection_1 = repeat_zone.items.float(index_switch_1, "Selection")
        with g.Frame():
            math_1 = selection_1.current * g.RandomValue.boolean(probability, g.Index(), seed + repeat_zone.iteration)
        with g.Frame():
            menu_switch_1 = g.MenuSwitch.float(mode, {"Vertex": math_1.point.evaluate(), "Edge": math_1.edge.evaluate()})
            evaluate_on_domain = menu_switch_1.o.output.face.evaluate()
        with g.Frame():
            evaluate_on_domain_1 = math_1.edge.evaluate().point.evaluate()
        with g.Frame():
            evaluate_on_domain_2 = math_1.face.evaluate().edge.evaluate()
        index_switch_2 = g.IndexSwitch.float(menu_switch.o.output, (evaluate_on_domain_1, evaluate_on_domain_2, evaluate_on_domain))
        index_switch_2 >> selection_1.next
        with g.Frame():
            (steps > 0).switch.boolean(index_switch_1, selection_1.result) >> result

        domain.default_value = "Face"
        mode.default_value = "Edge"