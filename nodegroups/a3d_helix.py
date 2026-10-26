import math
from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DHelix(CustomGeometryGroup):
    _name = "A3D_Helix"
    _color_tag = "GEOMETRY"
    _tree_properties = {"description": "Deforms a curve into a helical pattern around its path.", "default_group_node_width": 160}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        curves = tree.inputs.geometry("Curves", description="Curves to displace")
        source = tree.inputs.menu("Source", description="Source used to orient the helix", optional_label=True)
        frequency = tree.inputs.float("Frequency", 2.0, description="Tightness of the spiral", min_value=0.0, max_value=10_000.0, structure_type="FIELD")
        amplitude = tree.inputs.float("Amplitude", 1.0, description="Radius of the spiral", min_value=-10_000.0, max_value=10_000.0, structure_type="FIELD")
        phase = tree.inputs.float("Phase", 0.0, description="Offset of the spiral", min_value=-10_000.0, max_value=10_000.0)
        curves_1 = tree.outputs.geometry("Curves", description="Curves displaced into a helix")

        normal = g.Normal()
        spline_parameter = g.SplineParameter()
        menu_switch = g.MenuSwitch.float(source, {"Factor": spline_parameter.o.factor, "Length": spline_parameter.o.length})
        math_1 = menu_switch.o.output * (frequency * math.tau) + phase
        vector_math = g.VectorMath.cosine(math_1).o.vector * normal.o.normal * amplitude + g.VectorMath.sine(math_1).o.vector * normal.o.normal.cross(g.CurveTangent()) * amplitude
        curves >> g.SetPosition(position=vector_math + g.Position()) >> curves_1

        source.default_value = "Factor"