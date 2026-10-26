from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DInsideFrustumLegacy(CustomGeometryGroup):
    _name = "A3D_Inside Frustum (Legacy)"
    _color_tag = "CONVERTER"
    _tree_properties = {"description": "Tests camera-frustum containment from explicit field-of-view and render dimensions."}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        use_active_camera = tree.inputs.boolean("Use Active Camera", True, description="Use the active scene camera")
        culling_camera = tree.inputs.object("Culling Camera", description="Camera object to test against", optional_label=True)
        horizontal_resolution = tree.inputs.integer("Horizontal Resolution", 0, description="Horizontal render resolution")
        vertical_resolution = tree.inputs.integer("Vertical Resolution", 0, description="Vertical render resolution")
        horizontal_padding = tree.inputs.float("Horizontal Padding", 0.0, description="Amount to extend the frustum horizontally", min_value=-10_000.0, max_value=10_000.0)
        vertical_padding = tree.inputs.float("Vertical Padding", 0.0, description="Amount to extend the frustum vertically", min_value=-10_000.0, max_value=10_000.0)
        camera_fov = tree.inputs.float("Camera FOV", 0.0, description="Field of view of the camera", subtype="ANGLE")
        position = tree.inputs.vector("Position", (0.0, 0.0, 0.0), description="Position to test", min_value=-10_000.0, max_value=10_000.0, default_input="POSITION")
        inside_frustum = tree.outputs.boolean("Inside Frustum", description="True if the position is inside the frustum")

        with g.Frame():
            math_1 = ((camera_fov * 0.5).tan() / g.Math.divide(horizontal_resolution, vertical_resolution)).atan()
            math_2 = math_1 * 2.0
        switch = use_active_camera.switch.object(culling_camera, g.ActiveCamera())
        with g.Frame():
            vector_math = g.ObjectInfo(object=switch, transform_space="RELATIVE").o.location - position
        with g.Frame():
            object_info = g.ObjectInfo(object=switch, as_instance=True, transform_space="RELATIVE")
        with g.Frame():
            with g.Frame():
                vector_math_1 = g.Vector(vector=(1.0, 0.0, 0.0)).o.vector.rotate(object_info.o.rotation).dot(vector_math)
            with g.Frame():
                vector_math_2 = g.Vector(vector=(0.0, 1.0, 0.0)).o.vector.rotate(object_info.o.rotation).dot(vector_math)
            with g.Frame():
                vector_math_3 = g.Vector(vector=(0.0, 0.0, 1.0)).o.vector.rotate(object_info.o.rotation).dot(vector_math)
        math_3 = abs(vector_math_1)
        with g.Frame():
            compare = math_3 >= vector_math_3 * (camera_fov * 0.5).tan() * (1.0 + horizontal_padding)
        math_4 = abs(vector_math_2)
        with g.Frame():
            compare_1 = math_4 >= vector_math_3 * (math_2 * 0.5).tan() * (1.0 + vertical_padding)
        ~(compare | compare_1) >> inside_frustum