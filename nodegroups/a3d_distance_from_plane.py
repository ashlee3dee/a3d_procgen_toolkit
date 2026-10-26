from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DDistanceFromPlane(CustomGeometryGroup):
    _name = "A3D_Distance From Plane"
    _color_tag = "VECTOR"
    _tree_properties = {"description": "Computes the signed distance from a position to a plane.", "default_group_node_width": 220}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        position = tree.inputs.vector("Position", (0.0, 0.0, 0.0), description="Position to measure from", min_value=-10_000.0, max_value=10_000.0, hide_value=True, structure_type="FIELD", default_input="POSITION")
        origin = tree.inputs.vector("Origin", (0.0, 0.0, 0.0), description="Origin of the plane")
        u_axis = tree.inputs.vector("U Axis", (1.0, 0.0, 0.0), description="First in-plane axis", min_value=-10_000.0, max_value=10_000.0)
        v_axis = tree.inputs.vector("V Axis", (0.0, 1.0, 0.0), description="Second in-plane axis; need not be perpendicular to U", min_value=-10_000.0, max_value=10_000.0)
        distance = tree.outputs.float("Distance", description="Signed distance, positive along U cross V; zero for parallel or zero axes")

        with g.Frame("1. Unit plane normal = normalize(U cross V)"):
            normal = u_axis.cross(v_axis).normalize()
        with g.Frame("2. Signed distance = (Position - Origin) dot Normal"):
            (position - origin).dot(normal) >> distance
