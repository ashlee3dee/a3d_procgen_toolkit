from bpy.types import GeometryNodeTree
from nodebpy import TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from .a3d_view_transform import A3DViewTransform


class A3DInsideFrustum(CustomGeometryGroup):
    _name = "A3D_Inside Frustum"
    _color_tag = "CONVERTER"
    _tree_properties = {"description": "Tests whether a position lies inside a camera's view frustum.", "default_group_node_width": 200, "node_tool_idname": "geometry.a3d_inside_frustum"}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        source = tree.inputs.menu("Source", description="Where the camera comes from")
        camera = tree.inputs.object("Camera", description="Camera object whose frustum is tested", optional_label=True)
        position = tree.inputs.vector("Position", (0.0, 0.0, 0.0), description="Position to sample (Default Position)", hide_value=True, subtype="XYZ", default_input="POSITION")
        horizontal_padding = tree.inputs.float("Horizontal Padding", 0.0, description="Amount to extend the frustum horizontally, along the camera's X axis", min_value=0.0, max_value=10_000.0)
        _vertical_padding = tree.inputs.float("Vertical Padding", 0.0, description="Amount to extend the frustum vertically, along the camera's Y axis", min_value=0.0, max_value=10_000.0)
        in_frustum = tree.outputs.boolean("In Frustum", description="Returns true if the position is inside the frustum")

        a3d_view_transform = A3DViewTransform(Source=source, Camera=camera, Position=position)
        vector = abs(a3d_view_transform.o.clip_space_position / a3d_view_transform.o.clip_space_w)
        (
            ((vector.x <= 1.0 + horizontal_padding) & (vector.y <= 1.0 + horizontal_padding) & (vector.z <= 1.0))
            >> in_frustum
        )

        source.default_value = "Active"