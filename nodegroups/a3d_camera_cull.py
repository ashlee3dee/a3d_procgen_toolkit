from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from .a3d_active_camera_transform import A3DActiveCameraTransform
from .a3d_inside_frustum import A3DInsideFrustum


class A3DCameraCull(CustomGeometryGroup):
    _name = "A3D_Camera Cull"
    _color_tag = "GEOMETRY"
    _tree_properties = {"description": "Removes geometry outside a camera's viewing region.", "default_group_node_width": 180, "node_tool_idname": "geometry.a3d_camera_cull", "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        geometry = tree.inputs.geometry("Geometry", description="Geometry to cull")
        source = tree.inputs.menu("Source", description="Where the camera comes from", structure_type="SINGLE", force_non_field=True)
        camera = tree.inputs.object("Camera", description="Camera object to cull against", optional_label=True)
        domain = tree.inputs.menu("Domain", description="Which type of element to Cull", structure_type="SINGLE", force_non_field=True)
        padding = tree.inputs.float("Padding", 0.0, description="Extend bounds of frustum beyond edge of screen", min_value=0.0, max_value=10_000.0)
        min_distance = tree.inputs.float("Min Distance", 0.0, description="Minimum distance after which to begin culling", min_value=-10_000.0, max_value=10_000.0)
        geometry_1 = tree.outputs.geometry("Geometry", description="Geometry with out-of-view elements removed")

        menu_switch = g.MenuSwitch.vector(source, {"Active": A3DActiveCameraTransform(Mode="Relative").o.location, "Object": g.ObjectInfo(object=camera, transform_space="RELATIVE").o.location})
        switch = menu_switch.o.object.switch.boolean(A3DInsideFrustum(**{"Horizontal Padding": padding}), A3DInsideFrustum(Source="Object", Camera=camera, **{"Horizontal Padding": padding}))
        boolean_math = ~switch & (menu_switch.o.output.distance(g.Position()) > min_distance)
        (
            g.IndexSwitch.geometry(g.MenuSwitch.integer(domain, {"Point": 0, "Edge": 1, "Face": 2, "Instance": 3}).o.output, (g.DeleteGeometry.point(geometry, boolean_math), g.DeleteGeometry.edge(geometry, boolean_math), g.DeleteGeometry.face(geometry, boolean_math), g.DeleteGeometry.instance(geometry, boolean_math)))
            >> geometry_1
        )

        source.default_value = "Active"
        domain.default_value = "Point"