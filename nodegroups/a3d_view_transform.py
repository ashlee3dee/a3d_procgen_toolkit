from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from .a3d_active_camera_transform import A3DActiveCameraTransform


class A3DViewTransform(CustomGeometryGroup):
    _name = "A3D_View Transform"
    _color_tag = "INPUT"
    _tree_properties = {"description": "Transforms a position into camera view, clip, and normalized device coordinates.", "default_group_node_width": 220}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        source = tree.inputs.menu("Source", description="Where the camera comes from")
        camera = tree.inputs.object("Camera", description="Camera object to transform through", optional_label=True)
        position = tree.inputs.vector("Position", (0.0, 0.0, 0.0), description="Position to transform", subtype="XYZ", default_input="POSITION")
        view_space_position = tree.outputs.vector("View Space Position", description="Position transformed to view space", subtype="XYZ")
        clip_space_position = tree.outputs.vector("Clip Space Position", description="Position transformed to clip space", subtype="XYZ")
        clip_space_w = tree.outputs.float("Clip Space W", description="Depth of transformed point in clip space")
        ndc_position = tree.outputs.vector("NDC Position", description="Position transformed to normalized device coordinates")

        with g.Frame("Object->View"):
            menu_switch = g.MenuSwitch.matrix(source, {"Active": A3DActiveCameraTransform(Mode="Relative").o.transform, "Object": g.ObjectInfo(object=camera, transform_space="RELATIVE").o.transform})
            multiply_matrices = g.MultiplyMatrices(matrix=g.ObjectInfo(object=g.SelfObject(), transform_space="RELATIVE").o.transform, matrix_001=menu_switch.o.output.invert())
            transform_point = position.transform(multiply_matrices)
        with g.Frame("View->Clip"):
            transform_point_1 = transform_point.transform(g.CameraInfo(camera=g.ActiveCamera()).o.projection_matrix)
        with g.Frame("Clip->NDC"):
            math_1 = transform_point.z * -1.0
            combine_xyz = g.CombineXYZ(x=transform_point_1.x / math_1, y=transform_point_1.y / math_1, z=transform_point_1.z / math_1)

        transform_point >> view_space_position
        transform_point_1 >> clip_space_position
        transform_point.z >> clip_space_w
        combine_xyz >> ndc_position

        source.default_value = "Active"