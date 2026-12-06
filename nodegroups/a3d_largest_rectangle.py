import math
from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from .a3d_field_argmin_argmax import A3DFieldArgminArgmax


class A3DLargestRectangle(CustomGeometryGroup):
    _name = "A3D_Largest Rectangle"
    _color_tag = "GEOMETRY"
    _tree_properties = {"description": "Approximates the largest rotated rectangle that fits inside a closed XY outline, including holes.", "default_group_node_width": 220}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        curve = tree.inputs.geometry("Curve", description="Closed curve(s), planar in the XY plane. Smooth curves are evaluated first, so a low resolution keeps this fast")
        position_samples = tree.inputs.integer("Position Samples", 12, description="Candidate centres per axis in the first pass, laid out over the curve's bounding box", min_value=2)
        angle_samples = tree.inputs.integer("Angle Samples", 8, description="Candidate rotations in the first pass, spread over 90 degrees", min_value=1)
        aspect_samples = tree.inputs.integer("Aspect Samples", 7, description="Candidate width/height ratios in the first pass", min_value=1)
        max_aspect_ratio = tree.inputs.float("Max Aspect Ratio", 8.0, description="Most elongated rectangle considered, as long side / short side. 1 only searches squares", min_value=1.0)
        refine_steps = tree.inputs.integer("Refine Steps", 10, description="Extra passes that shrink the search window around the best candidate so far. Each pass tightens the result", min_value=0)
        rectangle = tree.outputs.geometry("Rectangle", description="The rectangle as a cyclic 4-point curve. Zero sized when no rectangle fits")
        area = tree.outputs.float("Area", description="Area of the rectangle")
        width = tree.outputs.float("Width", description="Length of the rectangle along its local X axis")
        height = tree.outputs.float("Height", description="Length of the rectangle along its local Y axis")
        center = tree.outputs.vector("Center", description="Centre of the rectangle. Z is the middle of the curve's bounding box", subtype="TRANSLATION")
        angle = tree.outputs.float("Angle", description="Rotation of the rectangle around Z", subtype="ANGLE")

        with g.Frame("Boundary segments"):
            accumulate_field = g.AccumulateField.point.integer(group_id=g.NamedAttribute.integer("rect_spline").o.attribute)
            switch = (accumulate_field.o.trailing + 1 >= accumulate_field.o.total).switch.integer(g.Index().o.index + 1, g.Index().o.index - accumulate_field.o.trailing)
            store_named_attribute = (
                curve
                >> g.StoreNamedAttribute.point.integer(name="rect_spline", value=g.CurveOfPoint().o.curve_index)
                >> g.CurveToPoints.evaluated()
                >> g.StoreNamedAttribute.point.integer(name="rect_next", value=switch)
            )
            domain_size = g.DomainSize(geometry=store_named_attribute, component="POINTCLOUD")
        with g.Frame("Initial search window"):
            math_1 = max_aspect_ratio.atan() - math.pi / 4
            bounding_box = g.BoundingBox(geometry=store_named_attribute)
            combine_xyz = g.CombineXYZ(x=(bounding_box.o.min.x + bounding_box.o.max.x) * 0.5, y=(bounding_box.o.min.y + bounding_box.o.max.y) * 0.5)
            combine_xyz_1 = g.CombineXYZ(x=(bounding_box.o.max.x - bounding_box.o.min.x) * 0.5, y=(bounding_box.o.max.y - bounding_box.o.min.y) * 0.5)
            math_2 = (bounding_box.o.min.z + bounding_box.o.max.z) * 0.5
        repeat_zone = g.RepeatZone(refine_steps + 1)
        center_1 = repeat_zone.items.vector(combine_xyz, "Center")
        angle_1 = repeat_zone.items.float(math.pi / 4, "Angle")
        aspect_angle = repeat_zone.items.float(math.pi / 4, "Aspect Angle")
        position_range = repeat_zone.items.vector(combine_xyz_1, "Position Range")
        angle_range = repeat_zone.items.float(math.pi / 4, "Angle Range")
        aspect_range = repeat_zone.items.float(math_1, "Aspect Range")
        half_height = repeat_zone.items.float(name="Half Height")
        score = repeat_zone.items.float(-1.0, "Score")
        compare = repeat_zone.iteration < 1
        switch_1 = compare.switch.integer(5, position_samples)
        math_3 = switch_1 + 0.0
        switch_2 = compare.switch.integer(5, angle_samples)
        math_4 = switch_2 + 0.0
        switch_3 = compare.switch.integer(5, aspect_samples)
        math_5 = switch_3 + 0.0
        with g.Frame("Candidate lattice"):
            index = g.Index()
            math_6 = ((index.o.index // switch_1).modulo(switch_1) + 0.0 - (math_3 - 1.0) * 0.5) / (math_3 * 0.5)
            math_7 = (index.o.index.modulo(switch_1) + 0.0 - (math_3 - 1.0) * 0.5) / (math_3 * 0.5) * position_range.current.x
            combine_xyz_2 = g.CombineXYZ(x=center_1.current.x + math_7, y=center_1.current.y + math_6 * position_range.current.y)
            math_8 = ((index.o.index // (switch_1 * switch_1)).modulo(switch_2) + 0.0 - (math_4 - 1.0) * 0.5) / (math_4 * 0.5)
            math_9 = angle_1.current + math_8 * angle_range.current
            math_10 = (index.o.index // (switch_1 * switch_1 * switch_2) + 0.0 - (math_5 - 1.0) * 0.5) / (math_5 * 0.5)
            math_11 = aspect_angle.current + math_10 * aspect_range.current
            store_named_attribute_1 = (
                g.Points(count=switch_1 * switch_1 * switch_2 * switch_3, position=combine_xyz_2)
                >> g.StoreNamedAttribute.point.float(name="rect_cos", value=math_9.cos())
                >> g.StoreNamedAttribute.point.float(name="rect_sin", value=math_9.sin())
                >> g.StoreNamedAttribute.point.float(name="rect_theta", value=math_9)
                >> g.StoreNamedAttribute.point.float(name="rect_phi", value=math_11)
                >> g.StoreNamedAttribute.point.float(name="rect_k", value=math_11.sin() / math_11.cos())
                >> g.StoreNamedAttribute.point.float(name="rect_h", value=1_000_000_000_000_000_000.0)
                >> g.StoreNamedAttribute.point.integer(name="rect_cross")
            )
        with g.Frame("Shrink the search window"):
            math_12 = (3.0 / math_3).min(1.0)
            math_13 = (3.0 / math_4).min(1.0)
            math_14 = (3.0 / math_5).min(1.0)
        repeat_zone_1 = g.RepeatZone(domain_size.o.point_count)
        candidates = repeat_zone_1.items.geometry(store_named_attribute_1, "Candidates")
        with g.Frame("Segment in each candidate's frame"):
            named_attribute = g.NamedAttribute.float("rect_cos")
            named_attribute_1 = g.NamedAttribute.float("rect_sin")
            named_attribute_2 = g.NamedAttribute.float("rect_k")
            position = g.Position().o.position
            sample_index = g.SampleIndex.point.integer(store_named_attribute, g.NamedAttribute.integer("rect_next").o.attribute, repeat_zone_1.iteration)
            value = g.SampleIndex.point.vector(store_named_attribute, g.Position(), sample_index).o.value
            value_1 = g.SampleIndex.point.vector(store_named_attribute, g.Position(), repeat_zone_1.iteration).o.value
            math_15 = value.x - value_1.x
            math_16 = value.y - value_1.y
            math_17 = value_1.x - position.x
            math_18 = value_1.y - position.y
            math_19 = math_17 * named_attribute.o.attribute + math_18 * named_attribute_1.o.attribute
            math_20 = math_18 * named_attribute.o.attribute - math_17 * named_attribute_1.o.attribute
            math_21 = math_15 * named_attribute.o.attribute + math_16 * named_attribute_1.o.attribute
            math_22 = math_16 * named_attribute.o.attribute - math_15 * named_attribute_1.o.attribute
        with g.Frame("Largest half-height clear of this segment"):
            math_23 = (abs(math_19) / named_attribute_2.o.attribute).max(abs(math_20)).min((abs(math_19 + math_21) / named_attribute_2.o.attribute).max(abs(math_20 + math_22)))
            math_24 = (math_19 * -1.0 / math_21).max(0.0).min(1.0)
            math_25 = (abs(math_19 + math_24 * math_21) / named_attribute_2.o.attribute).max(abs(math_20 + math_24 * math_22))
            math_26 = (math_20 * -1.0 / math_22).max(0.0).min(1.0)
            math_27 = (abs(math_19 + math_26 * math_21) / named_attribute_2.o.attribute).max(abs(math_20 + math_26 * math_22))
            math_28 = (named_attribute_2.o.attribute * math_20 - math_19) / (math_21 - named_attribute_2.o.attribute * math_22)
            math_29 = math_28.max(0.0).min(1.0)
            math_30 = (abs(math_19 + math_29 * math_21) / named_attribute_2.o.attribute).max(abs(math_20 + math_29 * math_22))
            math_31 = (named_attribute_2.o.attribute * -1.0 * math_20 - math_19) / (math_21 + named_attribute_2.o.attribute * math_22)
            math_32 = math_31.max(0.0).min(1.0)
            math_33 = (abs(math_19 + math_32 * math_21) / named_attribute_2.o.attribute).max(abs(math_20 + math_32 * math_22))
            math_34 = g.NamedAttribute.float("rect_h").o.attribute.min(math_23.min(math_25).min(math_27).min(math_30).min(math_33))
        with g.Frame("Inside test (ray towards +X)"):
            compare_1 = value.y > position.y
            compare_2 = value_1.y > position.y
            boolean_math = (compare_2 | compare_1) & ~(compare_2 & compare_1) & (position.x < value_1.x + (position.y - value_1.y) * (math_15 / math_16))
            integer_math = g.NamedAttribute.integer("rect_cross").o.attribute + boolean_math.switch.integer(true=1)
        store_named_attribute_2 = g.StoreNamedAttribute.point.integer(g.StoreNamedAttribute.point.float(candidates.current, name="rect_h", value=math_34), name="rect_cross", value=integer_math)
        store_named_attribute_2 >> candidates.next
        with g.Frame("Pick the best candidate"):
            named_attribute_3 = g.NamedAttribute.float("rect_h")
            math_35 = g.NamedAttribute.float("rect_k").o.attribute.max(0.0) * named_attribute_3.o.attribute * named_attribute_3.o.attribute
            switch_4 = (g.NamedAttribute.integer("rect_cross").o.attribute.modulo(2) > 0).switch.float(-1.0, math_35 * 4.0)
            extrema = A3DFieldArgminArgmax(Geometry=candidates.result, Value=switch_4, Domain="Point", Mode="Maximum")
            float_to_integer = extrema.o.index
            sample_index_1 = g.SampleIndex.point.vector(candidates.result, g.Position(), float_to_integer)
            sample_index_2 = g.SampleIndex.point.float(candidates.result, g.NamedAttribute.float("rect_theta").o.attribute, float_to_integer)
            sample_index_3 = g.SampleIndex.point.float(candidates.result, g.NamedAttribute.float("rect_phi").o.attribute, float_to_integer)
            sample_index_4 = g.SampleIndex.point.float(candidates.result, g.NamedAttribute.float("rect_h").o.attribute, float_to_integer)
        sample_index_1 >> center_1.next
        sample_index_2 >> angle_1.next
        sample_index_3 >> aspect_angle.next
        position_range.current * math_12 >> position_range.next
        angle_range.current * math_13 >> angle_range.next
        aspect_range.current * math_14 >> aspect_range.next
        sample_index_4 >> half_height.next
        extrema.o.value >> score.next
        with g.Frame("Build the rectangle"):
            combine_xyz_3 = g.CombineXYZ(x=center_1.result.x, y=center_1.result.y, z=math_2)
            switch_6 = (score.result > 0.0).switch.float(true=half_height.result)
            math_36 = aspect_angle.result.sin() / aspect_angle.result.cos() * switch_6 * 2.0
            math_37 = switch_6 * 2.0
            (
                g.Quadrilateral(width=math_36, height=math_37)
                >> g.TransformGeometry(translation=combine_xyz_3, rotation=g.EulerToRotation(euler=g.CombineXYZ(z=angle_1.result)))
                >> rectangle
            )
        math_36 * math_37 >> area

        math_36 >> width
        math_37 >> height
        combine_xyz_3 >> center
        angle_1.result >> angle
