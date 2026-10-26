from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from .a3d_xpbd_solver_step import A3DXPBDSolverStep
from .a3d_volume_of_mesh import A3DVolumeOfMesh


class A3DXPBDSolverRepeat(CustomGeometryGroup):
    _name = "A3D_XPBD Solver Repeat"
    _color_tag = "GEOMETRY"
    _tree_properties = {"description": "Advances a constant-topology mesh through repeated XPBD time steps with persistent world-space velocity. Iterations counts time steps, Substeps divides each Time Step, and Solver Iterations controls compliant distance projections. Stretch Compliance replaces Stretch Stiffness. Pressure remains a separate geometric correction.", "default_group_node_width": 240}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        geometry = tree.inputs.geometry("Geometry", description="Mesh to simulate with constant topology")
        iterations = tree.inputs.integer("Iterations", 1, description="Number of complete Time Steps to advance", min_value=0)
        time_step = tree.inputs.float("Time Step", 1.0 / 30.0, description="Duration in seconds of each outer iteration", min_value=0.0)
        substeps = tree.inputs.integer("Substeps", 8, description="Actual integration steps per Time Step", min_value=1)
        solver_iterations = tree.inputs.integer("Solver Iterations", 1, description="XPBD distance projections per integration substep", min_value=0)
        fixed_points = tree.inputs.boolean("Fixed Points", False, description="Which points are fixed/immobile", hide_value=True)
        animated = tree.inputs.boolean("Animated", False, description="Are fixed points animated/updating every frame (use for rigs)")
        initial_velocity = tree.inputs.vector("Initial Velocity", (0.0, 0.0, 0.0), description="Initial point velocity in world-space distance units per second")
        inverse_mass = tree.inputs.float("Inverse Mass", 1.0, description="Point inverse mass; zero fixes a point", min_value=0.0)
        external_force = tree.inputs.vector("External Force", (0.0, 0.0, -9.8), description="World-space acceleration per second squared, independent of mass")
        damping = tree.inputs.float("Damping", 0.1, description="Fraction of velocity removed per Time Step, distributed over Substeps", min_value=0.0, max_value=1.0, subtype="FACTOR")
        stretch_compliance = tree.inputs.float("Stretch Compliance", 0.0, description="Edge field of inverse spring stiffness in m/N; zero is rigid, larger is softer", min_value=0.0)
        pretension = tree.inputs.float("Pretension", 0.0, description="Fraction removed from initial edge lengths; zero preserves the rest shape", min_value=0.0, max_value=1.0)
        with tree.inputs.panel("Pressure"):
            pressure = tree.inputs.boolean("Pressure", False, description="Apply geometric volume inflation after each substep's distance solve", is_panel_toggle=True)
            pressure_coefficient = tree.inputs.float("Pressure Coefficient", 1.0, description="Strength of the pressure force", min_value=-10_000.0, max_value=10_000.0)
        with tree.inputs.panel("Collision", description="Use Collision"):
            collision = tree.inputs.boolean("Collision", False, description="Enable collision with a mesh", is_panel_toggle=True)
            collision_substeps = tree.inputs.integer("Collision Substeps", 1, description="Surface projection passes per integration substep", min_value=0)
            collision_mesh = tree.inputs.geometry("Collision Mesh", description="Collider in the simulated object's local space, with outward-facing normals")
        geometry_1 = tree.outputs.geometry("Geometry", description="Simulated mesh in the object's local space")
        velocity_out = tree.outputs.vector("Velocity", description="Point field of final world-space velocity per second")

        with g.Frame("1. Initialize world-space rest lengths and volume"):
            transform_geometry = g.TransformGeometry(geometry=geometry, transform=g.ObjectInfo(object=g.SelfObject()).o.transform, mode="Matrix")
            edge_vertices = g.EdgeVertices()
            store_named_attribute = g.StoreNamedAttribute.edge.float(transform_geometry, name="rest_length", value=edge_vertices.o.position_1.distance(edge_vertices.o.position_2))
            rest_volume = A3DVolumeOfMesh(Mesh=transform_geometry)
            initialized = g.StoreNamedAttribute.point.float(store_named_attribute, name="rest_volume", value=rest_volume)
        with g.Frame("2. Carry geometry and velocity between time steps"):
            repeat_zone = g.RepeatZone(iterations)
            geometry_2 = repeat_zone.items.geometry("Geometry", initialized)
            velocity = repeat_zone.items.vector("Velocity", initial_velocity)
        with g.Frame("3. Update fixed roots and put collider in world space"):
            set_position = g.SetPosition(geometry=geometry_2.current, selection=fixed_points & animated, position=g.SampleIndex.point.vector(transform_geometry, g.Position(), g.Index()))
            collider_world = g.TransformGeometry(geometry=collision_mesh, transform=g.ObjectInfo(object=g.SelfObject()).o.transform, mode="Matrix")
        with g.Frame("4. Advance true substeps with compliant edge constraints"):
            step = A3DXPBDSolverStep(**{
                "Delta Time": time_step, "Geometry": set_position, "Velocity": velocity.current,
                "Substeps": substeps, "Solver Iterations": solver_iterations, "Fixed": fixed_points,
                "Inverse Mass": inverse_mass, "External Force": external_force, "Damping": damping,
                "Rest Length": g.NamedAttribute.float("rest_length").o.attribute,
                "Compliance": stretch_compliance, "Pretension": pretension, "Pressure": pressure,
                "Pressure Coefficient": pressure_coefficient, "Collision": collision,
                "Collision Substeps": collision_substeps, "Collision Mesh": collider_world,
            })
            step.o.geometry >> geometry_2.next
            step.o.velocity >> velocity.next
        with g.Frame("5. Return local geometry and world-space velocity"):
            (
                geometry_2.result
                >> g.TransformGeometry(transform=g.ObjectInfo(object=g.SelfObject()).o.transform.invert(), mode="Matrix")
                >> geometry_1
            )
            velocity.result >> velocity_out
