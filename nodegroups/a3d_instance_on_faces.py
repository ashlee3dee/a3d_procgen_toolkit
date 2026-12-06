from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from .a3d_instance_info_legacy import A3DInstanceInfoLegacy
from .a3d_quad_corners import A3DQuadCorners


class A3DInstanceOnFaces(CustomGeometryGroup):
    _name = "A3D_Instance on Faces"
    _color_tag = "GEOMETRY"
    _tree_properties = {"description": "Places instances on mesh faces.", "default_group_node_width": 220}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        mesh = tree.inputs.geometry("Mesh", description="Mesh whose faces receive instances")
        selection = tree.inputs.boolean("Selection", True, description="Faces to place instances on", hide_value=True)
        instance = tree.inputs.geometry("Instance", description="Geometry that is instanced on the faces")
        pick_instance = tree.inputs.boolean("Pick Instance", False, description="Choose instances from the \"Instance\" input at each face instead of instancing the entire geometry")
        instance_index = tree.inputs.integer("Instance Index", 0, description="Index of the instance used for each face. This is only used when Pick Instance is on. By default the face index is used", hide_value=True, default_input="ID_OR_INDEX")
        instances = tree.outputs.geometry("Instances", description="Generated instances")

        a3d_quad_corners = A3DQuadCorners()
        capture = g.CaptureAttribute.face(geometry=mesh)
        corner_a = capture.items.vector(a3d_quad_corners.o.corner_a, "Corner A")
        corner_b = capture.items.vector(a3d_quad_corners.o.corner_b, "Corner B")
        corner_c = capture.items.vector(a3d_quad_corners.o.corner_c, "Corner C")
        corner_d = capture.items.vector(a3d_quad_corners.o.corner_d, "Corner D")
        normal = capture.items.vector(g.Normal().o.normal, "Normal")
        instance_on_points = (
            capture.o.geometry
            >> g.MeshToPoints.faces()
            >> g.SetPosition(position=g.Vector(vector=(0.0, 0.0, 0.0)))
            >> g.InstanceOnPoints(selection=selection, instance=instance, pick_instance=pick_instance, instance_index=instance_index)
        )
        a3d_instance_info_legacy = A3DInstanceInfoLegacy(Instances=instance_on_points)
        capture_1 = g.CaptureAttribute.instance(geometry=instance_on_points)
        index = capture_1.items.integer(g.Index(), "Index")
        map_range = g.Position().o.position.map_range(a3d_instance_info_legacy.o.min, a3d_instance_info_legacy.o.max)
        math_1 = 1.0 - map_range.x
        math_2 = 1.0 - map_range.y
        vector_math = corner_b.output * (map_range.x * math_2) + corner_a.output * (math_1 * math_2) + (corner_c.output * (map_range.x * map_range.y) + corner_d.output * (math_1 * map_range.y))
        with g.Frame():
            math_3 = (corner_b.output - corner_a.output).length() + (corner_d.output - corner_b.output).length()
            math_4 = math_3 * 0.5
        (
            capture_1.o.geometry
            >> g.RealizeInstances(realize_to_point_domain=True)
            >> g.SetPosition(position=vector_math + normal.output * (map_range.z * math_4))
            >> g.SplitToInstances.point(group_id=index.output)
            >> instances
        )