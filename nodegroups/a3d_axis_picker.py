from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DAxisPicker(CustomGeometryGroup):
    _name = "A3D_Axis Picker"
    _color_tag = "INPUT"
    _tree_properties = {"description": "Returns a unit vector along a coordinate axis.", "default_group_node_width": 180}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        axis = tree.inputs.menu("Axis", description="Direction to Return")
        invert = tree.inputs.boolean("Invert", False, description="Flip the direction of the returned axis")
        vector = tree.outputs.vector("Vector", description="Direction unit vector")

        menu_switch = g.MenuSwitch.vector(axis, {"X": (1.0, 0.0, 0.0), "Y": (0.0, 1.0, 0.0), "Z": (0.0, 0.0, 1.0)})
        invert.switch.vector(menu_switch.o.output, menu_switch.o.output * -1.0) >> vector

        axis.default_value = "X"