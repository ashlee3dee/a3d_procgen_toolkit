from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from .a3d_pressure_correction import A3DPressureCorrection
from .a3d_solve_xpbd_edge_constraints import A3DSolveXPBDEdgeConstraints


# These attributes carry per-point and per-edge state through nested zones.
PREFIX = "_a3d_xpbd_step_"
VELOCITY, MASS, ACCELERATION, RETENTION, START, REST, COMPLIANCE, FRICTION = (
    PREFIX + name for name in ("velocity", "mass", "acceleration", "retention", "start", "rest", "compliance", "friction")
)


class A3DXPBDSolverStep(CustomGeometryGroup):
    _name = "A3D_XPBD Solver Step"
    _color_tag = "GEOMETRY"
    _tree_properties = {"description": "Advances a mesh with true time substeps, explicit velocity, and compliant XPBD distance constraints. Edge multipliers accumulate across Solver Iterations and reset for every substep. Damping and contact-friction fractions are distributed across substeps. Pressure and surface contact remain separate geometric corrections. Matching previous collider geometry is interpolated across time substeps; empty or changed-size history uses the current collider. Reserved _a3d_xpbd_step_ attributes are removed before output.", "default_group_node_width": 260}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        delta_time = tree.inputs.float("Delta Time", 1.0 / 30.0, description="Total elapsed seconds; zero or negative time leaves positions unchanged", min_value=0.0)
        geometry = tree.inputs.geometry("Geometry", description="Mesh to simulate with constant topology during this step; pressure requires point rest_volume")
        velocity_in = tree.inputs.vector("Velocity", (0.0, 0.0, 0.0), description="Point field of velocity in distance units per second")
        substeps = tree.inputs.integer("Substeps", 8, description="Actual integration steps of duration Delta Time / Substeps; values below one use one step", min_value=1)
        iterations = tree.inputs.integer("Solver Iterations", 1, description="Compliant distance projections per integration substep; zero skips edge constraints", min_value=0)
        fixed = tree.inputs.boolean("Fixed", False, description="Which points are fixed in place", hide_value=True)
        inverse_mass = tree.inputs.float("Inverse Mass", 1.0, description="Point inverse mass for constraint weighting; zero makes a point immobile", min_value=0.0)
        external_force = tree.inputs.vector("External Force", (0.0, 0.0, -9.8), description="Point field of external acceleration in distance units per second squared; independent of mass")
        damping = tree.inputs.float("Damping", 0.1, description="Fraction of velocity removed over this whole call, distributed across integration substeps", min_value=0.0, max_value=1.0)
        rest_length = tree.inputs.float("Rest Length", 1.0, description="Edge field of undeformed lengths; captured before integration", min_value=0.0)
        compliance = tree.inputs.float("Compliance", 0.0, description="Edge inverse spring stiffness in m/N; zero is rigid, larger values are softer", min_value=0.0)
        pretension = tree.inputs.float("Pretension", 0.0, description="Fraction removed from rest lengths; zero keeps the supplied rest shape", min_value=0.0, max_value=1.0)
        with tree.inputs.panel("Pressure"):
            pressure = tree.inputs.boolean("Pressure", False, description="Enable pressure forces", is_panel_toggle=True)
            pressure_coefficient = tree.inputs.float("Pressure Coefficient", 1.0, description="Strength of the pressure force", min_value=-10_000.0, max_value=10_000.0)
        with tree.inputs.panel("Friction"):
            friction = tree.inputs.boolean("Friction", False, description="Enable friction", is_panel_toggle=True)
            friction_coefficient = tree.inputs.float("Friction Coefficient", 0.5, description="Whole-call tangential contact damping fraction, distributed across substeps; geometric friction rather than a Coulomb contact solve", min_value=0.0, max_value=1.0)
        with tree.inputs.panel("Collision"):
            collision = tree.inputs.boolean("Collision", False, description="Enable surface penetration projection after edge solving in each substep", is_panel_toggle=True)
            collision_substeps = tree.inputs.integer("Collision Substeps", 1, description="Surface projection passes per integration substep", min_value=0)
            collision_mesh = tree.inputs.geometry("Collision Mesh", description="Collider in the same coordinate space as Geometry, with outward-facing normals")
            previous_collision_mesh = tree.inputs.geometry("Previous Collision Mesh", description="Optional collider at the start of this call, in the same space with matching topology and point order. Interpolated toward Collision Mesh per substep; empty or changed-size history uses the current mesh")
        geometry_1 = tree.outputs.geometry("Geometry", description="Mesh after integration, XPBD edge constraints and optional geometric contact corrections")
        velocity_out = tree.outputs.vector("Velocity", description="Point field of final corrected velocity per second; feed into the next call")

        def scalar(name):
            return g.NamedAttribute.float(name).o.attribute

        def vector(name):
            return g.NamedAttribute.vector(name).o.attribute

        def surface_contact():
            normal = g.SampleNearestSurface.vector(substep_collider, g.Normal().o.normal).o.value.normalize()
            nearest = g.SampleNearestSurface.vector(substep_collider, g.Position()).o.value
            distance = (g.Position().o.position - nearest).dot(normal)
            return normal, distance

        with g.Frame("1. Capture field inputs before integration"):
            count = (substeps > 0).switch.integer(1, substeps)
            h = delta_time / count
            movable_mass = fixed.switch.float(inverse_mass.max(0.0), 0.0)
            prepared = g.StoreNamedAttribute.point.float(geometry, name=MASS, value=movable_mass)
            prepared = g.StoreNamedAttribute.point.vector(prepared, name=VELOCITY, value=(movable_mass > 0.0).switch.vector((0.0, 0.0, 0.0), velocity_in))
            prepared = g.StoreNamedAttribute.point.vector(prepared, name=ACCELERATION, value=external_force)
            prepared = g.StoreNamedAttribute.point.float(prepared, name=RETENTION, value=(1.0 - damping.clamp(0.0, 1.0)) ** (1.0 / count))
            prepared = g.StoreNamedAttribute.point.float(prepared, name=FRICTION, value=1.0 - (1.0 - friction_coefficient.clamp(0.0, 1.0)) ** (1.0 / count))
            prepared = g.StoreNamedAttribute.edge.float(prepared, name=REST, value=rest_length.max(0.0) * (1.0 - pretension.clamp(0.0, 1.0)))
            prepared = g.StoreNamedAttribute.edge.float(prepared, name=COMPLIANCE, value=compliance.max(0.0))
            has_surface = g.DomainSize(geometry=collision_mesh).o.face_count > 0

        with g.Frame("2. Integrate velocity and predict positions for h"):
            substep_zone = g.RepeatZone((delta_time > 0.0).switch.integer(0, count))
            state = substep_zone.items.geometry("Geometry", prepared)
            starting = g.StoreNamedAttribute.point.vector(state.current, name=START, value=g.Position())
            predicted_velocity = vector(VELOCITY) * scalar(RETENTION) + vector(ACCELERATION) * h
            predicted = g.SetPosition(geometry=starting, selection=scalar(MASS) > 0.0, offset=predicted_velocity * h)
            with g.Frame("Interpolate matching collider history within the substep"):
                current_size = g.DomainSize(geometry=collision_mesh)
                previous_size = g.DomainSize(geometry=previous_collision_mesh)
                same_points = current_size.o.point_count == previous_size.o.point_count
                same_edges = current_size.o.edge_count == previous_size.o.edge_count
                same_faces = current_size.o.face_count == previous_size.o.face_count
                valid_history = same_points & same_edges & same_faces & (previous_size.o.point_count > 0)
                previous_position = g.SampleIndex.point.vector(previous_collision_mesh, g.Position(), g.Index()).o.value
                fraction = (substep_zone.iteration + 1.0) / count
                interpolated = g.SetPosition(geometry=collision_mesh, position=previous_position + (g.Position().o.position - previous_position) * fraction)
                substep_collider = valid_history.switch.geometry(collision_mesh, interpolated)


        with g.Frame("3. Solve XPBD edges; reset lambda for each substep"):
            stretched = A3DSolveXPBDEdgeConstraints(**{
                "Geometry": predicted, "Iterations": iterations, "Delta Time": h,
                "Inverse Mass": scalar(MASS), "Rest Length": scalar(REST), "Compliance": scalar(COMPLIANCE),
            }).o.geometry

        with g.Frame("4. Skip volume measurement when pressure is disabled"):
            correction = A3DPressureCorrection(Geometry=stretched, **{"Delta Time": h, "Pressure Coefficient": pressure_coefficient})
            pressurized = g.SetPosition(geometry=stretched, selection=scalar(MASS) > 0.0, offset=correction)
            pressure_result = pressure.switch.geometry(stretched, pressurized)

        with g.Frame("5. Project penetration; skip disabled collision loops"):
            collision_iterations = (collision & has_surface).switch.integer(0, collision_substeps)
            collision_zone = g.RepeatZone(collision_iterations)
            contact_state = collision_zone.items.geometry("Geometry", pressure_result)
            normal, signed_distance = surface_contact()
            penetrating = (scalar(MASS) > 0.0) & (signed_distance < 0.0)
            g.SetPosition(geometry=contact_state.current, selection=penetrating, offset=normal * -signed_distance) >> contact_state.next

        with g.Frame("6. Apply tangential contact damping per substep"):
            # Contact is tested after projection, where signed distance is zero.
            normal, signed_distance = surface_contact()
            contact = (scalar(MASS) > 0.0) & (signed_distance <= 0.000001)
            reverse_motion = vector(START) - g.Position()
            tangent = reverse_motion - normal * reverse_motion.dot(normal)
            friction_result = g.SetPosition(geometry=contact_state.result, selection=contact, offset=tangent * scalar(FRICTION))
            contacted = (friction & has_surface).switch.geometry(contact_state.result, friction_result)

        with g.Frame("7. Derive corrected velocity for the next substep"):
            corrected_velocity = (g.Position().o.position - vector(START)) / h.max(1.0e-20)
            corrected_velocity = (scalar(MASS) > 0.0).switch.vector((0.0, 0.0, 0.0), corrected_velocity)
            g.StoreNamedAttribute.point.vector(contacted, name=VELOCITY, value=corrected_velocity) >> state.next

        with g.Frame("8. Expose velocity and remove internal state"):
            captured = g.CaptureAttribute.point(geometry=state.result)
            final_velocity = captured.items.vector("Velocity", vector(VELOCITY))
            cleaned = captured.o.geometry
            for name in (VELOCITY, MASS, ACCELERATION, RETENTION, START, REST, COMPLIANCE, FRICTION):
                cleaned = g.RemoveNamedAttribute(geometry=cleaned, name=name)
            cleaned >> geometry_1
            final_velocity.output >> velocity_out
