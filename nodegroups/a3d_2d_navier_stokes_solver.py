from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from .a3d_grid_float_neighbors_2d import A3DGridFloatNeighbors2D
from .a3d_grid_vector_neighbors_2d import A3DGridVectorNeighbors2D
from .a3d_velocity_simulation import A3DVelocitySimulation


class A3D2DNavierStokesSolver(CustomGeometryGroup):
    _name = "A3D_2D Navier Stokes Solver"
    _color_tag = "GEOMETRY"
    _tree_properties = {"description": "Simulates two-dimensional fluid flow on a grid using the Navier-Stokes equations.", "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        resolution = tree.inputs.integer("Resolution", 3, description="Number of vertices in the X direction", min_value=2, max_value=1000)
        iterations = tree.inputs.integer("Iterations", 128, description="Number of pressure solve iterations per-frame. Higher values produce more realistic results.", min_value=1)
        scale = tree.inputs.float("Scale", 1.0, description="Scale of the simulation grid", min_value=-10_000.0, max_value=10_000.0)
        damping = tree.inputs.float("Damping", 0.01, description="Amount the velocity is damped each step", min_value=0.0, max_value=1.0)
        velocity = tree.inputs.vector("Velocity", (0.0, 0.0, 0.0), description="Velocity field of the fluid")
        pressure = tree.inputs.float("Pressure", 0.0, description="Pressure field of the fluid")
        density = tree.inputs.float("Density", 0.0, description="Density field of the fluid")
        color = tree.inputs.color("Color", (0.8, 0.8, 0.8, 1.0), description="Color field carried along by the fluid")
        with tree.inputs.panel("External"):
            external = tree.inputs.boolean("External", True, description="Enable interaction with an external object", structure_type="SINGLE", is_panel_toggle=True, force_non_field=True)
            external_object = tree.inputs.object("External Object", description="Object that interacts with the fluid", optional_label=True)
            external_dampening = tree.inputs.float("External Dampening", 0.0, description="How much to damp the velocity")
            external_collision_proximity = tree.inputs.float("External Collision Proximity", 0.01, description="Distance within which the external object affects the fluid", min_value=-10_000.0, max_value=10_000.0)
        geometry = tree.outputs.geometry("Geometry", description="Grid geometry with the updated simulation fields")

        with g.Frame():
            grid = g.Grid(size_x=scale, size_y=scale, vertices_x=resolution, vertices_y=resolution)
            store_named_attribute = (
                grid
                >> g.StoreNamedAttribute.point.vector_2d(name="UVMap", value=grid.o.uv_map)
                >> g.StoreNamedAttribute.point.vector_2d(name="velocity", value=velocity)
                >> g.StoreNamedAttribute.point.float(name="curl")
                >> g.StoreNamedAttribute.point.float(name="pressure", value=pressure)
                >> g.StoreNamedAttribute.point.float(name="density", value=density)
                >> g.StoreNamedAttribute.point.color(name="color", value=color)
                >> g.StoreNamedAttribute.point.float(name="divergence")
            )
        with g.Frame("curl gradient"):
            a3d_grid_float_neighbors_2d = A3DGridFloatNeighbors2D(Resolution=resolution, Value=abs(g.NamedAttribute.float("curl").o.attribute))
            separate_xyz = g.SeparateXYZ(vector=a3d_grid_float_neighbors_2d.o[6] - a3d_grid_float_neighbors_2d.o[1])
            separate_xyz_1 = g.SeparateXYZ(vector=a3d_grid_float_neighbors_2d.o[3] - a3d_grid_float_neighbors_2d.o[4])
            vector_math = (g.CombineXYZ(x=separate_xyz.o.x, y=separate_xyz_1.o.y).o.vector + (0.001, 0.001, 0.0)).normalize()
        simulation_zone = g.SimulationZone()
        geometry_1 = simulation_zone.items.geometry(store_named_attribute, "Geometry")
        with g.Frame("pressure gradient"):
            with g.Frame():
                a3d_grid_float_neighbors_2d_1 = A3DGridFloatNeighbors2D(Resolution=resolution, Value=g.NamedAttribute.float("pressure").o.attribute)
                combine_xyz = g.CombineXYZ(x=a3d_grid_float_neighbors_2d_1.o[6] - a3d_grid_float_neighbors_2d_1.o[1], y=a3d_grid_float_neighbors_2d_1.o[3] - a3d_grid_float_neighbors_2d_1.o[4])
                vector_math_1 = g.NamedAttribute.vector("velocity").o.attribute * (1.0 - damping) - combine_xyz.o.vector * 0.5
            with g.Frame():
                vector_math_2 = g.NamedAttribute.vector("curl_gradient").o.attribute * (g.NamedAttribute.float("curl").o.attribute * simulation_zone.delta_time)
        with g.Frame("compute back pos"):
            vector_math_3 = g.Position().o.position - g.NamedAttribute.vector("velocity").o.attribute * simulation_zone.delta_time
            vector_math_4 = g.VectorMath.wrap(vector_math_3 - (-0.5, -0.5, 0.0), vector_002=(1.0, 1.0, 1.0))
        capture = g.CaptureAttribute.point(geometry=geometry_1.current)
        back_pos = capture.items.vector(vector_math_4.o.vector, "Back Pos")
        with g.Frame("advect velocity"):
            sample_uv_surface = g.SampleUVSurface.vector(capture.o.geometry, g.NamedAttribute.vector("velocity").o.attribute, g.NamedAttribute.vector("UVMap").o.attribute, back_pos.output)
            store_named_attribute_1 = g.StoreNamedAttribute.point.vector_2d(capture.o.geometry, name="velocity", value=sample_uv_surface.o.value)
        with g.Frame("advect density"):
            sample_uv_surface_1 = g.SampleUVSurface.float(store_named_attribute_1, g.NamedAttribute.float("density").o.attribute, g.NamedAttribute.vector("UVMap").o.attribute, back_pos.output)
            store_named_attribute_2 = g.StoreNamedAttribute.point.float(store_named_attribute_1, name="density", value=sample_uv_surface_1.o.value)
        with g.Frame("advect density"):
            sample_uv_surface_2 = g.SampleUVSurface.color(store_named_attribute_2, g.NamedAttribute.color("color").o.attribute, g.NamedAttribute.vector("UVMap").o.attribute, back_pos.output)
            store_named_attribute_3 = g.StoreNamedAttribute.point.color(store_named_attribute_2, name="color", value=sample_uv_surface_2.o.value)
        with g.Frame("external forces"):
            with g.Frame("add velocity from object"):
                a3d_velocity_simulation = A3DVelocitySimulation(Geometry=g.ObjectInfo(object=external_object, transform_space="RELATIVE").o.geometry, Damping=external_dampening)
                compare = g.GeometryProximity(geometry=a3d_velocity_simulation).o.distance < external_collision_proximity
                sample_nearest_surface = g.SampleNearestSurface.vector(a3d_velocity_simulation, a3d_velocity_simulation.o.velocity)
                switch = compare.switch.vector((0.0, 0.0, 0.0), sample_nearest_surface.o.value)
            store_named_attribute_4 = (
                store_named_attribute_3
                >> g.StoreNamedAttribute.point.vector(selection=external, name="velocity", value=g.NamedAttribute.vector("velocity").o.attribute - switch + (0.0, 0.0, 0.0))
            )
        with g.Frame("divergence"):
            a3d_grid_vector_neighbors_2d = A3DGridVectorNeighbors2D(Resolution=resolution, Value=g.NamedAttribute.vector("velocity").o.attribute)
            math_1 = (a3d_grid_vector_neighbors_2d.o[6] - a3d_grid_vector_neighbors_2d.o[1]).x + (a3d_grid_vector_neighbors_2d.o[3] - a3d_grid_vector_neighbors_2d.o[4]).y
            store_named_attribute_5 = (
                store_named_attribute_4
                >> g.StoreNamedAttribute.point.float(name="divergence", value=math_1)
            )
        with g.Frame():
            a3d_grid_float_neighbors_2d_2 = A3DGridFloatNeighbors2D(Resolution=resolution, Value=g.NamedAttribute.float("pressure").o.attribute)
            math_2 = a3d_grid_float_neighbors_2d_2.o[1] + a3d_grid_float_neighbors_2d_2.o[6] + (a3d_grid_float_neighbors_2d_2.o[3] + a3d_grid_float_neighbors_2d_2.o[4])
            repeat_zone = g.RepeatZone(iterations)
            geometry_2 = repeat_zone.items.geometry(store_named_attribute_5 >> g.StoreNamedAttribute.point.float(name="pressure"), "Geometry")
            store_named_attribute_6 = g.StoreNamedAttribute.point.float(geometry_2.current, name="pressure", value=(math_2 - g.NamedAttribute.float("divergence").o.attribute) / 4.0)
            store_named_attribute_6 >> geometry_2.next
        with g.Frame("curl"):
            a3d_grid_vector_neighbors_2d_1 = A3DGridVectorNeighbors2D(Resolution=resolution, Value=g.NamedAttribute.vector("velocity").o.attribute)
            math_3 = (a3d_grid_vector_neighbors_2d_1.o[3] - a3d_grid_vector_neighbors_2d_1.o[4]).x - (a3d_grid_vector_neighbors_2d_1.o[6] - a3d_grid_vector_neighbors_2d_1.o[1]).y
            store_named_attribute_7 = (
                geometry_2.result
                >> g.StoreNamedAttribute.point.float(name="curl", value=math_3)
            )
        store_named_attribute_8 = (
            store_named_attribute_7
            >> g.StoreNamedAttribute.point.vector_2d(name="curl_gradient", value=vector_math)
            >> g.StoreNamedAttribute.point.vector_2d(name="velocity", value=vector_math_2 + vector_math_1)
        )
        store_named_attribute_8 >> geometry_1.next

        geometry_1.result >> geometry