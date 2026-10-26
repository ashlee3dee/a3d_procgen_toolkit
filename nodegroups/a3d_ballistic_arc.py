from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DBallisticArc(CustomGeometryGroup):
    _name = "A3D_Ballistic Arc"
    _color_tag = "VECTOR"
    _tree_properties = {"description": "Evaluates a projectile's position and velocity along a ballistic trajectory.", "default_group_node_width": 160}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        initial_position = tree.inputs.vector("Initial Position", (0.0, 0.0, 0.0), description="Position at launch", structure_type="FIELD", subtype="TRANSLATION")
        initial_velocity = tree.inputs.vector("Initial Velocity", (0.0, 0.0, 0.0), description="Velocity at launch", structure_type="FIELD", subtype="VELOCITY")
        gravity = tree.inputs.vector("Gravity", (0.0, 0.0, -9.8), description="Gravity acceleration vector", min_value=-340_282_000_000_000_000_000_000_000_000_000_000_000.0, structure_type="FIELD", subtype="ACCELERATION")
        time = tree.inputs.float("Time", 0.0, description="Time elapsed since launch")
        position = tree.outputs.vector("Position", description="Position at the given time")
        velocity = tree.outputs.vector("Velocity", description="Velocity at the given time", subtype="TRANSLATION")

        with g.Frame():
            (
                initial_position + initial_velocity * time + gravity * time ** 2.0 * 0.5
                >> position
            )
        with g.Frame():
            initial_velocity + gravity * time >> velocity