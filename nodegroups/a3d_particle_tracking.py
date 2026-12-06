import math
from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DParticleTracking(CustomGeometryGroup):
    _name = "A3D_Particle Tracking"
    _color_tag = "GEOMETRY"
    _tree_properties = {"description": "Emits particles that follow varied trajectories toward a target.", "default_group_node_width": 220, "node_tool_idname": "geometry.a3d_particle_tracking", "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        geometry = tree.inputs.geometry("Geometry", description="Geometry to emit particles from")
        selection = tree.inputs.boolean("Selection", True, description="Points that emit particles", hide_value=True)
        target_position = tree.inputs.vector("Target Position", (0.0, 0.0, 0.0), description="(Required) world space point particles tend to follow", structure_type="SINGLE", default_input="POSITION", force_non_field=True)
        emission_delay_min = tree.inputs.float("Emission Delay Min", 1.0, description="Minimum time to wait before emitting a particle")
        emission_delay_max = tree.inputs.float("Emission Delay Max", 3.0, description="Maximum time to wait before emitting a particle")
        emission_velocity = tree.inputs.float("Emission Velocity", 0.25, description="Initial velocity during the launch phase, before Tracking Delay has elapsed", min_value=-10_000.0, max_value=10_000.0)
        tracking_delay = tree.inputs.float("Tracking Delay", 0.1, description="Time to wait before the particle begins to seek Target Position", min_value=-10_000.0, max_value=10_000.0)
        tracking_velocity = tree.inputs.float("Tracking Velocity", 0.75, description="Velocity during the tracking phase, after Tracking Delay has elapsed", min_value=-10_000.0, max_value=10_000.0)
        trajectory_noise_scale = tree.inputs.float("Trajectory Noise Scale", 0.5, description="Scale of noise that alters trajectory", min_value=-1000.0, max_value=1000.0)
        trajectory_noise_strength = tree.inputs.float("Trajectory Noise Strength", 0.5, description="Strength of noise that alters trajectory", min_value=-10_000.0, max_value=10_000.0)
        geometry_1 = tree.outputs.geometry("Geometry", description="Emitted particles")
        velocity = tree.outputs.vector("Velocity", description="Velocity of each particle")
        age = tree.outputs.float("Age", description="Current age of each particle")
        start_age = tree.outputs.float("Start Age", description="Age at which each particle starts")

        with g.Frame("velocity noise"):
            noise_texture = g.NoiseTexture(w=g.Index(), scale=trajectory_noise_scale, detail=0.0, roughness=0.0, noise_dimensions="4D", normalize=True)
            vector_math = g.VectorMath.multiply_add(noise_texture.o.color, (math.tau, math.tau, math.tau), (-math.pi, -math.pi, -math.pi))
            vector_math_1 = vector_math.o.vector * trajectory_noise_strength
        named_attribute = g.NamedAttribute.vector("vel")
        with g.Frame():
            named_attribute_1 = g.NamedAttribute.vector("vel")
            named_attribute_2 = g.NamedAttribute.float("age")
            named_attribute_3 = g.NamedAttribute.float("start_age")
        with g.Frame("tracking delay"):
            compare = g.NamedAttribute.float("age").o.attribute > g.NamedAttribute.float("start_age").o.attribute + tracking_delay
        with g.Frame("start delay"):
            compare_1 = g.NamedAttribute.float("age").o.attribute > g.NamedAttribute.float("start_age").o.attribute
        with g.Frame("initialize"):
            with g.Frame("Initial Velocity"):
                vector_math_2 = g.Normal(legacy_corner_normals=True).o.normal * emission_velocity
            points_to_vertices = (
                geometry
                >> g.SeparateGeometry.point(selection=selection)
                >> g.StoreNamedAttribute.point.vector(name="vel", value=vector_math_2)
                >> g.StoreNamedAttribute.point.float(name="age")
                >> g.StoreNamedAttribute.point.float(name="start_age", value=g.RandomValue.float(emission_delay_min, emission_delay_max))
                >> g.MeshToPoints()
                >> g.PointsToVertices()
            )
        with g.Frame("tracking velocity"):
            vector_math_3 = (target_position - g.Position()).normalize() * tracking_velocity
        simulation_zone = g.SimulationZone()
        missiles = simulation_zone.items.geometry(points_to_vertices, "Missiles")
        mix = g.Mix.vector(0.1, named_attribute.o.attribute, g.VectorRotate.euler(vector_math_3, rotation=vector_math_1), clamp_factor=True)
        switch = compare.switch.vector(named_attribute.o.attribute, mix.o.result_vector)
        store_named_attribute = (
            g.SetPosition(geometry=missiles.current, offset=compare_1.switch.vector((0.0, 0.0, 0.0), switch) * simulation_zone.delta_time)
            >> g.StoreNamedAttribute.point.vector(name="vel", value=switch)
            >> g.StoreNamedAttribute.point.float(name="age", value=simulation_zone.delta_time + g.NamedAttribute.float("age").o.attribute)
        )
        store_named_attribute >> missiles.next

        missiles.result >> geometry_1
        named_attribute_1 >> velocity
        named_attribute_2 >> age
        named_attribute_3 >> start_age