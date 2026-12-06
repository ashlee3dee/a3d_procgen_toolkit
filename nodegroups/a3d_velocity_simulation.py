from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from .a3d_derive_velocity import A3DDeriveVelocity


class A3DVelocitySimulation(CustomGeometryGroup):
    _name = "A3D_Velocity Simulation"
    _color_tag = "GEOMETRY"
    _tree_properties = {"description": "Tracks damped per-point displacement per simulation step as current minus previous position. Points are matched by index; keep point count and order stable. Divide by elapsed seconds for velocity per second.", "default_group_node_width": 220}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        geometry = tree.inputs.geometry("Geometry", description="Current geometry; points are matched to the previous step by index, so keep point count and order stable")
        damping = tree.inputs.float("Damping", 0.0, min_value=0.0, max_value=1.0, description="Fraction of displacement removed: zero keeps all motion, one removes it")
        write_attribute = tree.inputs.boolean("Write Attribute", True, description="Store Named Attribute containing Velocity value")
        velocity_attribute = tree.inputs.string("Velocity Attribute", "velocity", description="Name of the attribute to store")
        geometry_1 = tree.outputs.geometry("Geometry", description="Geometry with the updated velocity")
        velocity = tree.outputs.vector("Velocity", description="Damped displacement per step, (current position - previous position) * (1 - Damping); zero on initialization. Divide by elapsed seconds for velocity per second")

        with g.Frame("1. Retain geometry from the previous step"):
            simulation_zone = g.SimulationZone()
            previous_geometry = simulation_zone.items.geometry(geometry, "Geometry")
            step_velocity = simulation_zone.items.vector(name="Velocity")
            geometry >> previous_geometry.next

        with g.Frame("2. Current minus previous position, matched by index"):
            previous_position = g.SampleIndex.point.vector(
                previous_geometry.current, g.Position(), g.Index()
            )
            displacement = A3DDeriveVelocity(**{
                "Previous Position": previous_position,
                "Position": g.Position(),
                "Damping": damping,
            })
            displacement >> step_velocity.next

        with g.Frame("3. Expose displacement and optionally write it"):
            (
                previous_geometry.result
                >> g.StoreNamedAttribute.point.vector(selection=write_attribute, name=velocity_attribute, value=step_velocity.result)
                >> geometry_1
            )

            step_velocity.result >> velocity
