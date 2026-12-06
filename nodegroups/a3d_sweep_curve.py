from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DSweepCurve(CustomGeometryGroup):
    _name = "A3D_Sweep Curve"
    _color_tag = "GEOMETRY"
    _tree_properties = {"description": "Sweeps a changing profile along a curve to create a lofted mesh.", "default_group_node_width": 200}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        curve = tree.inputs.geometry("Curve", description="Path curve to sweep along")
        sweep_resolution = tree.inputs.integer("Sweep Resolution", 32, description="Number of samples along the path")
        start_profile = tree.inputs.geometry("Start Profile", description="Profile curve at the start of the path")
        end_profile = tree.inputs.geometry("End Profile", description="Profile curve at the end of the path")
        profile_resolution = tree.inputs.integer("Profile Resolution", 32, description="Number of points on the profile", min_value=1, max_value=100000)
        mesh = tree.outputs.geometry("Mesh", description="Swept mesh")

        index = g.Index()
        position = g.Position()
        repeat_zone = g.RepeatZone(sweep_resolution + 1)
        geometry = repeat_zone.items.geometry(g.CurveToMesh(curve=g.CurveCircle(resolution=profile_resolution, radius=0.1)), "Geometry")
        selection = repeat_zone.items.boolean(True, "Selection")
        math_1 = g.Math.divide(repeat_zone.iteration, sweep_resolution)
        sample_curve = g.SampleCurve(curves=curve, factor=math_1)
        sample_index = (
            start_profile
            >> g.ResampleCurve(count=profile_resolution, keep_last_segment=True)
            >> g.CurveToMesh()
            >> g.SampleIndex.point.vector(value=position, index=index)
        )
        sample_index_1 = (
            end_profile
            >> g.ResampleCurve(count=profile_resolution, keep_last_segment=True)
            >> g.SampleIndex.point.vector(value=position, index=index)
        )
        sample_index_2 = g.SampleIndex.point.vector(g.MeshLine(count=profile_resolution, offset=(0.0, 0.0, 0.0)), g.Mix.vector(math_1, sample_index, sample_index_1, clamp_factor=True).o.result_vector, g.Index().o.index.modulo(profile_resolution))
        vector_math = sample_curve.o.normal * sample_index_2.o.value.x + sample_curve.o.tangent.cross(sample_curve.o.normal) * sample_index_2.o.value.y
        set_position = g.SetPosition(geometry=geometry.current, selection=selection.current, position=vector_math + sample_curve.o.position)
        extrude_mesh = g.ExtrudeMesh.edges(set_position, selection.current, offset_scale=0.0)
        extrude_mesh >> geometry.next
        extrude_mesh.o.top >> selection.next

        geometry.result >> mesh