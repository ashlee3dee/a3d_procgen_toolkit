from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from .a3d_derive_velocity import A3DDeriveVelocity


class A3DVelocitySimulation(CustomGeometryGroup):
    _name = "A3D_Velocity Simulation"
    _color_tag = "GEOMETRY"
    _tree_properties = {"description": "Tracks per-point velocity across simulation steps.", "default_group_node_width": 220}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        geometry = tree.inputs.geometry("Geometry", description="Geometry to simulate velocity on")
        damping = tree.inputs.float("Damping", 0.0, description="How much to damp the velocity")
        write_attribute = tree.inputs.boolean("Write Attribute", True, description="Store Named Attribute containing Velocity value")
        velocity_attribute = tree.inputs.string("Velocity Attribute", "velocity", description="Name of the attribute to store")
        geometry_1 = tree.outputs.geometry("Geometry", description="Geometry with the updated velocity")
        velocity = tree.outputs.vector("Velocity", description="Simulated velocity of each element")

        simulation_zone = g.SimulationZone()
        geometry_2 = simulation_zone.items.geometry("Geometry", geometry)
        velocity_1 = simulation_zone.items.vector("Velocity")
        a3d_derive_velocity = A3DDeriveVelocity(**{"Previous Position": g.Position()}, Position=g.SampleIndex.point.vector(geometry_2.current, g.Position(), g.Index()), Damping=damping)
        geometry >> geometry_2.next
        a3d_derive_velocity >> velocity_1.next
        (
            geometry_2.result
            >> g.StoreNamedAttribute.point.vector(selection=write_attribute, name=velocity_attribute, value=velocity_1.result)
            >> geometry_1
        )

        velocity_1.result >> velocity