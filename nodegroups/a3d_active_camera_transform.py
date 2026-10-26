from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DActiveCameraTransform(CustomGeometryGroup):
    _name = "A3D_Active Camera Transform"
    _color_tag = "INPUT"
    _tree_properties = {"description": "Returns the scene's active camera transform in world or relative space."}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        mode = tree.inputs.menu("Mode", description="Which representation of the transform to output", expanded=True, optional_label=True)
        transform = tree.outputs.matrix("Transform", description="Transformation matrix containing the location, rotation and scale of the camera")
        location = tree.outputs.vector("Location", description="Location of the active camera")
        rotation = tree.outputs.rotation("Rotation", description="Rotation of the active camera")
        scale = tree.outputs.vector("Scale", description="Scale of the active camera")

        active_camera = g.ActiveCamera()
        menu_switch = g.MenuSwitch.boolean(mode, {"Original": False, "Relative": True})
        object_info = g.ObjectInfo(object=active_camera)
        object_info_1 = g.ObjectInfo(object=active_camera, transform_space="RELATIVE")
        (
            menu_switch.o.output.switch.matrix(object_info.o.transform, object_info_1.o.transform)
            >> transform
        )
        (
            menu_switch.o.output.switch.vector(object_info.o.location, object_info_1.o.location)
            >> location
        )
        (
            menu_switch.o.output.switch.vector(object_info.o.scale, object_info_1.o.scale)
            >> scale
        )
        (
            menu_switch.o.output.switch.rotation(object_info.o.rotation, object_info_1.o.rotation)
            >> rotation
        )

        mode.default_value = "Original"