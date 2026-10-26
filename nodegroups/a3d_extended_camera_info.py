from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from .a3d_camera_fov import A3DCameraFOV


class A3DExtendedCameraInfo(CustomGeometryGroup):
    _name = "A3D_Extended Camera Info"
    _color_tag = "INPUT"
    _tree_properties = {"description": "Returns a camera's transform, projection, and viewing properties.", "default_group_node_width": 240}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        source = tree.inputs.menu("Source", description="Where the camera comes from")
        camera = tree.inputs.object("Camera", description="Camera object to read")
        with tree.outputs.panel("Object"):
            transform = tree.outputs.matrix("Transform", description="Transformation matrix containing the location, rotation and scale of the camera")
            location = tree.outputs.vector("Location", description="Location of the camera")
            rotation = tree.outputs.rotation("Rotation", description="Rotation of the camera")
            scale = tree.outputs.vector("Scale", description="Scale of the camera")
        with tree.outputs.panel("Camera"):
            projection_matrix = tree.outputs.matrix("Projection Matrix", description="Camera projection matrix")
            focal_length = tree.outputs.float("Focal Length", description="Perspective camera focal length")
            sensor = tree.outputs.vector("Sensor", description="Size of the camera sensor")
            shift = tree.outputs.vector("Shift", description="Camera shift")
            clip_start = tree.outputs.float("Clip Start", description="Camera near clipping distance")
            clip_end = tree.outputs.float("Clip End", description="Camera far clipping distance")
            focus_distance = tree.outputs.float("Focus Distance", description="Distance to the focus point for depth of field")
            is_orthographic = tree.outputs.boolean("Is Orthographic", description="Whether the camera is using orthographic projection")
            orthographic_scale = tree.outputs.float("Orthographic Scale", description="Orthographic camera scale (similar to zoom)")
        with tree.outputs.panel("Extra"):
            distance = tree.outputs.float("Distance", description="Distance from the camera to the evaluated position")
            direction = tree.outputs.vector("Direction", description="Direction from the camera to the evaluated position")
            horizontal_fov = tree.outputs.float("Horizontal FOV", description="Horizontal field of view of the camera")
            vertical_fov = tree.outputs.float("Vertical FOV", description="Vertical field of view of the camera")

        menu_switch = g.MenuSwitch.object(source, {"Active": g.ActiveCamera(), "Object": camera})
        a3d_camera_fov = A3DCameraFOV(Camera=menu_switch.o.output)
        camera_info = g.CameraInfo(camera=menu_switch.o.output)
        object_info = g.ObjectInfo(object=menu_switch.o.output, transform_space="RELATIVE")
        position = g.Position()
        object_info.o.location.distance(position) >> distance
        (object_info.o.location - position).normalize() >> direction

        object_info >> transform
        object_info.o.location >> location
        object_info.o.rotation >> rotation
        object_info.o.scale >> scale
        camera_info >> projection_matrix
        camera_info.o.focal_length >> focal_length
        camera_info.o.sensor >> sensor
        camera_info.o.shift >> shift
        camera_info.o.clip_start >> clip_start
        camera_info.o.clip_end >> clip_end
        camera_info.o.focus_distance >> focus_distance
        camera_info.o.is_orthographic >> is_orthographic
        camera_info.o.orthographic_scale >> orthographic_scale
        a3d_camera_fov >> horizontal_fov
        a3d_camera_fov.o.vertical_fov >> vertical_fov

        source.default_value = "Active"