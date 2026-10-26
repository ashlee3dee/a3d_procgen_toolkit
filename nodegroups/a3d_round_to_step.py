from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DRoundToStep(CustomGeometryGroup):
    _name = "A3D_Round to Step"
    _color_tag = "CONVERTER"
    _tree_properties = {"description": "Rounds a value to a multiple of a step size.", "default_group_node_width": 200}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        mode = tree.inputs.menu("Mode", description="Round: nearest, with halfway ties upward; Ceil: toward positive infinity; Floor: toward negative infinity")
        value = tree.inputs.float("Value", 0.0, description="Value or field to round")
        step_size = tree.inputs.float("Step Size", 1.0, description="Spacing between multiples; negative steps use their absolute value, and zero leaves Value unchanged")
        value_1 = tree.outputs.float("Value", description="Value rounded to a step multiple, or the original value when Step Size is zero")

        with g.Frame("1. Convert value to steps"):
            math_1 = abs(step_size)
            math_2 = value / math_1
        with g.Frame("2. Round, ceil, or floor"):
            menu_switch = g.MenuSwitch.float(mode, {"Round": math_2.round(), "Ceil": math_2.ceil(), "Floor": math_2.floor()})
        with g.Frame("3. Restore units; zero step leaves value unchanged"):
            (math_1 == 0.0).switch.float(menu_switch.o.output * math_1, value) >> value_1

        mode.default_value = "Round"