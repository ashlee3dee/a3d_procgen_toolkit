from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DGeometryMotionPath(CustomGeometryGroup):
    _name = "A3D_Geometry Motion Path"
    _color_tag = "GEOMETRY"
    _tree_properties = {"description": "Traces animated points into trailing motion paths.", "node_tool_idname": "geometry.a3d_geometry_motion_path", "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        points = tree.inputs.geometry("Points", description="Animated points to trace")
        selection = tree.inputs.boolean("Selection", True, description="Points to include", hide_value=True)
        substeps = tree.inputs.integer("Substeps", 4, description="Quality of inbetween motion estimation", min_value=1)
        max_trail_age = tree.inputs.float("Max Trail Age", 0.1, description="Maximum age of the trail before it is removed", min_value=0.0, max_value=10_000.0)
        geometry = tree.outputs.geometry("Geometry", description="Generated motion path geometry")

        _named_attribute = g.NamedAttribute.float()
        simulation_zone = g.SimulationZone()
        geometry_1 = simulation_zone.items.geometry(points, "Geometry")
        top = simulation_zone.items.boolean(selection, "Top")
        location = simulation_zone.items.vector(g.Position(), "Location")
        velocity = simulation_zone.items.vector(name="Velocity")
        original_index = simulation_zone.items.integer(g.Index(), "Original Index")
        age = simulation_zone.items.float(name="Age")
        math_1 = simulation_zone.delta_time + age.current
        repeat_zone = g.RepeatZone(substeps)
        geometry_2 = repeat_zone.items.geometry(geometry_1.current, "Geometry")
        top_1 = repeat_zone.items.boolean(top.current, "Top")
        sample_index = g.SampleIndex.point.vector(points, g.Position(), original_index.current)
        vector_math = sample_index.o.value - location.current
        mix = g.Mix.vector(g.Math.divide(repeat_zone.iteration, substeps, use_clamp=True), velocity.current, vector_math, clamp_factor=True)
        extrude_mesh = g.ExtrudeMesh.vertices(geometry_2.current, top_1.current, mix.o.result_vector, g.Math.divide(1.0, substeps, use_clamp=True))
        extrude_mesh >> geometry_2.next
        extrude_mesh.o.top >> top_1.next
        (
            geometry_2.result
            >> g.DeleteGeometry.point(selection=math_1 > max_trail_age)
            >> geometry_1.next
        )
        top_1.result >> top.next
        sample_index >> location.next
        vector_math >> velocity.next
        original_index.current >> original_index.next
        top_1.result.switch.float(math_1) >> age.next
        (
            geometry_1.result
            >> g.ExtrudeMesh.vertices(selection=top.result, offset=velocity.result, offset_scale=0.5)
            >> geometry
        )