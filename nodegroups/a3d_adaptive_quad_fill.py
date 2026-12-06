import math
from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from .a3d_collect_planar_outlines import A3DCollectPlanarOutlines
from .a3d_pair_triangles_to_quads import A3DTrianglesToQuads
from .a3d_resample_curve_sharp import A3DResampleCurveSharp


class A3DAdaptiveQuadFill(CustomGeometryGroup):
    _name = "A3D_Adaptive Quad Fill"
    _color_tag = "GEOMETRY"
    _tree_properties = {"description": "Fills closed XY outlines with an adaptive mesh of square cells that grow larger toward the interior.", "default_group_node_width": 220}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        curve = tree.inputs.geometry("Curve", description="Closed curves to fill. Filled meshes (e.g. converted text) also work: their open edges are used as the outline. Holes are filled even-odd like Fill Curve")
        cell_size = tree.inputs.float("Cell Size", 0.1, description="Size of the smallest squares, used along the outline", min_value=0.0001, structure_type="SINGLE", subtype="DISTANCE", force_non_field=True)
        levels = tree.inputs.integer("Levels", 4, description="How many times the squares may double in size towards the inside. The largest squares are Cell Size x 2^Levels", min_value=0, max_value=12, structure_type="SINGLE", force_non_field=True)
        grading = tree.inputs.float("Grading", 0.0, description="Extra squares of each size before the next size up, measured in squares of that size. 0 gives the fewest squares; larger values give smoother size changes", min_value=0.0, structure_type="SINGLE", force_non_field=True)
        fit_outline = tree.inputs.boolean("Fit Outline", True, description="Fill the gap between the squares and the curve with a band of quads and triangles. Off leaves a staircase of whole squares whose centres are inside the shape", structure_type="SINGLE", force_non_field=True)
        sharp_angle = tree.inputs.float("Sharp Angle", math.pi / 6, description="With Fit Outline, outline points that turn by more than this angle are kept as band vertices so corners stay sharp", min_value=0.0, max_value=math.pi, structure_type="SINGLE", subtype="ANGLE", force_non_field=True)
        mesh = tree.outputs.geometry("Mesh", description="Quad-dominant mesh filling the curves, at Z = 0 with upward normals")
        level = tree.outputs.integer("Level", description="Face size level: 0 for the smallest squares and the outline band, n for squares of Cell Size x 2^n. Transition faces take their cell's level")
        square = tree.outputs.boolean("Square", description="True on whole quadtree squares, false on transition faces and the outline band")

        with g.Frame("1. Collect evaluated XY outlines"):
            switch = fit_outline.switch.float(true=cell_size * 0.2)
            set_position = A3DCollectPlanarOutlines(Geometry=curve, **{"Evaluate Curves": True}).o.curves
            curve_to_mesh = g.CurveToMesh(curve=set_position)
            fill_curve = g.FillCurve(curve=set_position)
        with g.Frame("2. Grid of the largest cells over the bounding box"):
            math_1 = cell_size * 2.0 ** levels
            bounding_box = g.BoundingBox(geometry=set_position)
            vector = bounding_box.o.max - bounding_box.o.min
            float_to_integer = g.FloatToInteger(float=(vector.x / math_1).ceil().max(1.0), rounding_mode="FLOOR")
            float_to_integer_1 = g.FloatToInteger(float=(vector.y / math_1).ceil().max(1.0), rounding_mode="FLOOR")
            mesh_to_points = (
                g.Grid(size_x=(float_to_integer.o.integer - 1) * math_1, size_y=(float_to_integer_1.o.integer - 1) * math_1, vertices_x=float_to_integer, vertices_y=float_to_integer_1)
                >> g.TransformGeometry(translation=(bounding_box.o.min + bounding_box.o.max) * g.CombineXYZ(x=0.5, y=0.5))
                >> g.MeshToPoints()
            )
        with g.Frame("3. Quadtree: split cells the outline may cross, one level per s"):
            repeat_zone = g.RepeatZone(levels)
            active = repeat_zone.items.geometry(mesh_to_points, "Active")
            leaves = repeat_zone.items.geometry(name="Leaves")
            cell_size_1 = repeat_zone.items.float(math_1, "Cell Size")
            level_1 = repeat_zone.items.integer(levels, "Level")
            with g.Frame("Near = outline within half a diagonal (+ Grading, + clearance)"):
                compare = g.GeometryProximity(geometry=curve_to_mesh, target_element="EDGES").o.distance < cell_size_1.current * (grading + 0.7071068) + switch
            with g.Frame("Far cells inside the shape are finished; far cells outside go"):
                store_named_attribute = (
                    g.DeleteGeometry.point(active.current, compare | ~(g.GeometryProximity(geometry=fill_curve).o.distance < cell_size * 0.001))
                    >> g.StoreNamedAttribute.point.integer(name=".a3d_quadtree_level", value=level_1.current)
                    >> g.StoreNamedAttribute.point.float(name=".a3d_quadtree_size", value=cell_size_1.current)
                )
                join_geometry = g.JoinGeometry(geometry=(leaves.current, store_named_attribute))
            with g.Frame("Near cells split into four children a quarter cell away"):
                duplicate_elements = g.DuplicateElements.point(active.current, compare, 4)
                combine_xyz = g.CombineXYZ(x=duplicate_elements.o.duplicate_index.modulo(2) * 2 - 1, y=duplicate_elements.o.duplicate_index // 2 * 2 - 1)
                set_position_1 = (
                    duplicate_elements
                    >> g.SetPosition(offset=combine_xyz.o.vector * (cell_size_1.current * 0.25))
                )
            set_position_1 >> active.next
            join_geometry >> leaves.next
            cell_size_1.current * 0.5 >> cell_size_1.next
            level_1.current - 1 >> level_1.next
        with g.Frame("4. Keep the smallest cells whose centres are inside"):
            with g.Frame("With Fit Outline, keep whole cells clear of the outline"):
                compare_1 = g.GeometryProximity(geometry=curve_to_mesh, target_element="EDGES").o.distance >= fit_outline.switch.float(true=cell_size * 0.7071068 + switch)
                boolean_math = (g.GeometryProximity(geometry=fill_curve).o.distance < cell_size * 0.001) & compare_1
            store_named_attribute_1 = (
                active.result
                >> g.DeleteGeometry.point(selection=~boolean_math)
                >> g.StoreNamedAttribute.point.integer(name=".a3d_quadtree_level")
                >> g.StoreNamedAttribute.point.float(name=".a3d_quadtree_size", value=cell_size)
            )
            join_geometry_1 = g.JoinGeometry(geometry=(leaves.result, store_named_attribute_1))
        with g.Frame("5. Balance: split cells beside cells under half their size"):
            repeat_zone_1 = g.RepeatZone(levels * 2)
            cells = repeat_zone_1.items.geometry(join_geometry_1, "Cells")
            with g.Frame("Every cell as a square face (face index = cell index)"):
                instance_on_points = g.InstanceOnPoints(points=cells.current, instance=g.Grid(vertices_x=2, vertices_y=2), scale=g.NamedAttribute.float(".a3d_quadtree_size").o.attribute)
                realize_instances = g.RealizeInstances(geometry=instance_on_points)
            with g.Frame("Each cell probes a quarter cell past each of its sides"):
                duplicate_elements_1 = g.DuplicateElements.point(cells.current, amount=4)
                index_switch = g.IndexSwitch.vector(duplicate_elements_1.o.duplicate_index, ((0.0, -1.0, 0.0), (1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (-1.0, 0.0, 0.0)))
                vector_math = index_switch.o.output * (g.NamedAttribute.float(".a3d_quadtree_size").o.attribute * 0.75)
                set_position_2 = duplicate_elements_1 >> g.SetPosition(offset=vector_math)
            with g.Frame("The cell there must be at most twice the prober's size"):
                compare_2 = g.GeometryProximity(geometry=realize_instances).o.distance < g.NamedAttribute.float(".a3d_quadtree_size").o.attribute * 0.1
                sample_nearest = g.SampleNearest.face(realize_instances, g.Position())
                sample_index = g.SampleIndex.point.float(cells.current, g.NamedAttribute.float(".a3d_quadtree_size").o.attribute, sample_nearest)
                boolean_math_1 = compare_2 & (sample_index > g.NamedAttribute.float(".a3d_quadtree_size").o.attribute * 3.0)
                capture = g.CaptureAttribute.point(geometry=set_position_2)
                cell_across = capture.items.integer(sample_nearest, "Cell Across")
                too_big = capture.items.boolean(boolean_math_1, "Too Big")
                delete_geometry = (
                    capture.o.geometry
                    >> g.DeleteGeometry.point(selection=~too_big.output)
                )
            with g.Frame("Cells with any violating probe inside them split"):
                geometry_proximity = (
                    delete_geometry
                    >> g.GeometryProximity(group_id=cell_across.output, sample_group_id=g.Index(), target_element="POINTS")
                )
                capture_1 = g.CaptureAttribute.point(geometry=cells.current)
                split = capture_1.items.boolean(geometry_proximity.o.is_valid, "Split")
                duplicate_elements_2 = (
                    capture_1.o.geometry
                    >> g.DuplicateElements.point(amount=split.output.switch.integer(1, 4))
                )
                combine_xyz_1 = g.CombineXYZ(x=duplicate_elements_2.o.duplicate_index.modulo(2) * 2 - 1, y=duplicate_elements_2.o.duplicate_index // 2 * 2 - 1)
                vector_math_1 = combine_xyz_1.o.vector * (g.NamedAttribute.float(".a3d_quadtree_size").o.attribute * 0.25)
                store_named_attribute_2 = (
                    duplicate_elements_2
                    >> g.SetPosition(selection=split.output, offset=vector_math_1)
                    >> g.StoreNamedAttribute.point.float(selection=split.output, name=".a3d_quadtree_size", value=g.NamedAttribute.float(".a3d_quadtree_size").o.attribute * 0.5)
                    >> g.StoreNamedAttribute.point.integer(selection=split.output, name=".a3d_quadtree_level", value=g.NamedAttribute.integer(".a3d_quadtree_level").o.attribute - 1)
                )
            store_named_attribute_2 >> cells.next
        with g.Frame("6. Which sides touch half-size cells (a 4-bit mask)"):
            with g.Frame("Side 0: is either half-size cell centre past it there?"):
                vector_math_2 = g.CombineXYZ(x=-0.25, y=-0.75).o.vector * g.NamedAttribute.float(".a3d_quadtree_size").o.attribute
                geometry_proximity_1 = g.GeometryProximity(geometry=cells.result, sample_position=g.Position().o.position + vector_math_2, target_element="POINTS")
                vector_math_3 = g.CombineXYZ(x=0.25, y=-0.75).o.vector * g.NamedAttribute.float(".a3d_quadtree_size").o.attribute
                geometry_proximity_2 = g.GeometryProximity(geometry=cells.result, sample_position=g.Position().o.position + vector_math_3, target_element="POINTS")
                compare_3 = geometry_proximity_1.o.distance.min(geometry_proximity_2.o.distance) < g.NamedAttribute.float(".a3d_quadtree_size").o.attribute * 0.1
                switch_1 = compare_3.switch.integer(true=1)
            with g.Frame("Side 1: is either half-size cell centre past it there?"):
                vector_math_4 = g.CombineXYZ(x=0.75, y=-0.25).o.vector * g.NamedAttribute.float(".a3d_quadtree_size").o.attribute
                geometry_proximity_3 = g.GeometryProximity(geometry=cells.result, sample_position=g.Position().o.position + vector_math_4, target_element="POINTS")
                vector_math_5 = g.CombineXYZ(x=0.75, y=0.25).o.vector * g.NamedAttribute.float(".a3d_quadtree_size").o.attribute
                geometry_proximity_4 = g.GeometryProximity(geometry=cells.result, sample_position=g.Position().o.position + vector_math_5, target_element="POINTS")
                compare_4 = geometry_proximity_3.o.distance.min(geometry_proximity_4.o.distance) < g.NamedAttribute.float(".a3d_quadtree_size").o.attribute * 0.1
                switch_2 = compare_4.switch.integer(true=2)
            with g.Frame("Side 2: is either half-size cell centre past it there?"):
                vector_math_6 = g.CombineXYZ(x=0.25, y=0.75).o.vector * g.NamedAttribute.float(".a3d_quadtree_size").o.attribute
                geometry_proximity_5 = g.GeometryProximity(geometry=cells.result, sample_position=g.Position().o.position + vector_math_6, target_element="POINTS")
                vector_math_7 = g.CombineXYZ(x=-0.25, y=0.75).o.vector * g.NamedAttribute.float(".a3d_quadtree_size").o.attribute
                geometry_proximity_6 = g.GeometryProximity(geometry=cells.result, sample_position=g.Position().o.position + vector_math_7, target_element="POINTS")
                compare_5 = geometry_proximity_5.o.distance.min(geometry_proximity_6.o.distance) < g.NamedAttribute.float(".a3d_quadtree_size").o.attribute * 0.1
                switch_3 = compare_5.switch.integer(true=4)
            with g.Frame("Side 3: is either half-size cell centre past it there?"):
                vector_math_8 = g.CombineXYZ(x=-0.75, y=0.25).o.vector * g.NamedAttribute.float(".a3d_quadtree_size").o.attribute
                geometry_proximity_7 = g.GeometryProximity(geometry=cells.result, sample_position=g.Position().o.position + vector_math_8, target_element="POINTS")
                vector_math_9 = g.CombineXYZ(x=-0.75, y=-0.25).o.vector * g.NamedAttribute.float(".a3d_quadtree_size").o.attribute
                geometry_proximity_8 = g.GeometryProximity(geometry=cells.result, sample_position=g.Position().o.position + vector_math_9, target_element="POINTS")
                compare_6 = geometry_proximity_7.o.distance.min(geometry_proximity_8.o.distance) < g.NamedAttribute.float(".a3d_quadtree_size").o.attribute * 0.1
                switch_4 = compare_6.switch.integer(true=8)
            integer_math = switch_1 + switch_2 + switch_3 + switch_4
            with g.Frame("Mask -> template, turned by quarter turns"):
                index_switch_1 = g.IndexSwitch.integer(integer_math, (0, 1, 1, 2, 1, 3, 2, 4, 1, 2, 3, 4, 2, 4, 4, 5))
                index_switch_2 = g.IndexSwitch.integer(integer_math, (0, 0, 1, 0, 2, 0, 1, 0, 3, 3, 1, 3, 2, 2, 1, 0))
            capture_2 = g.CaptureAttribute.point(geometry=cells.result)
            centre = capture_2.items.vector(g.Position(), "Centre")
            size = capture_2.items.float(g.NamedAttribute.float(".a3d_quadtree_size").o.attribute, "Size")
            template = capture_2.items.integer(index_switch_1, "Template")
            turns = capture_2.items.integer(index_switch_2, "Turns")
            level_2 = capture_2.items.integer(g.NamedAttribute.integer(".a3d_quadtree_level").o.attribute, "Level")
            square_1 = capture_2.items.boolean(g.Compare.integer.equal(integer_math, 0), "Square")
        with g.Frame("7. Build each template face from a unit quad"):
            with g.Frame("One copy of the cell per template face"):
                duplicate_elements_3 = (
                    capture_2.o.geometry
                    >> g.DuplicateElements.point(amount=g.IndexSwitch.integer(template.output, (1, 3, 3, 2, 3, 4)))
                )
                index_switch_3 = g.IndexSwitch.integer(template.output * 4 + duplicate_elements_3.o.duplicate_index, (12816, 0, 0, 0, 33795, 33300, 13096, 0, 16440, 20808, 12888, 0, 13888, 25108, 0, 0, 13888, 25876, 26149, 0, 30784, 34068, 25176, 13959))
            with g.Frame("Corner id = hex digit (Index % 4) of the face code"):
                integer_math_1 = index_switch_3.o.output // g.IndexSwitch.integer(g.Index().o.index.modulo(4), (1, 16, 256, 4096))
                integer_math_2 = integer_math_1.modulo(16)
            with g.Frame("Turn: corners and midpoints move round by Quarter Turns"):
                integer_math_3 = integer_math_2 // 4 * 4 + (integer_math_2.modulo(4) + turns.output).modulo(4)
            index_switch_4 = g.IndexSwitch.vector(integer_math_3, ((-0.5, -0.5, 0.0), (0.5, -0.5, 0.0), (0.5, 0.5, 0.0), (-0.5, 0.5, 0.0), (0.0, -0.5, 0.0), (0.5, 0.0, 0.0), (0.0, 0.5, 0.0), (-0.5, 0.0, 0.0), (0.0, 0.0, 0.0), (0.0, 0.0, 0.0), (0.0, 0.0, 0.0), (0.0, 0.0, 0.0)))
            set_position_3 = (
                duplicate_elements_3
                >> g.InstanceOnPoints(instance=g.MeshCircle.n_gon(4))
                >> g.RealizeInstances()
                >> g.SetPosition(position=centre.output + index_switch_4.o.output * size.output)
            )
            with g.Frame("Keep level and square flags on the faces before welding"):
                capture_3 = g.CaptureAttribute.face(geometry=set_position_3)
                level_3 = capture_3.items.integer(level_2.output, "Level")
                square_2 = capture_3.items.boolean(square_1.output, "Square")
        with g.Frame("8. Weld: shared corners and midpoints merge, triangles lose the"):
            merge_by_distance = (
                capture_3.o.geometry
                >> g.MergeByDistance(distance=cell_size * 0.001)
            )
            with g.Frame("Cells touching only at a corner: drop the faces there"):
                repeat_zone_2 = g.RepeatZone(3)
                mesh_1 = repeat_zone_2.items.geometry(merge_by_distance, "Mesh")
                with g.Frame("Bowtie = two more edges than faces at a vertex"):
                    vertex_neighbors = g.VertexNeighbors()
                    compare_7 = vertex_neighbors.o.vertex_count - vertex_neighbors.o.face_count >= 2
                delete_geometry_1 = g.DeleteGeometry.face(mesh_1.current, compare_7.switch.float(true=1.0).point.evaluate() > 0.0)
                delete_geometry_1 >> mesh_1.next
        with g.Frame("9. Fit Outline: fill the gap between the squares and the curve"):
            with g.Frame("Boundary of the squares as curves (its vertices are the mesh's)"):
                mesh_to_curve_1 = g.MeshToCurve(mesh=mesh_1.result, selection=g.EdgeNeighbors() < 2)
            with g.Frame("Outline points one Cell Size apart, sharp corners kept"):
                a3d_resample_curve_sharp = A3DResampleCurveSharp(Curve=set_position, Length=cell_size, **{"Sharp Angle": sharp_angle})
            with g.Frame("Even-odd fill of both: just the gap gets triangles"):
                fill_curve_1 = (
                    g.JoinGeometry(geometry=(a3d_resample_curve_sharp, mesh_to_curve_1))
                    >> g.FillCurve()
                )
            with g.Frame("Make every face point up (+Z)"):
                flip_faces = (
                    fill_curve_1
                    >> g.FlipFaces(selection=g.Normal().o.normal.z < 0.0)
                )
            with g.Frame("Pair outline-band triangles into convex quads"):
                join_geometry_2 = A3DTrianglesToQuads(Mesh=flip_faces).o.mesh
            with g.Frame("Mark the band before joining it to the squares"):
                capture_5 = g.CaptureAttribute.face(geometry=join_geometry_2)
                band = capture_5.items.boolean(True, "Band")
            merge_by_distance_1 = g.MergeByDistance(geometry=g.JoinGeometry(geometry=(mesh_1.result, capture_5.o.geometry)), distance=cell_size * 0.001)
            switch_8 = fit_outline.switch.geometry(mesh_1.result, merge_by_distance_1)
        with g.Frame("10. Make every face point up (+Z), tidy attributes"):
            with g.Frame("Make every face point up (+Z)"):
                flip_faces_1 = (
                    switch_8
                    >> g.FlipFaces(selection=g.Normal().o.normal.z < 0.0)
                )
            (square_2.output & ~band.output) >> square
            (
                flip_faces_1
                >> g.RemoveNamedAttribute(name=".a3d_quadtree_level")
                >> g.RemoveNamedAttribute(name=".a3d_quadtree_size")
                >> mesh
            )
            band.output.switch.integer(level_3.output) >> level
