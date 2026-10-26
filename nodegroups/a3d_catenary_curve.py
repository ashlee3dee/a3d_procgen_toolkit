from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DCatenaryCurve(CustomGeometryGroup):
    _name = "A3D_Catenary Curve"
    _color_tag = "GEOMETRY"
    _tree_properties = {"description": "Shapes a curve into a hanging-chain profile.", "default_group_node_width": 200}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        curve = tree.inputs.geometry("Curve", description="Curve to relax into a catenary shape")
        selection = tree.inputs.boolean("Selection", True, description="Control points to affect", hide_value=True)
        stiffness = tree.inputs.float("Stiffness", 1.0, description="How rigid the hanging shape is", min_value=0.0)
        curve_1 = tree.outputs.geometry("Curve", description="Curve with a catenary shape")

        math_1 = g.SplineLength().o.length / (stiffness * g.SplineLength().o.length * 2.0)
        math_2 = g.SplineParameter().o.factor * g.SplineLength().o.length / (stiffness * g.SplineLength().o.length)
        math_3 = (g.Math.hyperbolic_cosine(math_2 - math_1).o.value - g.Math.hyperbolic_cosine(math_1)) * (stiffness * g.SplineLength().o.length)
        (
            curve
            >> g.SetPosition(selection=selection, offset=g.CombineXYZ(z=math_3))
            >> curve_1
        )