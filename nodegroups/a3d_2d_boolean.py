from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from .a3d_collect_planar_outlines import A3DCollectPlanarOutlines
from .a3d_polygon_metrics_2d import A3DPolygonMetrics2D


class A3D2DBoolean(CustomGeometryGroup):
    _name = "A3D_2D Boolean"
    _color_tag = "GEOMETRY"
    _tree_properties = {"description": "Combines closed curves or mesh boundaries with boolean operations in the XY plane, supporting holes through even-odd filling.", "default_group_node_width": 220}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        curve_a = tree.inputs.geometry("Curve A", description="Closed curves or mesh boundaries for operand A. Instances are realized; Z and input attributes are discarded. Nested contours form holes using even-odd filling")
        curve_b = tree.inputs.geometry("Curve B", description="Closed curves or mesh boundaries for operand B. Winding is ignored. Overlapping contours within this operand cancel under even-odd filling")
        operation = tree.inputs.menu("Operation", description="Intersection, Union, Difference (A minus B), or Exclusive Or", structure_type="SINGLE", force_non_field=True)
        tolerance = tree.inputs.float("Tolerance", 0.000001, description="Absolute XY welding distance, with a float32 precision floor of 1e-7 times the combined XY span. Smaller features may merge or disappear; zero still welds numerical seams", min_value=0.0, structure_type="SINGLE", subtype="DISTANCE", force_non_field=True)
        boundaries = tree.outputs.geometry("Boundaries", description="Closed polygon curves at Z = 0: counter-clockwise outer loops and clockwise holes. Group by Region ID when filling so holes remain empty")
        faces = tree.outputs.geometry("Faces", description="Triangulated filled result at Z = 0 with upward normals and face-domain Region ID. Point-contact regions have separate vertices")
        region_id = tree.outputs.integer("Region ID", description="Connected filled-region index, shared by its outer and hole boundaries and by its faces. IDs are local to this result, not persistent across edits")
        boundary_id = tree.outputs.integer("Boundary ID", description="Unique curve-domain index for each outer or hole loop; available on Boundaries only")
        is_hole = tree.outputs.boolean("Is Hole", description="Curve-domain flag for clockwise hole loops; false on outer loops. Available on Boundaries only")

        with g.Frame("1. Resolve operation and flatten input boundaries"):
            set_position = A3DCollectPlanarOutlines(Geometry=curve_a, **{"Polygonize Curves": True}).o.curves
            set_position_1 = A3DCollectPlanarOutlines(Geometry=curve_b, **{"Polygonize Curves": True}).o.curves
            menu_switch = g.MenuSwitch.integer(operation, {"Intersection": 0, "Union": 1, "Difference": 2, "Exclusive Or": 3})
        with g.Frame("2. Normalize XY origin and scale for float precision"):
            bounding_box = g.BoundingBox(geometry=g.JoinGeometry(geometry=(set_position, set_position_1)))
            vector_math = (bounding_box.o.min + bounding_box.o.max) * 0.5
            vector = bounding_box.o.max - bounding_box.o.min
            math_1 = vector.x.max(vector.y)
            switch = (math_1 > 0.0).switch.float(1.0, math_1)
            math_2 = (tolerance / switch).max(0.0000001)
            set_position_2 = g.SetPosition(geometry=set_position, position=(g.Position().o.position - vector_math) * (1.0 / switch))
            set_position_3 = g.SetPosition(geometry=set_position_1, position=(g.Position().o.position - vector_math) * (1.0 / switch))
            join_geometry_2 = g.JoinGeometry(geometry=(set_position_2, set_position_3))
        with g.Frame("3. Complementary fills cover all operand regions"):
            with g.Frame("Even parity: same boundaries plus enclosing rectangle"):
                bounding_box_1 = g.BoundingBox(geometry=join_geometry_2)
                math_3 = (bounding_box_1.o.max - bounding_box_1.o.min).length().max(1.0)
                quadrilateral = g.Quadrilateral(width=bounding_box_1.o.max.x - bounding_box_1.o.min.x + math_3 * 2.0, height=bounding_box_1.o.max.y - bounding_box_1.o.min.y + math_3 * 2.0)
                set_position_4 = g.SetPosition(geometry=quadrilateral, offset=(bounding_box_1.o.min + bounding_box_1.o.max) * 0.5)
                fill_curve = g.FillCurve(curve=g.JoinGeometry(geometry=(join_geometry_2, set_position_4)))
            with g.Frame("Odd parity: joined boundaries with even-odd fill"):
                fill_curve_1 = g.FillCurve(curve=join_geometry_2)
            join_geometry_3 = g.JoinGeometry(geometry=(fill_curve_1, fill_curve))
        with g.Frame("4. Classify triangle centers against each operand"):
            raycast = g.Raycast.float(g.FillCurve(curve=set_position_2), source_position=g.Position().o.position + (0.0, 0.0, 1.0), ray_length=2.0)
            raycast_1 = g.Raycast.float(g.FillCurve(curve=set_position_3), source_position=g.Position().o.position + (0.0, 0.0, 1.0), ray_length=2.0)
            index_switch = g.IndexSwitch.boolean(menu_switch.o.output, (raycast.o.is_hit & raycast_1.o.is_hit, raycast.o.is_hit | raycast_1.o.is_hit, raycast.o.is_hit & ~raycast_1.o.is_hit, g.Compare.float.not_equal(raycast.o.is_hit, raycast_1.o.is_hit, 0.0001)))
            delete_geometry = (
                join_geometry_3
                >> g.DeleteGeometry.face(selection=~index_switch.o.output)
            )
        with g.Frame("5. Weld seams; separate point-contact face fans"):
            store_named_attribute = (
                delete_geometry
                >> g.MergeByDistance(distance=math_2)
                >> g.SplitEdges(selection=g.Compare.integer.equal(g.EdgeNeighbors(), 1))
                >> g.FlipFaces(selection=g.Normal().o.normal.z < 0.0)
                >> g.StoreNamedAttribute.point.integer(name="a3d_boolean_region_id", value=g.MeshIsland().o.island_index)
                >> g.StoreNamedAttribute.face.integer(name="a3d_boolean_region_id", value=g.NamedAttribute.integer("a3d_boolean_region_id").o.attribute)
            )
        with g.Frame("6. Trace closed boundaries with filled region on left"):
            mesh_to_curve = g.MeshToCurve(mesh=store_named_attribute, selection=g.Compare.integer.equal(g.EdgeNeighbors(), 1))
            for_each = g.ForEachGeometryElementZone(geometry=mesh_to_curve, domain="CURVE")
            region = for_each.items.integer(g.NamedAttribute.integer("a3d_boolean_region_id").o.attribute, "Region")
            with g.Frame("Match first curve segment to its upward face edge"):
                corners_of_edge = g.CornersOfEdge(edge_index=g.Index())
                evaluate_at_index = g.Position().o.position.corner.at(g.OffsetCornerInFace(corner_index=corners_of_edge.o.corner_index, offset=1))
                sample_index = g.SampleIndex.point.vector(for_each.input.o.element, g.Position())
                sample_index_1 = g.SampleIndex.point.vector(for_each.input.o.element, g.Position(), 1)
                sample_nearest = g.SampleNearest.edge(store_named_attribute, (sample_index.o.value + sample_index_1) * 0.5)
                sample_index_2 = g.SampleIndex.edge.vector(store_named_attribute, evaluate_at_index - g.Position().o.position.corner.at(corners_of_edge.o.corner_index), sample_nearest)
                reverse_curve = g.ReverseCurve(curve=for_each.input.o.element, selection=sample_index_2.o.value.dot(sample_index_1.o.value - sample_index) < 0.0)
            with g.Frame("Clockwise loops are holes of the same region"):
                winding = g.SampleIndex.spline.float(reverse_curve, A3DPolygonMetrics2D().o.winding, 0).o.value
                store_named_attribute_1 = g.StoreNamedAttribute.spline.integer(reverse_curve, name="a3d_boolean_region_id", value=region.output)
                store_named_attribute_2 = g.StoreNamedAttribute.spline.boolean(store_named_attribute_1, name="a3d_boolean_is_hole", value=winding < 0.0)
            boundary_curve = for_each.generated_items.geometry(store_named_attribute_2, "Boundary")
            store_named_attribute_3 = g.StoreNamedAttribute.spline.integer(boundary_curve.output, name="a3d_boolean_boundary_id", value=g.Index())
        with g.Frame("7. Restore XY origin and publish geometry and fields"):
            named_attribute = g.NamedAttribute.integer("a3d_boolean_region_id")
            named_attribute_1 = g.NamedAttribute.integer("a3d_boolean_boundary_id")
            named_attribute_2 = g.NamedAttribute.boolean("a3d_boolean_is_hole")
            (
                store_named_attribute_3
                >> g.SetPosition(position=g.Position().o.position * switch + vector_math)
                >> boundaries
            )
            set_position_5 = g.SetPosition(geometry=store_named_attribute, position=g.Position().o.position * switch + vector_math)

        set_position_5 >> faces
        named_attribute >> region_id
        named_attribute_1 >> boundary_id
        named_attribute_2 >> is_hole

        operation.default_value = "Intersection"
