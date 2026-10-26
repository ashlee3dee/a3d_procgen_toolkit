from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DNoodle(CustomGeometryGroup):
    _name = "A3D_Noodle"
    _color_tag = "GEOMETRY"
    _tree_properties = {"description": "Generates a tube mesh along a curve.", "default_group_node_width": 160, "node_tool_idname": "geometry.a3d_noodle", "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        curve = tree.inputs.geometry("Curve", description="Curve to generate the tube along")
        scale = tree.inputs.float("Scale", 1.0, description="Radius of the tube", min_value=0.0, subtype="DISTANCE")
        profile_resolution = tree.inputs.integer("Profile Resolution", 32, description="Number of points around the tube profile", min_value=3)
        cap_resolution = tree.inputs.integer("Cap Resolution", 16, description="Number of segments in each end cap", min_value=2)
        mesh = tree.outputs.geometry("Mesh", description="Generated tube mesh")

        named_attribute = g.NamedAttribute.float("radius")
        named_attribute_1 = g.NamedAttribute.float("radius")
        with g.Frame("Cap"):
            uv_sphere = g.UVSphere(segments=profile_resolution, rings=cap_resolution)
            separate_geometry = (
                uv_sphere
                >> g.SetShadeSmooth.face()
                >> g.StoreNamedAttribute.corner.vector(name="uv_map", value=uv_sphere.o.uv_map)
                >> g.SeparateGeometry.face(selection=g.Math.less_than(g.Normal(legacy_corner_normals=True).o.normal.z, 0.0001))
            )
        curve_to_mesh = g.CurveToMesh(curve=curve, profile_curve=g.CurveCircle(resolution=profile_resolution), scale=named_attribute.o.exists.switch.float(scale, named_attribute.o.attribute))
        capture = g.CaptureAttribute.point(geometry=curve)
        start = capture.items.boolean("Start", g.EndpointSelection(end_size=0))
        end = capture.items.boolean("End", g.EndpointSelection(start_size=0))
        radius = capture.items.float("Radius", named_attribute_1.o.exists.switch.float(scale, named_attribute_1.o.attribute))
        curve_to_points = capture.o.geometry >> g.CurveToPoints(count=2)
        with g.Frame():
            align_rotation_to_vector = g.AlignRotationToVector(rotation=curve_to_points.o.rotation, vector=curve_to_points.o.tangent, pivot_axis="X")
            instance_on_points = g.InstanceOnPoints(points=curve_to_points, selection=start.output, instance=separate_geometry.o.selection, rotation=align_rotation_to_vector, scale=radius.output)
        with g.Frame():
            align_rotation_to_vector_1 = g.AlignRotationToVector(rotation=curve_to_points.o.rotation, vector=curve_to_points.o.tangent * -1.0, pivot_axis="X")
            instance_on_points_1 = g.InstanceOnPoints(points=curve_to_points, selection=end.output, instance=separate_geometry.o.selection, rotation=align_rotation_to_vector_1, scale=radius.output)
        realize_instances = g.RealizeInstances(geometry=g.JoinGeometry(geometry=(instance_on_points, instance_on_points_1)), realize_to_point_domain=True)
        (
            g.JoinGeometry(geometry=(curve_to_mesh, realize_instances))
            >> g.MergeByDistance()
            >> mesh
        )