import math
from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DResampleCurveSharp(CustomGeometryGroup):
    _name = "A3D_Resample Curve Sharp"
    _color_tag = "GEOMETRY"
    _tree_properties = {"description": "Resamples curves to approximately even spacing while preserving sharp corners and endpoints.", "default_group_node_width": 220}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        curve = tree.inputs.geometry("Curve", description="Curves to resample")
        length = tree.inputs.float("Length", 0.1, description="Target distance between resampled points", min_value=0.0001, subtype="DISTANCE")
        sharp_angle = tree.inputs.float("Sharp Angle", math.pi / 6, description="Points where the curve turns by more than this angle are kept as corners", min_value=0.0, max_value=math.pi, subtype="ANGLE")
        tolerance = tree.inputs.float("Tolerance", 0.0, description="How much shorter than Length a segment may be. 0 never goes below Length, positive values allow denser sampling, negative values force sparser sampling", min_value=-0.9, max_value=0.9, subtype="FACTOR")
        curve_1 = tree.outputs.geometry("Curve", description="Resampled poly curves")

        boolean_math = g.OffsetPointInCurve(offset=-1).o.is_valid_offset & g.OffsetPointInCurve(offset=1).o.is_valid_offset
        position = g.Position()
        float_to_integer = g.FloatToInteger(float=(g.SplineLength().o.length / (length * (1.0 - tolerance)) + 0.0001).floor().max(1.0), rounding_mode="FLOOR")
        spline_parameter = g.SplineParameter()
        switch = (~g.IsSplineCyclic().o.cyclic & g.EndpointSelection(start_size=0)).switch.float(true=1.0)
        vector_math = position.o.position - position.o.position.point.at(g.OffsetPointInCurve(offset=-1).o.point_index)
        vector_math_1 = position.o.position.point.at(g.OffsetPointInCurve(offset=1).o.point_index) - position
        boolean_math_1 = boolean_math & ((vector_math.length() > 0.000001) & (vector_math_1.length() > 0.000001)) & (vector_math.normalize().dot(vector_math_1.normalize()) < sharp_angle.cos())
        switch_1 = boolean_math_1.switch.integer(true=1)
        accumulate_field = switch_1.point.leading(g.CurveOfPoint().o.curve_index)
        accumulate_field_1 = switch_1.point.total(g.CurveOfPoint().o.curve_index)
        compare = accumulate_field_1 > 0
        boolean_math_2 = boolean_math_1 & g.Compare.integer.equal(accumulate_field, 1) | ~compare & g.Compare.integer.equal(g.CurveOfPoint().o.index_in_curve, 0)
        boolean_math_3 = g.IsSplineCyclic().o.cyclic & boolean_math_2
        integer_math = switch_1.point.leading() - accumulate_field
        switch_2 = boolean_math_1.switch.float(1_000_000_000_000_000_000_000_000_000_000.0, g.SplineParameter().o.length)
        switch_3 = (g.IsSplineCyclic().o.cyclic & compare).switch.float(true=switch_2.point.min(g.CurveOfPoint().o.curve_index))
        switch_4 = g.IsSplineCyclic().o.cyclic.switch.float(spline_parameter.o.length, (spline_parameter.o.length - switch_3).wrap(0.0, g.SplineLength().o.length))
        switch_5 = (g.IsSplineCyclic().o.cyclic & g.Compare.integer.equal(accumulate_field, 0)).switch.integer(accumulate_field, accumulate_field_1)
        integer_math_1 = integer_math + g.CurveOfPoint().o.curve_index + boolean_math_3.switch.integer(accumulate_field - 1, accumulate_field_1)
        capture = g.CaptureAttribute.point(geometry=g.ResampleCurve(curve=curve, mode="Evaluated"))
        run_id = capture.items.integer("Run ID", integer_math + g.CurveOfPoint().o.curve_index + switch_5)
        copy_id = capture.items.integer("Copy ID", integer_math_1)
        rel = capture.items.float("Rel", switch_4)
        copy_rel = capture.items.float("Copy Rel", boolean_math_3.switch.float(switch_4, g.SplineLength().o.length))
        spline = capture.items.integer("Spline", g.CurveOfPoint().o.curve_index)
        cyclic = capture.items.float("Cyclic", g.IsSplineCyclic().o.cyclic.switch.float(true=1.0))
        open_end = capture.items.float("Open End", switch)
        copies = capture.items.integer("Copies", (boolean_math_1 | boolean_math_3).switch.integer(1, 2))
        tilt = capture.items.float("Tilt", g.CurveTilt())
        duplicate_elements = (
            capture.o.geometry
            >> g.CurveToPoints.evaluated()
            >> g.DuplicateElements.point(amount=copies.output)
        )
        compare_1 = g.Compare.integer.equal(duplicate_elements.o.duplicate_index, 1)
        switch_6 = compare_1.o.result.switch.float(rel.output, copy_rel.output)
        capture_1 = g.CaptureAttribute.point(geometry=duplicate_elements)
        rel_1 = capture_1.items.float("Rel", switch_6)
        (
            capture_1.o.geometry
            >> g.PointsToCurves(curve_group_id=compare_1.o.result.switch.integer(run_id.output, copy_id.output), weight=switch_6)
            >> g.ResampleCurve(count=float_to_integer.o.integer + 1)
            >> g.DeleteGeometry.point(selection=g.EndpointSelection(start_size=0).o.selection & (open_end.output < 0.5))
            >> g.CurveToPoints.evaluated()
            >> g.PointsToCurves(curve_group_id=spline.output, weight=rel_1.output)
            >> g.SetSplineCyclic(cyclic=cyclic.output > 0.5)
            >> g.SetCurveTilt(tilt=tilt.output)
            >> curve_1
        )