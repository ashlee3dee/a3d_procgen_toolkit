from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DTetrahedron(CustomGeometryGroup):
    _name = "A3D_Tetrahedron"
    _color_tag = "GEOMETRY"
    _tree_properties = {"description": "Generates a regular tetrahedron mesh.", "default_group_node_width": 200}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        radius = tree.inputs.float("Radius", 1.0, description="Radius of the tetrahedron")
        mesh = tree.outputs.geometry("Mesh", description="Generated tetrahedron mesh")

        combine_xyz = g.CombineXYZ(z=g.Math.square_root(6.0).o.value / 3.0 * (g.Math.square_root(3.0).o.value * radius))
        set_position = g.SetPosition(geometry=g.MeshCircle.triangles(3, radius), selection=g.Compare.integer.equal(g.Index(), 3), offset=combine_xyz)
        (
            g.JoinGeometry(geometry=(set_position, g.FlipFaces(mesh=g.MeshCircle.n_gon(3, radius))))
            >> g.MergeByDistance()
            >> mesh
        )