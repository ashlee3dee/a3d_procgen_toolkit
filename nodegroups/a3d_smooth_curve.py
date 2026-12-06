from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DSmoothCurve(CustomGeometryGroup):
    _name = "A3D_Smooth Curve"
    _color_tag = "GEOMETRY"
    _tree_properties = {"description": "Smooths curve control points through repeated resampling and averaging.", "default_group_node_width": 200}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        curve = tree.inputs.geometry("Curve", description="Curve to smooth")
        iterations = tree.inputs.integer("Iterations", 1, description="Number of smoothing iterations", min_value=0)
        mode = tree.inputs.menu("Mode", description="How to specify the amount of samples", optional_label=True)
        count = tree.inputs.integer("Count", 128, description="Number of segments to resample to", min_value=1, max_value=100000)
        length = tree.inputs.float("Length", 0.1, description="Segment length to resample to", min_value=0.01, subtype="DISTANCE")
        curve_1 = tree.outputs.geometry("Curve", description="Smoothed curve")

        repeat_zone = g.RepeatZone(iterations)
        geometry = repeat_zone.items.geometry(curve, "Geometry")
        set_position = g.SetPosition(geometry=geometry.current, selection=~g.EndpointSelection().o.selection, position=g.BlurAttribute.vector(g.Position(), repeat_zone.iteration))
        resample_curve = g.ResampleCurve(curve=set_position, mode=mode, count=count, length=length, keep_last_segment=True)
        resample_curve >> geometry.next

        geometry.result >> curve_1

        mode.default_value = "Count"