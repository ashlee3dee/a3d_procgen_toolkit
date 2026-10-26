from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DProjectToPlane(CustomGeometryGroup):
    _name = "A3D_Project To Plane"
    _color_tag = "VECTOR"
    _tree_properties = {"description": "Projects a position onto a plane."}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        position = tree.inputs.vector("Position", (0.0, 0.0, 0.0), description="Position to project", structure_type="FIELD", default_input="POSITION")
        origin = tree.inputs.vector("Origin", (0.0, 0.0, 0.0), description="Origin of the plane", min_value=-10_000.0, max_value=10_000.0)
        plane_normal = tree.inputs.vector("Plane Normal", (0.0, 0.0, 1.0), description="Normal of any length; a zero normal leaves Position unchanged")
        vector = tree.outputs.vector("Vector", description="Position projected onto the plane")

        with g.Frame("1. Remove displacement along the unit plane normal"):
            normal = plane_normal.normalize()
            position - normal * (position - origin).dot(normal) >> vector
