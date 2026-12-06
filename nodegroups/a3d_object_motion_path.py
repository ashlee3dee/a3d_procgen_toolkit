from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DObjectMotionPath(CustomGeometryGroup):
    _name = "A3D_Object Motion Path"
    _color_tag = "GEOMETRY"
    _tree_properties = {"description": "Traces an object's movement into a trailing motion path.", "default_group_node_width": 220, "node_tool_idname": "geometry.a3d_object_motion_path", "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        object = tree.inputs.object("Object", description="Object to trace")
        substeps = tree.inputs.integer("Substeps", 4, description="Quality of inbetween motion estimation", min_value=1)
        max_trail_age = tree.inputs.float("Max Trail Age", 0.1, description="Maximum age of the trail before it is removed", min_value=0.0, max_value=10_000.0)
        geometry = tree.outputs.geometry("Geometry", description="Generated motion path geometry")

        object_info = g.ObjectInfo(object=object, transform_space="RELATIVE")
        object_info_1 = g.ObjectInfo(object=object, transform_space="RELATIVE")
        simulation_zone = g.SimulationZone()
        geometry_1 = simulation_zone.items.geometry(g.PointsToVertices(points=g.Points(position=object_info_1.o.location)), "Geometry")
        top = simulation_zone.items.boolean(True, "Top")
        location = simulation_zone.items.vector(object_info_1.o.location, "Location")
        velocity = simulation_zone.items.vector(name="Velocity")
        age = simulation_zone.items.float(name="Age")
        math_1 = age.current + simulation_zone.delta_time
        repeat_zone = g.RepeatZone(substeps)
        geometry_2 = repeat_zone.items.geometry(geometry_1.current, "Geometry")
        top_1 = repeat_zone.items.boolean(top.current, "Top")
        vector_math = object_info.o.location - location.current
        mix = g.Mix.vector(g.Math.divide(repeat_zone.iteration, substeps, use_clamp=True), velocity.current, vector_math, clamp_factor=True)
        extrude_mesh = g.ExtrudeMesh.vertices(geometry_2.current, top_1.current, mix.o.result_vector, 1.0 / substeps)
        extrude_mesh >> geometry_2.next
        extrude_mesh.o.top >> top_1.next
        (
            geometry_2.result
            >> g.DeleteGeometry.point(selection=math_1 > max_trail_age)
            >> geometry_1.next
        )
        top_1.result >> top.next
        object_info.o.location >> location.next
        vector_math >> velocity.next
        top_1.result.switch.float(math_1) >> age.next
        (
            geometry_1.result
            >> g.ExtrudeMesh.vertices(selection=top.result, offset=velocity.result, offset_scale=0.5)
            >> geometry
        )