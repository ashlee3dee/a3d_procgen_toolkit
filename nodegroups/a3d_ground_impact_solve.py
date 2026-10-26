from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from .a3d_ballistic_arc import A3DBallisticArc


class A3DGroundImpactSolve(CustomGeometryGroup):
    _name = "A3D_Ground Impact Solve"
    _color_tag = "VECTOR"
    _tree_properties = {"description": "Computes when and where a ballistic trajectory intersects a plane.", "default_group_node_width": 180}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        initial_position = tree.inputs.vector("Initial Position", (0.0, 0.0, 0.0), description="Position at launch", subtype="TRANSLATION")
        initial_velocity = tree.inputs.vector("Initial Velocity", (0.0, 0.0, 0.0), description="Velocity at launch", subtype="VELOCITY")
        gravity = tree.inputs.vector("Gravity", (0.0, 0.0, 0.0), description="Gravity acceleration vector", subtype="ACCELERATION")
        plane_point = tree.inputs.vector("Plane Point", (0.0, 0.0, 0.0), description="Point on the plane", subtype="TRANSLATION")
        plane_normal = tree.inputs.vector("Plane Normal", (0.0, 0.0, 0.0), description="Normal of the plane")
        impact_time = tree.outputs.float("Impact Time", description="Time until the trajectory reaches the plane")
        impact_position = tree.outputs.vector("Impact Position", description="Position where the trajectory reaches the plane", subtype="TRANSLATION")
        impact_velocity = tree.outputs.vector("Impact Velocity", description="Velocity at the moment of impact", subtype="VELOCITY")

        with g.Frame("delta p dot n"):
            vector_math = (initial_position - plane_point).dot(plane_normal)
        with g.Frame("v dot n"):
            vector_math_1 = initial_velocity.dot(plane_normal)
        math_1 = vector_math_1 ** 2.0
        math_2 = vector_math_1 * -1.0
        math_3 = vector_math * -1.0 / vector_math_1
        with g.Frame("g dot n"):
            vector_math_2 = gravity.dot(plane_normal)
            math_4 = vector_math_2 * 0.5
        math_5 = math_4 * vector_math * 4.0
        with g.Frame("descriminant"):
            math_6 = math_1 - math_5
        math_7 = math_6.max(0.0).sqrt()
        math_8 = (math_2 + math_7) / vector_math_2
        math_9 = (math_2 - math_7) / vector_math_2
        with g.Frame("lowest positive root"):
            switch = g.Compare.float.equal(abs(math_4), 0.0, 0.001).o.result.switch.float(((math_8 > 0.0) & (math_9 > 0.0)).switch.float(math_8.max(math_9), math_8.min(math_9)), math_3)
        a3d_ballistic_arc = A3DBallisticArc(**{"Initial Position": initial_position, "Initial Velocity": initial_velocity}, Gravity=gravity, Time=switch)

        switch >> impact_time
        a3d_ballistic_arc >> impact_position
        a3d_ballistic_arc.o.velocity >> impact_velocity