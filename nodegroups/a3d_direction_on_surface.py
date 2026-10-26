from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DDirectionOnSurface(CustomGeometryGroup):
    _name = "A3D_Direction On Surface"
    _color_tag = "VECTOR"
    _tree_properties = {"description": "Projects a direction onto a surface's tangent plane.", "default_group_node_width": 260}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        direction = tree.inputs.vector("Direction", (0.0, 0.0, 0.0), description="Direction to project", hide_value=True)
        normal = tree.inputs.vector("Normal", (0.0, 0.0, 0.0), description="Surface normal", hide_value=True, default_input="NORMAL")
        vector = tree.outputs.vector("Vector", description="Direction projected onto the surface tangent plane")

        with g.Frame("Get Vector Along Surface"):
            (
                direction.project(normal.cross(normal.cross(direction)).normalize()).normalize()
                >> vector
            )