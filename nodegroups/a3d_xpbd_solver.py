from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from .a3d_volume_of_mesh import A3DVolumeOfMesh
from .a3d_xpbd_solver_step import A3DXPBDSolverStep


class A3DXPBDSolver(CustomGeometryGroup):
    _name = "A3D_XPBD Solver"
    _color_tag = "GEOMETRY"
    _tree_properties = {"description": "Simulates a constant-topology mesh in world space using compliant XPBD distance constraints, true time substeps and persistent velocity. Stretch Compliance replaces Stretch Stiffness; Substeps now divides frame time, while Solver Iterations controls projections. Previous collider geometry is retained automatically and interpolated across substeps when topology and point order are stable. Closure signatures use Geometry, Velocity and Delta Time. Pressure and contact friction remain geometric corrections, not compliant volume or Coulomb constraints.", "default_group_node_width": 240, "node_tool_idname": "geometry.a3d_pbd_solver", "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        geometry = tree.inputs.geometry("Geometry", description="Geometry to simulate")
        substeps = tree.inputs.integer("Substeps", 8, description="Actual integration steps per frame; each uses frame Delta Time divided by Substeps", min_value=1)
        solver_iterations = tree.inputs.integer("Solver Iterations", 1, description="XPBD distance projections per integration substep", min_value=0)
        fixed_points = tree.inputs.boolean("Fixed Points", False, description="Which points are fixed/immobile", hide_value=True)
        animated = tree.inputs.boolean("Animated", False, description="Are fixed points animated/updating every frame (use for rigs)")
        initial_velocity = tree.inputs.vector("Initial Velocity", (0.0, 0.0, 0.0), description="Initial point velocity in world-space distance units per second")
        inverse_mass = tree.inputs.float("Inverse Mass", 1.0, description="Point inverse mass for distance constraints; zero makes a point immobile", min_value=0.0)
        external_force = tree.inputs.vector("External Force", (0.0, 0.0, -9.8), description="World-space acceleration per second squared, independent of mass")
        damping = tree.inputs.float("Damping", 0.1, description="Fraction of velocity removed per frame, distributed over Substeps", min_value=0.0, max_value=1.0, subtype="FACTOR")
        stretch_compliance = tree.inputs.float("Stretch Compliance", 0.0, description="Edge field of inverse spring stiffness in m/N; zero is rigid, larger is softer", min_value=0.0)
        pretension = tree.inputs.float("Pretension", 0.0, description="Fraction removed from initial edge lengths; zero preserves the rest shape", min_value=0.0, max_value=1.0)
        pre_solve_closure = tree.inputs.closure("Pre Solve Closure", description="Before each frame: Geometry and Velocity in world space, Delta Time in seconds; keep point order and topology unchanged")
        post_solve_closure = tree.inputs.closure("Post Solve Closure", description="After each frame: Geometry and Velocity in world space, Delta Time in seconds; return Velocity when changing motion")
        with tree.inputs.panel("Pressure"):
            pressure = tree.inputs.boolean("Pressure", False, description="Enable pressure forces", is_panel_toggle=True)
            pressure_coefficient = tree.inputs.float("Pressure Coefficient", 1.0, description="Strength of the pressure force", min_value=-10_000.0, max_value=10_000.0)
        with tree.inputs.panel("Friction"):
            friction = tree.inputs.boolean("Friction", False, description="Enable friction", is_panel_toggle=True)
            friction_coefficient = tree.inputs.float("Friction Coefficient", 0.5, description="Tangential contact damping fraction per frame, distributed over integration substeps", min_value=0.0, max_value=1.0)
        with tree.inputs.panel("Collision", description="Use Collision"):
            collision = tree.inputs.boolean("Collision", False, description="Enable collision", is_panel_toggle=True)
            collision_substeps = tree.inputs.integer("Collision Substeps", 1, description="Surface projection passes per integration substep", min_value=0)
            collision_use_object = tree.inputs.boolean("Collision Use Object", False, description="Collide with an object instead of a mesh")
            collision_object = tree.inputs.object("Collision Object", description="Object to collide with", optional_label=True)
            collision_mesh = tree.inputs.geometry("Collision Mesh", description="Collider mesh in the simulated object's local space, with outward-facing normals")
        geometry_1 = tree.outputs.geometry("Geometry", description="Simulated Geometry")
        velocity_out = tree.outputs.vector("Velocity", description="Point field of simulated world-space velocity per second")

        with g.Frame("1. Initialize world-space rest lengths and volume"):
            transform_geometry = g.TransformGeometry(geometry=geometry, transform=g.ObjectInfo(object=g.SelfObject()).o.transform, mode="Matrix")
            a3d_volume_of_mesh = A3DVolumeOfMesh(Mesh=transform_geometry)
            edge_vertices = g.EdgeVertices()
            store_named_attribute = g.StoreNamedAttribute.edge.float(transform_geometry, name="rest_length", value=edge_vertices.o.position_1.distance(edge_vertices.o.position_2))
            store_named_attribute_1 = g.StoreNamedAttribute.point.float(store_named_attribute, name="rest_volume", value=a3d_volume_of_mesh)
        with g.Frame("2. Put collider and simulation in the same world space"):
            switch = collision_use_object.switch.geometry(collision_mesh, g.ObjectInfo(object=collision_object, transform_space="RELATIVE").o.geometry)
            collider_world = g.TransformGeometry(geometry=switch, transform=g.ObjectInfo(object=g.SelfObject()).o.transform, mode="Matrix")
        with g.Frame("3. Persist mesh, velocity and previous collider"):
            simulation_zone = g.SimulationZone()
            geometry_2 = simulation_zone.items.geometry(store_named_attribute_1, "Geometry")
            velocity = simulation_zone.items.vector(initial_velocity, "Velocity")
            collider_history = simulation_zone.items.geometry(collider_world, "Previous Collider")
        with g.Frame("4. Update animated fixed points and run pre-solve"):
            set_position = g.SetPosition(geometry=geometry_2.current, selection=fixed_points & animated, position=g.SampleIndex.point.vector(transform_geometry, g.Position(), g.Index()))
            evaluate_closure = g.EvaluateClosure(pre_solve_closure)
            evaluate_closure.inputs.geometry(set_position, "Geometry")
            evaluate_closure.inputs.vector(velocity.current, "Velocity")
            evaluate_closure.inputs.float(simulation_zone.delta_time, "Delta Time")
            geometry_3 = evaluate_closure.outputs.geometry("Geometry")
            velocity_3 = evaluate_closure.outputs.vector("Velocity")
        with g.Frame("5. Integrate true substeps and compliant edge constraints"):
            step = A3DXPBDSolverStep(**{
                "Delta Time": simulation_zone.delta_time, "Geometry": geometry_3, "Velocity": velocity_3,
                "Substeps": substeps, "Solver Iterations": solver_iterations, "Fixed": fixed_points,
                "Inverse Mass": inverse_mass, "External Force": external_force, "Damping": damping,
                "Rest Length": g.NamedAttribute.float("rest_length").o.attribute,
                "Compliance": stretch_compliance, "Pretension": pretension, "Pressure": pressure,
                "Pressure Coefficient": pressure_coefficient, "Friction": friction,
                "Friction Coefficient": friction_coefficient, "Collision": collision,
                "Collision Substeps": collision_substeps, "Collision Mesh": collider_world,
                "Previous Collision Mesh": collider_history.current,
            })
        with g.Frame("6. Run post-solve and persist corrected velocity"):
            post = g.EvaluateClosure(post_solve_closure)
            post.inputs.geometry(step.o.geometry, "Geometry")
            post.inputs.vector(step.o.velocity, "Velocity")
            post.inputs.float(simulation_zone.delta_time, "Delta Time")
            post.outputs.geometry("Geometry") >> geometry_2.next
            post.outputs.vector("Velocity") >> velocity.next
            collider_world >> collider_history.next
        with g.Frame("7. Return local geometry and world-space velocity"):
            (
                geometry_2.result
                >> g.TransformGeometry(transform=g.ObjectInfo(object=g.SelfObject()).o.transform.invert(), mode="Matrix")
                >> geometry_1
            )
            velocity.result >> velocity_out
