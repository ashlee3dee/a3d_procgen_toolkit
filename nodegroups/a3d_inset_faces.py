import math
from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from .a3d_angle_between_vectors import A3DAngleBetweenVectors


class A3DInsetFaces(CustomGeometryGroup):
    _name = "A3D_Inset Faces"
    _color_tag = "GEOMETRY"
    _tree_properties = {"description": "Insets mesh faces individually or as connected regions.", "node_tool_idname": "geometry.bb_inset", "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        mesh = tree.inputs.geometry("Mesh", description="Mesh to inset faces on")
        selection = tree.inputs.boolean("Selection", True, description="Faces to inset", hide_value=True)
        individual = tree.inputs.boolean("Individual", False, description="Inset each face separately")
        thickness = tree.inputs.float("Thickness", 0.0, description="Amount to inset by", min_value=0.0, subtype="DISTANCE")
        depth = tree.inputs.float("Depth", 0.0, description="Offset of the inset faces along their normal", subtype="DISTANCE")
        even_distance = tree.inputs.boolean("Even Distance", True, description="Keep the inset distance even around corners")
        even_depth = tree.inputs.boolean("Even Depth", True, description="Keep the depth even across angled faces")
        mesh_1 = tree.outputs.geometry("Mesh", description="Mesh with the faces inset")
        inner = tree.outputs.boolean("Inner", description="Faces created by the inset")
        outer = tree.outputs.boolean("Outer", description="Faces surrounding the inset faces")

        separate_geometry = g.SeparateGeometry.face(mesh, selection)
        with g.Frame():
            attribute_statistic = g.AttributeStatistic.point.float(separate_geometry.o.selection, attribute=g.Position().o.position.y)
            combine_xyz = g.CombineXYZ(y=g.MeshIsland().o.island_index * attribute_statistic.o.range * (thickness * 10.0))
        set_position = g.SetPosition(geometry=separate_geometry.o.selection, offset=combine_xyz)
        with g.Frame():
            edge_vertices = g.EdgeVertices()
            extrude_mesh = g.ExtrudeMesh(mesh=set_position, offset_scale=0.0)
            delete_geometry = (
                extrude_mesh
                >> g.DeleteGeometry.only_edges_faces(selection=(g.EdgeNeighbors() > 1) & g.BooleanMath.nor(extrude_mesh.o.top), domain="EDGE")
            )
            vector_math = g.Normal(legacy_corner_normals=True).o.normal.cross((edge_vertices.o.position_1 - edge_vertices.o.position_2).normalize())
            capture = g.CaptureAttribute.edge(geometry=delete_geometry)
            value = capture.items.vector("Value", vector_math)
            delete_geometry_1 = (
                capture.o.geometry
                >> g.DeleteGeometry.edge(selection=g.Compare.integer.equal(g.EdgeNeighbors(), 0))
                >> g.MergeByDistance()
                >> g.DeleteGeometry.only_edges_faces(selection=g.EdgeNeighbors() > 1, domain="EDGE")
            )
            sample_index = g.SampleIndex.point.vector(delete_geometry_1, value.output.normalize(), g.SampleNearest.point(delete_geometry_1))
        extrude_mesh_1 = g.ExtrudeMesh(mesh=set_position, offset_scale=0.0, individual=False)
        with g.Frame():
            with g.Frame():
                sample_index_1 = g.SampleIndex.point.float(g.ExtrudeMesh(mesh=set_position), (g.EdgeAngle().o.signed_angle * 3.0 - math.pi) / 2.0, g.Index(), clamp=True)
                math_1 = sample_index_1.o.value.cos()
            with g.Frame():
                edge_vertices_1 = g.EdgeVertices()
                vector_math_1 = (edge_vertices_1.o.position_1 - edge_vertices_1.o.position_2).normalize()
            capture_1 = g.CaptureAttribute.face(geometry=set_position)
            value_1 = capture_1.items.vector("Value", g.Normal(legacy_corner_normals=True).o.normal)
            extrude_mesh_2 = capture_1.o.geometry >> g.ExtrudeMesh(offset_scale=0.0)
            math_2 = thickness / math_1
            individual.switch.boolean(extrude_mesh_1.o.top, extrude_mesh_2.o.top) >> inner
            individual.switch.boolean(extrude_mesh_1.o.side, extrude_mesh_2.o.side) >> outer
            capture_2 = g.CaptureAttribute.edge(geometry=extrude_mesh_2)
            value_2 = capture_2.items.vector("Value", vector_math_1)
            with g.Frame():
                with g.Frame():
                    math_3 = even_distance.switch.float(thickness, math_2) * -1.0
                with g.Frame():
                    vector_math_2 = value_1.output.cross(value_2.output).normalize()
                vector_math_3 = vector_math_2 * math_3
            set_position_1 = (
                capture_2.o.geometry
                >> g.SetPosition(selection=extrude_mesh_2.o.top, offset=vector_math_3)
                >> g.SetPosition(selection=extrude_mesh_2.o.top, offset=value_1.output * depth)
            )
        with g.Frame():
            index = g.Index()
            position = g.Position()
            curve_to_mesh = (
                g.SeparateGeometry.edge(extrude_mesh_1, g.Compare.integer.equal(g.EdgeNeighbors(), 1))
                >> g.MeshToCurve()
                >> g.CurveToMesh()
            )
            sample_index_2 = g.SampleIndex.point.integer(curve_to_mesh, g.MeshIsland().o.island_index, g.Index(), clamp=True)
            accumulate_field = g.AccumulateField.point.integer(group_index=sample_index_2)
            math_4 = g.Math.subtract(index, accumulate_field.o.leading)
            math_5 = g.Math.truncated_modulo(accumulate_field.o.trailing + 1.0, accumulate_field.o.total)
            sample_index_3 = g.SampleIndex.point.integer(curve_to_mesh, g.Math.subtract(index, accumulate_field.o.leading).o.value + accumulate_field.o.total, math_4, clamp=True)
            evaluate_at_index = position.o.position.point.at((math_4 > 0.0).switch.float(math_5, math_5.o.value + (sample_index_3.o.value + 1.0)))
            sample_index_4 = g.SampleIndex.point.vector(curve_to_mesh, position.o.position - evaluate_at_index, g.SampleNearest.point(curve_to_mesh))
        with g.Frame():
            math_6 = A3DAngleBetweenVectors(**{"Vector A": sample_index_4, "Vector B": sample_index}).o.radians.sin()
            math_7 = thickness / math_6
        capture_3 = g.CaptureAttribute.point(geometry=extrude_mesh_1)
        value_3 = capture_3.items.float("Value", math_7)
        with g.Frame():
            set_position_2 = (
                capture_3.o.geometry
                >> g.SetPosition(selection=extrude_mesh_1.o.top, offset=sample_index.o.value * (even_distance.switch.float(thickness, value_3.output) * -1.0))
            )
            capture_4 = g.CaptureAttribute.face(geometry=set_position_2)
            value_4 = capture_4.items.vector("Value", g.Normal(legacy_corner_normals=True).o.normal)
        capture_5 = g.CaptureAttribute.edge(geometry=capture_4.o.geometry)
        value_5 = capture_5.items.vector("Value", value_4.output)
        with g.Frame():
            switch = even_depth.switch.float(depth, depth * 2.0 / (value_5.output.distance() * g.EdgeNeighbors()))
            vector_math_4 = value_4.output.normalize() * switch
        set_position_3 = (
            capture_5.o.geometry
            >> g.SetPosition(selection=extrude_mesh_1.o.top, offset=vector_math_4)
        )
        set_position_4 = (
            individual.switch.geometry(set_position_3, set_position_1)
            >> g.SetPosition(offset=combine_xyz.o.vector * -1.0)
        )
        (
            g.JoinGeometry(geometry=(separate_geometry.o.inverted, set_position_4))
            >> g.MergeByDistance()
            >> mesh_1
        )