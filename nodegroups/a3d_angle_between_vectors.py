from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DAngleBetweenVectors(CustomGeometryGroup):
    _name = "A3D_Angle Between Vectors"
    _color_tag = "CONVERTER"
    _tree_properties = {"description": "Computes the angle in radians between two vectors.", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        vector_a = tree.inputs.vector("Vector A", (0.0, 0.0, 0.0), description="First vector", min_value=-10_000.0, max_value=10_000.0)
        vector_b = tree.inputs.vector("Vector B", (0.0, 0.0, 0.0), description="Second vector", min_value=-10_000.0, max_value=10_000.0)
        radians = tree.outputs.float("Radians", description="Unsigned angle in [0, pi]; zero when either vector has zero length")

        with g.Frame("1. Normalize directions and clamp roundoff before acos"):
            cosine = vector_a.normalize().dot(vector_b.normalize()).clamp(-1.0, 1.0)
            valid = (vector_a.length() > 0.0) & (vector_b.length() > 0.0)
            valid.switch.float(0.0, cosine.acos()) >> radians
