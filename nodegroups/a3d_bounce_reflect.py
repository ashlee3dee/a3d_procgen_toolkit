from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DBounceReflect(CustomGeometryGroup):
    _name = "A3D_Bounce Reflect"
    _color_tag = "VECTOR"
    _tree_properties = {"description": "Reflects velocity off a surface with energy loss from bounce and friction.", "default_group_node_width": 160}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        incoming_velocity = tree.inputs.vector("Incoming Velocity", (0.0, 0.0, 0.0), description="Velocity before the bounce", max_value=340_282_000_000_000_000_000_000_000_000_000_000_000.0, structure_type="FIELD")
        plane_normal = tree.inputs.vector("Plane Normal", (0.0, 0.0, 0.0), description="Normal of the surface being bounced off", max_value=340_282_000_000_000_000_000_000_000_000_000_000_000.0, structure_type="FIELD")
        restitution = tree.inputs.float("Restitution", 1.0, description="Fraction of energy kept after the bounce")
        friction = tree.inputs.float("Friction", 0.0, description="Damping applied to the tangential component")
        reflected_velocity = tree.outputs.vector("Reflected Velocity", description="Velocity after the bounce")

        with g.Frame("normal component of velocity"):
            vector_math = plane_normal * plane_normal.dot(incoming_velocity)
        with g.Frame("tangential component of velocity"):
            vector_math_1 = incoming_velocity - vector_math
        (
            vector_math * (restitution * -1.0) + vector_math_1 * (1.0 - friction)
            >> reflected_velocity
        )