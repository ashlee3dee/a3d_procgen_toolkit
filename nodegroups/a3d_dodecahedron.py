import math
from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from .a3d_golden_ratio import A3DGoldenRatio


class A3DDodecahedron(CustomGeometryGroup):
    _name = "A3D_Dodecahedron"
    _color_tag = "GEOMETRY"
    _tree_properties = {"description": "Generates a regular dodecahedron mesh.", "default_group_node_width": 200}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        radius = tree.inputs.float("Radius", 1.0, description="Radius of the dodecahedron", min_value=-10_000.0, max_value=10_000.0)
        mesh = tree.outputs.geometry("Mesh", description="Generated dodecahedron mesh")

        a3d_golden_ratio = A3DGoldenRatio()
        grid = g.Grid(size_x=1.0 / a3d_golden_ratio * radius, size_y=a3d_golden_ratio.o.phi * radius, vertices_x=2, vertices_y=2)
        (
            g.JoinGeometry(geometry=(g.Cube(size=radius), g.TransformGeometry(geometry=grid, rotation=(math.pi / 2, 0.0, 0.0)), g.TransformGeometry(geometry=grid, rotation=(0.0, math.pi / 2, 0.0)), g.TransformGeometry(geometry=grid, rotation=(0.0, 0.0, math.pi / 2))))
            >> g.MeshToPoints()
            >> g.ConvexHull()
            >> mesh
        )