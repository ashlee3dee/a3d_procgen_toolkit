from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DCurveFrontage(CustomGeometryGroup):
    _name = "A3D_Curve Frontage"
    _color_tag = "GEOMETRY"
    _tree_properties = {"description": "Measures the length of polygon edges shared with a road boundary in the XY plane.", "default_group_node_width": 220}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        curves = tree.inputs.geometry("Curves", description="Polygon lot outlines to measure; Z is ignored for the measurement")
        boundary = tree.inputs.geometry("Boundary", description="Polygon curves whose edges count as roads. Avoid overlapping duplicate edges")
        min_frontage = tree.inputs.float("Min Frontage", 3.0, description="Required total shared boundary length. A corner-only contact never qualifies", min_value=0.0)
        tolerance = tree.inputs.float("Tolerance", 0.0001, description="XY distance tolerance for collinear edges", min_value=0.0, subtype="DISTANCE")
        curves_1 = tree.outputs.geometry("Curves", description="Input lot curves with frontage measurement fields")
        frontage_length = tree.outputs.float("Frontage Length", description="Total shared road-boundary length per lot, on the curve domain")
        has_frontage = tree.outputs.boolean("Has Frontage", description="True when the lot has positive road contact of at least Min Frontage")

        with g.Frame("1. Road boundary edges (flattened to XY)"):
            position = g.Position().o.position
            set_position = (
                boundary
                >> g.CurveToMesh()
                >> g.SetPosition(position=g.CombineXYZ(x=position.x, y=position.y))
            )
            domain_size = g.DomainSize(geometry=set_position)
        with g.Frame("2. Measure each lot independently"):
            for_each = g.ForEachGeometryElementZone(geometry=curves, domain="CURVE")
            curve_out = for_each.generated_items.geometry(for_each.input.o.element, "Curve")
            shared_length = for_each.generated_items.float(name="Shared Length", domain="CURVE")
            position_1 = g.Position().o.position
            repeat_zone = g.RepeatZone(domain_size.o.edge_count)
            shared_length_1 = repeat_zone.items.float(name="Shared Length")
            set_position_1 = (
                g.CurveToMesh(curve=for_each.input.o.element)
                >> g.SetPosition(position=g.CombineXYZ(x=position_1.x, y=position_1.y))
            )
            with g.Frame("Collinear segment overlap, clamped to the road edge"):
                edge_vertices = g.EdgeVertices()
                edge_vertices_1 = g.EdgeVertices()
                sample_index = g.SampleIndex.edge.vector(set_position, edge_vertices.o.position_1, repeat_zone.iteration)
                sample_index_1 = g.SampleIndex.edge.vector(set_position, edge_vertices.o.position_2, repeat_zone.iteration)
                vector_math = (sample_index_1.o.value - sample_index).normalize()
                vector_math_1 = edge_vertices_1.o.position_1 - sample_index
                vector_math_2 = edge_vertices_1.o.position_2 - sample_index
                vector_math_3 = vector_math_1.dot(vector_math)
                vector_math_4 = vector_math_2.dot(vector_math)
                math_1 = vector_math_3.max(vector_math_4).min((sample_index_1.o.value - sample_index).length()) - vector_math_3.min(vector_math_4).max(0.0)
                boolean_math = (vector_math_1.cross(vector_math).length() <= tolerance) & (vector_math_2.cross(vector_math).length() <= tolerance)
                attribute_statistic = (
                    set_position_1
                    >> g.AttributeStatistic.edge.float(attribute=boolean_math.switch.float(true=math_1.max(0.0)))
                )
                math_2 = shared_length_1.current + attribute_statistic.o.sum
            math_2 >> shared_length_1.next
            shared_length_1.result >> shared_length.input
        with g.Frame("3. Publish lot-domain measurements"):
            named_attribute = g.NamedAttribute.float("a3d_frontage_length")
            named_attribute_1 = g.NamedAttribute.boolean("a3d_has_frontage")
            (
                g.StoreNamedAttribute.spline.float(curve_out.output, name="a3d_frontage_length", value=shared_length.output)
                >> g.StoreNamedAttribute.spline.boolean(name="a3d_has_frontage", value=(shared_length.output > tolerance) & (shared_length.output >= min_frontage - tolerance))
                >> curves_1
            )

        named_attribute >> frontage_length
        named_attribute_1 >> has_frontage