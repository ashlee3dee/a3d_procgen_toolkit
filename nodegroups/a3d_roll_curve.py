from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DRollCurve(CustomGeometryGroup):
    _name = "A3D_Roll Curve"
    _color_tag = "GEOMETRY"
    _tree_properties = {"description": "Curls a curve into a rolled shape.", "default_group_node_width": 180}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        curve = tree.inputs.geometry("Curve", description="Curve to roll")
        factor = tree.inputs.float("Factor", 0.5, description="Amount of roll applied", min_value=0.0, max_value=1.0, subtype="FACTOR")
        tightness = tree.inputs.float("Tightness", 1.0, description="How tightly the roll follows the curve", min_value=-10_000.0, max_value=10_000.0, structure_type="SINGLE", force_non_field=True)
        roll_vector = tree.inputs.menu("Roll Vector", description="How the vector to roll about is chosen", optional_label=True, structure_type="FIELD")
        free = tree.inputs.vector("Free", (0.0, 0.0, 1.0), description="Roll direction used when the roll vector is free", min_value=-1.0, max_value=1.0, structure_type="FIELD", subtype="XYZ")
        flip = tree.inputs.boolean("Flip", False, description="Flip the roll direction", structure_type="FIELD")
        curve_1 = tree.outputs.geometry("Curve", description="Rolled curve")

        with g.Frame("edge vectors"):
            offset_point_in_curve = g.OffsetPointInCurve(offset=-1)
            switch = offset_point_in_curve.o.is_valid_offset.switch.integer(g.Index(), offset_point_in_curve.o.point_index)
            evaluate_at_index = g.Position().o.position.point.at(switch)
            with g.Frame():
                vector_math = g.Position().o.position - evaluate_at_index
        math_1 = tightness / g.DomainSize(geometry=curve, component="CURVE").o.point_count
        menu_switch = g.MenuSwitch.vector(roll_vector, {"Normal": g.Normal().o.normal, "Tangent": g.CurveTangent(), "Free": free})
        with g.Frame():
            evaluate_on_domain = g.Position().o.position.point.at(g.PointsOfCurve().o.point_index.spline.evaluate()).spline.evaluate()
        math_2 = (1.0 - factor) * (g.SplineLength().o.length * -1.0)
        spline_parameter = g.SplineParameter()
        with g.Frame("loop radius"):
            math_3 = g.Math.add(spline_parameter.o.length, math_2, use_clamp=True).o.value * math_1
        with g.Frame("accumulate angles"):
            accumulate_field = math_3.point.leading(g.Index().o.index.spline.evaluate())
        switch_1 = flip.switch.vector(vector_math.cross(menu_switch.o.output), menu_switch.o.output.cross(vector_math))
        vector_rotate = g.VectorRotate(vector=vector_math, axis=switch_1, angle=accumulate_field)
        with g.Frame("accumulate rotations"):
            accumulate_field_1 = vector_rotate.o.vector.point.leading(g.Index().o.index.spline.evaluate())
        curve >> g.SetPosition(position=accumulate_field_1 + evaluate_on_domain) >> curve_1

        roll_vector.default_value = "Normal"