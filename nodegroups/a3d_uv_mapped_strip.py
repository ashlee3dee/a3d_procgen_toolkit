from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DUVMappedStrip(CustomGeometryGroup):
    _name = "A3D_UV Mapped Strip"
    _color_tag = "GEOMETRY"
    _tree_properties = {"description": "Sweeps a profile along a curve to create a UV-mapped strip.", "default_group_node_width": 220}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        curve = tree.inputs.geometry("Curve", description="Curve the strip follows")
        profile_curve = tree.inputs.geometry("Profile Curve", description="Cross-section of the strip")
        scale = tree.inputs.float("Scale", 1.0, description="Scale of the profile at each point", min_value=0.0)
        tilt = tree.inputs.float("Tilt", 0.0, description="Rotation of the profile around the curve", subtype="ANGLE")
        uv_map = tree.inputs.string("UV Map", "UVMap", description="Name of the UV map to store")
        uv_method = tree.inputs.menu("UV Method", description="How UV coordinates are generated", optional_label=True)
        swap_uv_channels = tree.inputs.boolean("Swap UV Channels", False, description="Swap the U and V channels")
        align_to_active_camera = tree.inputs.boolean("Align To Active Camera", False, description="Turn the strip to face the active camera")
        fill_caps = tree.inputs.boolean("Fill Caps", False, description="If the profile spline is cyclic, fill the ends of the generated mesh with N-gons")
        mesh = tree.outputs.geometry("Mesh", description="Generated strip mesh")
        uvmap = tree.outputs.vector("UVMap", description="Generated UV coordinates", attribute_domain="CORNER")

        spline_parameter = g.SplineParameter()
        capture = g.CaptureAttribute.point(geometry=profile_curve)
        factor = capture.items.float("Factor", spline_parameter.o.factor)
        length = capture.items.float("Length", spline_parameter.o.length)
        vector_math = g.ObjectInfo(object=g.ActiveCamera(), transform_space="RELATIVE").o.location - g.Position()
        set_curve_tilt = (
            curve
            >> g.SetCurveNormal(selection=align_to_active_camera, normal=vector_math.normalize(), mode="Free")
            >> g.SetCurveTilt(tilt=tilt)
        )
        capture_1 = g.CaptureAttribute.point(geometry=set_curve_tilt)
        factor_1 = capture_1.items.float("Factor", spline_parameter.o.factor)
        length_1 = capture_1.items.float("Length", spline_parameter.o.length)
        switch = swap_uv_channels.switch.vector(g.CombineXYZ(x=factor.output, y=factor_1.output), g.CombineXYZ(x=factor_1.output, y=factor.output))
        switch_1 = swap_uv_channels.switch.vector(g.CombineXYZ(x=length.output, y=length_1.output), g.CombineXYZ(x=length_1.output, y=factor.output))
        menu_switch = g.MenuSwitch.vector(uv_method, {"Factor": switch, "Length": switch_1})
        (
            capture_1.o.geometry
            >> g.CurveToMesh(profile_curve=capture.o.geometry, scale=scale, fill_caps=fill_caps)
            >> g.StoreNamedAttribute.corner.vector_2d(name=uv_map, value=menu_switch.o.output)
            >> mesh
        )

        menu_switch >> uvmap

        uv_method.default_value = "Factor"