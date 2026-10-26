from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DCircumcenter(CustomGeometryGroup):
    _name = "A3D_Circumcenter"
    _color_tag = "GEOMETRY"
    _tree_properties = {"description": "Computes the center and radius of a triangle's circumcircle in the XY plane.", "default_group_node_width": 220}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        a = tree.inputs.vector("A", (0.0, 0.0, 0.0), description="First triangle vertex")
        b = tree.inputs.vector("B", (0.0, 0.0, 0.0), description="Second triangle vertex")
        c_ = tree.inputs.vector("C", (0.0, 0.0, 0.0), description="Third triangle vertex")
        epsilon = tree.inputs.float("Epsilon", 0.00000001, description="Minimum absolute circumcenter determinant, 2 * cross(B - A, C - A) in XY, accepted as non-degenerate", min_value=0.0)
        center = tree.outputs.vector("Center", description="Triangle circumcenter in XY, with Z set to zero; A projected to XY when invalid", subtype="TRANSLATION")
        radius = tree.outputs.float("Radius", description="XY distance from A to the circumcenter; zero when invalid")
        valid = tree.outputs.boolean("Valid", description="False for degenerate or nearly collinear triangles")

        with g.Frame("1. Circumcircle determinant from XY edge vectors"):
            ab_x, ab_y = b.x - a.x, b.y - a.y
            ac_x, ac_y = c_.x - a.x, c_.y - a.y
            ab_squared = ab_x * ab_x + ab_y * ab_y
            ac_squared = ac_x * ac_x + ac_y * ac_y
            determinant = 2.0 * (ab_x * ac_y - ab_y * ac_x)
            is_valid = abs(determinant) > epsilon.max(0.0)
        with g.Frame("2. Divide by the determinant only for valid triangles"):
            divisor = is_valid.switch.float(1.0, determinant)
            candidate = g.CombineXYZ(
                x=a.x + (ac_y * ab_squared - ab_y * ac_squared) / divisor,
                y=a.y + (ab_x * ac_squared - ac_x * ab_squared) / divisor,
            ).o.vector
            fallback = g.CombineXYZ(x=a.x, y=a.y).o.vector
            is_valid.switch.vector(fallback, candidate) >> center
        with g.Frame("3. Publish radius and validity"):
            dx, dy = candidate.x - a.x, candidate.y - a.y
            is_valid.switch.float(0.0, (dx * dx + dy * dy).sqrt()) >> radius
            is_valid >> valid
