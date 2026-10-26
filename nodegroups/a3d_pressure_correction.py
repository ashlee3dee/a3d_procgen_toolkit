from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from .a3d_volume_of_mesh import A3DVolumeOfMesh


class A3DPressureCorrection(CustomGeometryGroup):
    _name = "A3D_Pressure Correction"
    _color_tag = "GEOMETRY"
    _tree_properties = {"description": "Computes a point's position correction from internal pressure."}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        geometry = tree.inputs.geometry("Geometry", description="Geometry the pressure is applied to")
        delta_time = tree.inputs.float("Delta Time", 0.5, description="Time step of the simulation", min_value=-10_000.0, max_value=10_000.0)
        pressure_coefficient = tree.inputs.float("Pressure Coefficient", 1.0, description="Strength of the pressure force", min_value=-10_000.0, max_value=10_000.0)
        vector = tree.outputs.vector("Vector", description="Position correction for the point")

        math_1 = (g.NamedAttribute.float("rest_volume").o.attribute - A3DVolumeOfMesh(Mesh=geometry)) / g.NamedAttribute.float("rest_volume").o.attribute
        (
            g.Normal().o.true_normal * (math_1.max(0.0) * pressure_coefficient) * delta_time
            >> vector
        )