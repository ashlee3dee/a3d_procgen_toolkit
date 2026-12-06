import math
from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from .a3d_polygon_metrics_2d import A3DPolygonMetrics2D
from .a3d_planarize_polygons import A3DPlanarizePolygons


class A3DRadialCityBlocks(CustomGeometryGroup):
    _name = "A3D_Radial City Blocks"
    _color_tag = "GEOMETRY"
    _tree_properties = {"description": "Divides horizontal polygons into city blocks at their original elevations, separated by ring roads and radial streets. Holes are not supported.", "default_group_node_width": 220}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        curve = tree.inputs.geometry("Curve", description="Horizontal polygon curves or mesh boundaries at arbitrary constant Z elevations. Each outline is filled independently around its own center; holes are not supported")
        center_offset = tree.inputs.vector("Center Offset", (0.0, 0.0, 0.0), description="Moves the radial center away from each polygon's area centroid. Z is ignored", structure_type="SINGLE", subtype="TRANSLATION", force_non_field=True)
        plaza_radius = tree.inputs.float("Plaza Radius", 15.0, description="Radius of the first ring road's centerline. The open space inside it becomes a round plaza block. Rings close to the center lose blocks whose spoke gaps leave no room", min_value=0.0, structure_type="SINGLE", subtype="DISTANCE", force_non_field=True)
        ring_spacing = tree.inputs.float("Ring Spacing", 40.0, description="Average distance between neighboring ring road centerlines", min_value=0.01, structure_type="SINGLE", subtype="DISTANCE", force_non_field=True)
        ring_variation = tree.inputs.float("Ring Variation", 0.3, description="Random change of each ring's width, as a fraction of Ring Spacing. Also changes how many rings fit", min_value=0.0, max_value=1.0, structure_type="SINGLE", subtype="FACTOR", force_non_field=True)
        block_length = tree.inputs.float("Block Length", 50.0, description="Target arc length of a block along the middle of its ring. Sets each ring's spoke count, so outer rings get more spokes", min_value=0.01, structure_type="SINGLE", subtype="DISTANCE", force_non_field=True)
        spoke_variation = tree.inputs.float("Spoke Variation", 0.3, description="Random change of each ring's spoke count, as a fraction of the count from Block Length", min_value=0.0, max_value=1.0, structure_type="SINGLE", subtype="FACTOR", force_non_field=True)
        min_spokes = tree.inputs.integer("Min Spokes", 4, description="Fewest spokes (and blocks) a ring can have", min_value=1, structure_type="SINGLE", force_non_field=True)
        spoke_twist = tree.inputs.float("Spoke Twist", 1.0, description="Random rotation of each ring's spokes, as a fraction of one block's angle. 0 starts every ring's spokes at the same angle", min_value=0.0, max_value=1.0, structure_type="SINGLE", subtype="FACTOR", force_non_field=True)
        street_width = tree.inputs.float("Street Width", 6.0, description="Width of the ring and spoke streets between blocks. The polygon boundary gets no street", min_value=0.0, structure_type="SINGLE", subtype="DISTANCE", force_non_field=True)
        arc_resolution = tree.inputs.integer("Arc Resolution", 8, description="Points along each block's inner and outer arc. The plaza uses four times as many", min_value=2, structure_type="SINGLE", force_non_field=True)
        seed = tree.inputs.integer("Seed", 0, description="Seed for ring widths, spoke counts and rotations", structure_type="SINGLE", force_non_field=True)
        blocks = tree.outputs.geometry("Blocks", description="Closed counter-clockwise block curves at their source polygon elevations with Block ID, Source Index, Ring Index and Sector Index fields")
        faces = tree.outputs.geometry("Faces", description="The blocks as filled n-gon faces at their source polygon elevations, one mesh island per block, with the same fields")
        block_id = tree.outputs.integer("Block ID", description="Unique index of each block. Available on both the curves and the faces")
        source_index = tree.outputs.integer("Source Index", description="Index of the input curve each block fills")
        ring_index = tree.outputs.integer("Ring Index", description="Ring a block lies in. 0 is the plaza, 1 the first ring outside it")
        sector_index = tree.outputs.integer("Sector Index", description="Position of the block around its ring, counter-clockwise from the ring's first spoke")

        math_1 = street_width * 0.5
        with g.Frame("1. Flatten the polygons to XY"):
            prepared = A3DPlanarizePolygons(Geometry=curve)
            set_position = prepared.o.curves
        for_each = g.ForEachGeometryElementZone(geometry=set_position, domain="CURVE")
        with g.Frame("2. Center and reach of this polygon"):
            # Keep AttributeStatistic summation order for boolean stability.
            with g.Frame("Area centroid (shoelace)"):
                position_1 = g.Position()
                value = position_1.o.position.point.at(g.OffsetPointInCurve(offset=1).o.point_index)
                math_2 = position_1.o.position.x * value.y - value.x * position_1.o.position.y
                attribute_statistic = g.AttributeStatistic.point.float(for_each.input.o.element, attribute=(position_1.o.position.x + value.x) * math_2)
                attribute_statistic_1 = g.AttributeStatistic.point.float(for_each.input.o.element, attribute=(position_1.o.position.y + value.y) * math_2)
                math_3 = g.AttributeStatistic.point.float(for_each.input.o.element, attribute=math_2).o.sum * 3.0
                combine_xyz = g.CombineXYZ(x=attribute_statistic.o.sum / math_3, y=attribute_statistic_1.o.sum / math_3)
            combine_xyz_1 = g.CombineXYZ(x=g.SeparateXYZ(vector=center_offset).o.x, y=g.SeparateXYZ(vector=center_offset).o.y)
            vector_math = combine_xyz.o.vector + combine_xyz_1
            attribute_statistic_2 = g.AttributeStatistic.point.float(for_each.input.o.element, attribute=(g.Position().o.position - vector_math).length())
        integer_math = seed + for_each.index * 7919
        with g.Frame("3. Rings: random widths stacked outward from the plaza"):
            with g.Frame("inner = plaza + widths of the rings before"):
                math_4 = ring_spacing * (1.0 + ring_variation * g.RandomValue.float(-1.0, id=g.Index(), seed=integer_math + 0))
                math_5 = plaza_radius + math_4.point.leading()
                math_6 = math_5 - math_4
            with g.Frame("Spokes: count from Block Length, random rotation"):
                math_7 = math.tau * (math_6 + math_5) * 0.5 / block_length * (1.0 + spoke_variation * g.RandomValue.float(-1.0, id=g.Index(), seed=integer_math + 1))
                float_to_integer = g.FloatToInteger(float=math_7.max(min_spokes))
                math_8 = (g.RandomValue.float(-1.0, id=g.Index(), seed=integer_math + 2).o.value * 0.5 + 0.5) * spoke_twist
                math_9 = math_8 * math.tau / float_to_integer
            with g.Frame("Enough ring candidates to always reach the farthest corner"):
                math_10 = (attribute_statistic_2.o.max - plaza_radius).max(0.0) / (ring_spacing * (1.0 - ring_variation).max(0.05))
                points = g.Points(count=g.FloatToInteger(float=(math_10.ceil() + 1.0).min(512.0)))
            delete_geometry = (
                points
                >> g.StoreNamedAttribute.point.float(name="_a3d_inner", value=math_6)
                >> g.StoreNamedAttribute.point.float(name="_a3d_outer", value=math_5)
                >> g.StoreNamedAttribute.point.integer(name="_a3d_spokes", value=float_to_integer)
                >> g.StoreNamedAttribute.point.float(name="_a3d_rotation", value=math_9)
                >> g.StoreNamedAttribute.point.integer(name="ring_index", value=g.Index().o.index + 1)
                >> g.DeleteGeometry.point(selection=g.NamedAttribute.float("_a3d_inner").o.attribute >= attribute_statistic_2.o.max)
            )
        with g.Frame("4. Sectors: one point per block, between two spokes"):
            with g.Frame("Street gaps: a = inner + w/2, b = outer - w/2"):
                math_11 = g.NamedAttribute.float("_a3d_inner").o.attribute + math_1
                math_12 = g.NamedAttribute.float("_a3d_outer").o.attribute - math_1
            with g.Frame("Spoke gap angle at a: asin(w/2 / a)"):
                math_13 = math.tau / g.NamedAttribute.integer("_a3d_spokes").o.attribute - (math_1 / math_11.max(0.000001)).min(1.0).asin() * 2.0
                boolean_math = (math_12 > math_11) & (math_13 > 0.001) & (math_1 < math_11)
            duplicate_elements = (
                delete_geometry
                >> g.DuplicateElements.point(amount=g.NamedAttribute.integer("_a3d_spokes").o.attribute)
            )
            store_named_attribute = (
                duplicate_elements
                >> g.StoreNamedAttribute.point.integer(name="sector_index", value=duplicate_elements.o.duplicate_index)
                >> g.DeleteGeometry.point(selection=~boolean_math)
                >> g.StoreNamedAttribute.point.integer(name="_a3d_block", value=g.Index())
            )
        with g.Frame("5. Block outlines: inner arc, then outer arc back"):
            duplicate_elements_1 = (
                store_named_attribute
                >> g.DuplicateElements.point(amount=arc_resolution * 2)
            )
            with g.Frame("Which arc, and how far along it"):
                compare = duplicate_elements_1.o.duplicate_index >= arc_resolution
                switch = compare.switch.integer(duplicate_elements_1.o.duplicate_index, arc_resolution * 2 - 1 - duplicate_elements_1.o.duplicate_index)
                math_14 = switch / (arc_resolution - 1.0)
                switch_1 = compare.switch.float(g.NamedAttribute.float("_a3d_inner").o.attribute + math_1, g.NamedAttribute.float("_a3d_outer").o.attribute - math_1)
            with g.Frame("Edges parallel to the spokes: shift by asin(w/2 / r)"):
                math_15 = math.tau / g.NamedAttribute.integer("_a3d_spokes").o.attribute
                with g.Frame("Inner arc points out by 1/cos(half step): chords stay outside"):
                    switch_2 = compare.switch.float(switch_1 * (1.0 / (math_15 / ((arc_resolution - 1.0) * 2.0)).cos()), switch_1)
                math_16 = g.NamedAttribute.float("_a3d_rotation").o.attribute + g.NamedAttribute.integer("sector_index").o.attribute * math_15
                math_17 = (math_1 / switch_2).min(1.0).asin()
                math_18 = math_16 + math_17 + math_14 * (math_15 - math_17 * 2.0)
            set_spline_cyclic = (
                duplicate_elements_1
                >> g.SetPosition(position=vector_math + g.CombineXYZ(x=math_18.cos() * switch_2, y=math_18.sin() * switch_2))
                >> g.PointsToCurves(curve_group_id=g.NamedAttribute.integer("_a3d_block").o.attribute, weight=duplicate_elements_1.o.duplicate_index + 0.0)
                >> g.SetSplineCyclic(cyclic=True)
            )
            with g.Frame("Keep ring and sector ids on the curves"):
                store_named_attribute_1 = (
                    set_spline_cyclic
                    >> g.StoreNamedAttribute.spline.integer(name="ring_index", value=g.NamedAttribute.integer("ring_index").o.attribute)
                    >> g.StoreNamedAttribute.spline.integer(name="sector_index", value=g.NamedAttribute.integer("sector_index").o.attribute)
                )
        with g.Frame("6. Plaza: a disk inside the first ring road"):
            math_19 = plaza_radius - math_1
            delete_geometry_1 = (
                g.CurveCircle(resolution=arc_resolution * 4, radius=math_19.max(0.0))
                >> g.SetPosition(offset=vector_math)
                >> g.DeleteGeometry.point(selection=math_19 <= 0.0)
            )
            join_geometry = g.JoinGeometry(geometry=(delete_geometry_1, store_named_attribute_1))
        with g.Frame("7. Clip each block to the polygon (handles concave polygons)"):
            with g.Frame("Polygon solid, taller than the blocks"):
                with g.Frame("Extrude the filled outline into a closed prism"):
                    set_position_1 = (
                        g.FillCurve(curve=for_each.input.o.element, mode="N-gons")
                        >> g.FlipFaces(selection=g.Normal().o.normal.z < 0.0)
                        >> g.SetPosition(offset=(0.0, 0.0, -1.0))
                    )
                    extrude_mesh = g.ExtrudeMesh(mesh=set_position_1, offset=(0.0, 0.0, 1.0), offset_scale=3.0, individual=False)
                    merge_by_distance = g.MergeByDistance(geometry=g.JoinGeometry(geometry=(extrude_mesh, g.FlipFaces(mesh=set_position_1))), distance=0.00001)
            for_each_1 = g.ForEachGeometryElementZone(geometry=join_geometry, domain="CURVE")
            ring = for_each_1.items.integer(g.NamedAttribute.integer("ring_index").o.attribute, "Ring")
            sector = for_each_1.items.integer(g.NamedAttribute.integer("sector_index").o.attribute, "Sector")
            with g.Frame("Block solid AND polygon solid"):
                with g.Frame("Extrude the filled outline into a closed prism"):
                    set_position_2 = (
                        g.FillCurve(curve=for_each_1.input.o.element, mode="N-gons")
                        >> g.FlipFaces(selection=g.Normal().o.normal.z < 0.0)
                        >> g.SetPosition()
                    )
                    join_geometry_1 = g.JoinGeometry(geometry=(g.ExtrudeMesh(mesh=set_position_2, offset=(0.0, 0.0, 1.0), individual=False), g.FlipFaces(mesh=set_position_2)))
                    merge_by_distance_1 = g.MergeByDistance(geometry=join_geometry_1, distance=0.00001)
                mesh_boolean = g.MeshBoolean(mesh_2=(merge_by_distance_1, merge_by_distance), operation="INTERSECT")
            with g.Frame("Outline the clipped block"):
                with g.Frame("Keep upward faces (block footprints)"):
                    delete_geometry_2 = (
                        mesh_boolean
                        >> g.DeleteGeometry.face(selection=g.Normal().o.normal.z < 0.5)
                    )
                with g.Frame("Trace boundaries into closed curves"):
                    mesh_to_curve = (
                        delete_geometry_2
                        >> g.MeshToCurve(selection=g.Compare.integer.equal(g.EdgeNeighbors(), 1))
                    )
                with g.Frame("Remove leftover points on straight lines"):
                    position_2 = g.Position()
                    vector_math_1 = position_2.o.position - position_2.o.position.point.at(g.OffsetPointInCurve(offset=-1).o.point_index)
                    vector_math_2 = position_2.o.position.point.at(g.OffsetPointInCurve(offset=1).o.point_index) - position_2
                    compare_1 = vector_math_1.cross(vector_math_2).length() <= vector_math_1.length() * vector_math_2.length() * 0.0001
                    delete_geometry_3 = (
                        mesh_to_curve
                        >> g.DeleteGeometry.point(selection=compare_1)
                    )
                with g.Frame("Flatten to XY"):
                    set_position_3 = (
                        delete_geometry_3
                        >> g.SetPosition(position=g.CombineXYZ(x=position_2.o.position.x, y=position_2.o.position.y))
                    )
            store_named_attribute_2 = (
                set_position_3
                >> g.StoreNamedAttribute.spline.integer(name="ring_index", value=ring.output)
                >> g.StoreNamedAttribute.spline.integer(name="sector_index", value=sector.output)
            )
            curve_1 = for_each_1.generated_items.geometry(store_named_attribute_2, "Curve")
            store_named_attribute_3 = g.StoreNamedAttribute.spline.integer(curve_1.output, name="source_index", value=for_each.index)
        curve_2 = for_each.generated_items.geometry(store_named_attribute_3, "Curve")
        with g.Frame("8. Finish: orient, number and fill the blocks"):
            with g.Frame("Make blocks counter-clockwise"):
                reverse_curve = g.ReverseCurve(curve=curve_2.output, selection=A3DPolygonMetrics2D().o.winding < 0.0)
            with g.Frame("Number the blocks"):
                store_named_attribute_4 = g.StoreNamedAttribute.spline.integer(reverse_curve, name="block_id", value=g.Index())
            with g.Frame("Fill each block (with its ids)"):
                for_each_2 = g.ForEachGeometryElementZone(geometry=store_named_attribute_4, domain="CURVE")
                source = for_each_2.items.integer(g.NamedAttribute.integer("source_index").o.attribute, "Source")
                ring_1 = for_each_2.items.integer(g.NamedAttribute.integer("ring_index").o.attribute, "Ring")
                sector_1 = for_each_2.items.integer(g.NamedAttribute.integer("sector_index").o.attribute, "Sector")
                block_id_1 = for_each_2.generated_items.integer(name="Block ID", domain="FACE")
                source_index_1 = for_each_2.generated_items.integer(name="source_index", domain="FACE")
                ring_index_1 = for_each_2.generated_items.integer(name="ring_index", domain="FACE")
                sector_index_1 = for_each_2.generated_items.integer(name="sector_index", domain="FACE")
                faces_1 = for_each_2.generated_items.geometry(
                    g.FillCurve(curve=for_each_2.input.o.element, mode="N-gons")
                    >> g.SetPosition(offset=g.CombineXYZ(z=g.SampleIndex.point.vector(prepared.o.height_reference, g.Position(), source.output).o.value.z)),
                    "Faces",
                )
                for_each_2.index >> block_id_1.input
                source.output >> source_index_1.input
                ring_1.output >> ring_index_1.input
                sector_1.output >> sector_index_1.input
                (
                    g.StoreNamedAttribute.face.integer(faces_1.output, name="block_id", value=block_id_1.output)
                    >> g.StoreNamedAttribute.face.integer(name="source_index", value=source_index_1.output)
                    >> g.StoreNamedAttribute.face.integer(name="ring_index", value=ring_index_1.output)
                    >> g.StoreNamedAttribute.face.integer(name="sector_index", value=sector_index_1.output)
                    >> faces
                )
            with g.Frame("Field outputs"):
                named_attribute = g.NamedAttribute.integer("block_id")
                named_attribute_1 = g.NamedAttribute.integer("source_index")
                named_attribute_2 = g.NamedAttribute.integer("ring_index")
                named_attribute_3 = g.NamedAttribute.integer("sector_index")

        with g.Frame("9. Restore each block's source polygon elevation"):
            elevation = g.SampleIndex.point.vector(prepared.o.height_reference, g.Position(), g.NamedAttribute.integer("source_index").o.attribute).o.value.z
            g.SetPosition(geometry=store_named_attribute_4, offset=g.CombineXYZ(z=elevation)) >> blocks
        named_attribute >> block_id
        named_attribute_1 >> source_index
        named_attribute_2 >> ring_index
        named_attribute_3 >> sector_index
