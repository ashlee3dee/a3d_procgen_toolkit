from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DPolygonMetrics2D(CustomGeometryGroup):
    _name = "A3D_Polygon Metrics 2D"
    _color_tag = "INPUT"
    _tree_properties = {"description": "Measures signed area, centroid and winding independently on each cyclic polygon curve in XY.", "default_group_node_width": 240}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        position = tree.inputs.vector("Position", description="Point-domain polygon coordinates. Z is ignored; smooth curves must be evaluated to poly splines first", default_input="POSITION", hide_value=True)
        epsilon = tree.inputs.float("Area Epsilon", 0.0, description="Polygons with absolute area at or below this threshold are invalid", min_value=0.0, structure_type="SINGLE", force_non_field=True)
        signed_area = tree.outputs.float("Signed Area", description="Curve-domain signed XY area: positive counter-clockwise, negative clockwise. Zero for open curves", attribute_domain="CURVE")
        area = tree.outputs.float("Area", description="Absolute Signed Area, per curve. Nested loops are measured independently rather than subtracting holes", attribute_domain="CURVE")
        centroid = tree.outputs.vector("Centroid", description="Area centroid at Z = 0; mean point position in XY for invalid polygons", attribute_domain="CURVE")
        winding = tree.outputs.float("Winding", description="Curve-domain orientation: +1 counter-clockwise, -1 clockwise, zero when invalid", attribute_domain="CURVE")
        valid = tree.outputs.boolean("Valid", description="Cyclic spline with at least three points and area greater than Area Epsilon; does not certify simplicity or absence of self-intersections", attribute_domain="CURVE")

        with g.Frame("1. Each polygon edge contributes a shoelace term"):
            following = position.point.at(g.OffsetPointInCurve(offset=1).o.point_index)
            cross = position.x * following.y - following.x * position.y
            double_area = cross.point.total(g.CurveOfPoint().o.curve_index).spline.evaluate()
        with g.Frame("2. Reduce centroid moments independently per spline"):
            moment_x = ((position.x + following.x) * cross).point.total(g.CurveOfPoint().o.curve_index).spline.evaluate()
            moment_y = ((position.y + following.y) * cross).point.total(g.CurveOfPoint().o.curve_index).spline.evaluate()
            closed = g.IsSplineCyclic().o.cyclic & (g.SplineLength().o.point_count >= 3)
            signed = closed.switch.float(0.0, double_area * 0.5)
            is_valid = closed & (abs(signed) > epsilon.max(0.0))
            divisor = is_valid.switch.float(1.0, double_area * 3.0)
            candidate = g.CombineXYZ(x=moment_x / divisor, y=moment_y / divisor).o.vector
        with g.Frame("3. Guard zero-area polygons and publish curve fields"):
            count = g.IntegerMath.maximum(g.SplineLength().o.point_count, 1).o.value
            mean = position.point.total(g.CurveOfPoint().o.curve_index).spline.evaluate() / count
            fallback = g.CombineXYZ(x=mean.x, y=mean.y).o.vector
            signed >> signed_area
            abs(signed) >> area
            is_valid.switch.vector(fallback, candidate) >> centroid
            is_valid.switch.float(0.0, signed.sign()) >> winding
            is_valid >> valid
