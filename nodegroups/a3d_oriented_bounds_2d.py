from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DOrientedBounds2D(CustomGeometryGroup):
    _name = "A3D_Oriented Bounds 2D"
    _color_tag = "GEOMETRY"
    _tree_properties = {"description": "Finds the minimum-area rotated bounding rectangle of curves or meshes in the XY plane.", "default_group_node_width": 210}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        geometry = tree.inputs.geometry("Geometry", description="Planar polygon curves or mesh outlines. Z is ignored")
        axis_u = tree.outputs.vector("Axis U", description="Unit direction of the rectangle's first side")
        axis_v = tree.outputs.vector("Axis V", description="Perpendicular unit direction, forming a right-handed XY basis")
        size_u = tree.outputs.float("Size U", description="Rectangle length along Axis U")
        size_v = tree.outputs.float("Size V", description="Rectangle length along Axis V")

        with g.Frame("1. Flatten outlines and find their convex hull"):
            separate_components = g.SeparateComponents(geometry=geometry)
            position = g.Position().o.position
            convex_hull = (
                g.JoinGeometry(geometry=(separate_components.o.mesh, g.CurveToMesh(curve=separate_components.o.curve)))
                >> g.SetPosition(position=g.CombineXYZ(x=position.x, y=position.y))
                >> g.ConvexHull()
            )
            domain_size = g.DomainSize(geometry=convex_hull)
        with g.Frame("2. Test each edge direction for the smallest rectangle"):
            edge_vertices = g.EdgeVertices()
            repeat_zone = g.RepeatZone(domain_size.o.edge_count)
            best_area = repeat_zone.items.float(1_000_000_000_000_000_000_000_000_000_000.0, "Best Area")
            best_axis = repeat_zone.items.vector((1.0, 0.0, 0.0), "Best Axis")
            vector = edge_vertices.o.position_2 - edge_vertices.o.position_1
            sample_index = g.SampleIndex.edge.vector(convex_hull, g.CombineXYZ(x=vector.x, y=vector.y), repeat_zone.iteration)
            vector_math = sample_index.o.value.normalize()
            attribute_statistic = g.AttributeStatistic.point.float(convex_hull, attribute=g.Position().o.position.dot(vector_math))
            attribute_statistic_1 = g.AttributeStatistic.point.float(convex_hull, attribute=g.Position().o.position.dot(g.CombineXYZ(x=vector_math.y * -1.0, y=vector_math.x)))
            math_1 = (attribute_statistic.o.max - attribute_statistic.o.min) * (attribute_statistic_1.o.max - attribute_statistic_1.o.min)
            boolean_math = (sample_index.o.value.length() > 0.0) & (math_1 < best_area.current)
            boolean_math.switch.float(best_area.current, math_1) >> best_area.next
            boolean_math.switch.vector(best_axis.current, vector_math) >> best_axis.next
        with g.Frame("3. Measure the winning axes"):
            combine_xyz = g.CombineXYZ(x=best_axis.result.y * -1.0, y=best_axis.result.x)
            attribute_statistic_2 = g.AttributeStatistic.point.float(convex_hull, attribute=g.Position().o.position.dot(best_axis.result))
            attribute_statistic_2.o.max - attribute_statistic_2.o.min >> size_u
            attribute_statistic_3 = g.AttributeStatistic.point.float(convex_hull, attribute=g.Position().o.position.dot(combine_xyz))
            attribute_statistic_3.o.max - attribute_statistic_3.o.min >> size_v

        best_axis.result >> axis_u
        combine_xyz >> axis_v