import math
from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DWiggle(CustomGeometryGroup):
    _name = "A3D_Wiggle"
    _color_tag = "GEOMETRY"
    _tree_properties = {"description": "Simulates mesh jiggle driven by the host object's movement."}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        geometry = tree.inputs.geometry("Geometry", description="The mesh to apply the wiggle to")
        influence = tree.inputs.float("Influence", 1.0, description="Per-point strength of the wobble", min_value=0.0, max_value=1.0, subtype="FACTOR")
        damping = tree.inputs.float("Damping", 0.5, description="How quickly the oscillation dies out", min_value=0.0, max_value=1.0, subtype="FACTOR")
        frequency = tree.inputs.float("Frequency", 5.0, description="How fast the mesh oscillates, in Hz", min_value=0.0, subtype="FREQUENCY")
        gravity = tree.inputs.vector("Gravity", (0.0, 0.0, -9.8), description="Constant acceleration in world space", subtype="ACCELERATION")
        geometry_1 = tree.outputs.geometry("Geometry", description="The input geometry with the simulated wobble applied to its point positions.")

        with g.Frame("g"):
            with g.Frame("w"):
                math_1 = frequency * math.tau
            math_2 = damping ** 2.0
            with g.Frame("w_d"):
                math_3 = math_1 * (1.0 - math_2).sqrt()
            with g.Frame("w^2"):
                math_4 = math_1 ** 2.0
            named_attribute = g.NamedAttribute.vector("vel")
            position = g.Position()
            mix = g.Mix.vector(influence, g.NamedAttribute.vector("rest_position").o.attribute, g.Position(), clamp_factor=True)
            invert_matrix = g.ObjectInfo(object=g.SelfObject()).o.transform.invert()
            with g.Frame("rest_eff"):
                vector_math = g.NamedAttribute.vector("rest_position").o.attribute + invert_matrix.transform_direction(gravity) / math_4
            multiply_matrices = g.MultiplyMatrices(matrix=invert_matrix, matrix_001=g.NamedAttribute.matrix("m_prev").o.attribute)
            store_named_attribute = (
                geometry
                >> g.StoreNamedAttribute.point.vector(name="vel", value=(0.0, 0.0, 0.0))
                >> g.StoreNamedAttribute.point.matrix(name="m_init", value=g.ObjectInfo(object=g.SelfObject()).o.transform)
                >> g.StoreNamedAttribute.point.matrix(name="m_prev", value=g.NamedAttribute.matrix("m_init").o.attribute)
            )
            simulation_zone = g.SimulationZone()
            geometry_2 = simulation_zone.items.geometry("Geometry", store_named_attribute)
            with g.Frame("e"):
                math_5 = g.Math.exponent(math_1 * (-1.0 * damping) * simulation_zone.delta_time)
            math_6 = math_3 * simulation_zone.delta_time
            with g.Frame("C"):
                math_7 = math_6.cos()
            with g.Frame("S"):
                math_8 = math_6.sin()
            with g.Frame("V1"):
                transform_direction = multiply_matrices.o.matrix.transform_direction(named_attribute.o.attribute)
            with g.Frame("P1"):
                transform_point = position.o.position.transform(multiply_matrices)
            with g.Frame("x0"):
                vector_math_1 = transform_point - vector_math
            with g.Frame():
                with g.Frame("x0*w*zeta"):
                    vector_math_2 = vector_math_1 * (math_1 * damping)
                with g.Frame("x0*c"):
                    vector_math_3 = vector_math_1 * math_7
                vector_math_4 = (vector_math_3 + (transform_direction + vector_math_2) / math_3 * math_8) * math_5
            with g.Frame():
                with g.Frame("v1*w*zeta"):
                    vector_math_5 = transform_direction * (math_1 * damping)
                with g.Frame("v1*c"):
                    vector_math_6 = transform_direction * math_7
                with g.Frame("w^2*x0"):
                    vector_math_7 = vector_math_1 * math_4
                vector_math_8 = (vector_math_6 - (vector_math_7 + vector_math_5) / math_3 * math_8) * math_5
            capture = g.CaptureAttribute.point(geometry=geometry_2.current)
            x1 = capture.items.vector("x1", vector_math_4)
            v2 = capture.items.vector("v2", vector_math_8)
            store_named_attribute_1 = (
                capture.o.geometry
                >> g.SetPosition(position=x1.output + vector_math)
                >> g.StoreNamedAttribute.point.vector(name="vel", value=v2.output)
                >> g.StoreNamedAttribute.point.matrix(name="m_prev", value=g.ObjectInfo(object=g.SelfObject()).o.transform)
            )
            store_named_attribute_1 >> geometry_2.next
            geometry_2.result >> g.SetPosition(position=mix.o.result_vector) >> geometry_1