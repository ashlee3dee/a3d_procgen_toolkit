from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DCameraFOV(CustomGeometryGroup):
    _name = "A3D_Camera FOV"
    _color_tag = "INPUT"
    _tree_properties = {"description": "Computes a camera's horizontal and vertical field of view.", "default_group_node_width": 200}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        use_active = tree.inputs.boolean("Use Active", False, description="Use the active scene camera")
        camera = tree.inputs.object("Camera", description="Camera object to read the field of view from", optional_label=True)
        horizontal_fov = tree.outputs.float("Horizontal FOV", description="Horizontal field of view of the camera")
        vertical_fov = tree.outputs.float("Vertical FOV", description="Vertical field of view of the camera")

        camera_info = g.CameraInfo(camera=use_active.switch.object(camera, g.ActiveCamera()))
        transform_point = (g.Vector(vector=(1.0, 1.0, 0.0)).o.vector - camera_info.o.shift * 2.0).transform(camera_info.o.projection_matrix.invert())
        transform_point.x.atan() * 2.0 >> horizontal_fov
        transform_point.y.atan() * 2.0 >> vertical_fov