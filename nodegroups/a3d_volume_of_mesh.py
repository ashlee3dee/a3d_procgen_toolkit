from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from .a3d_tetrahedron_volume import A3DTetrahedronVolume


class A3DVolumeOfMesh(CustomGeometryGroup):
    _name = "A3D_Volume of Mesh"
    _color_tag = "GEOMETRY"
    _tree_properties = {"description": "Computes the enclosed volume of a mesh.", "default_group_node_width": 200}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        mesh = tree.inputs.geometry("Mesh", description="Mesh to measure")
        volume = tree.outputs.float("Volume", description="Volume enclosed by the mesh")

        with g.Frame():
            evaluate_at_index = g.Position().o.position.point.at(g.VertexOfCorner(corner_index=g.CornersOfFace().o.corner_index))
        with g.Frame():
            evaluate_at_index_1 = g.Position().o.position.point.at(g.VertexOfCorner(corner_index=g.CornersOfFace(sort_index=1).o.corner_index))
        with g.Frame():
            evaluate_at_index_2 = g.Position().o.position.point.at(g.VertexOfCorner(corner_index=g.CornersOfFace(sort_index=2).o.corner_index))
        with g.Frame():
            compare = g.AttributeStatistic.face.float(mesh, attribute=g.FaceNeighbors().o.vertex_count).o.max > 3.0
            _warning = g.Warning(show=compare, message="Mesh contains quads")
        with g.Frame():
            evaluate_on_domain = g.Position().o.position.dot(g.Normal().o.normal).sign().face.evaluate()
        a3d_tetrahedron_volume = A3DTetrahedronVolume(**{"Vertex B": evaluate_at_index, "Vertex C": evaluate_at_index_1, "Vertex D": evaluate_at_index_2})
        with g.Frame():
            _mesh_island = g.MeshIsland()
            (a3d_tetrahedron_volume.o.volume * evaluate_on_domain).face.total() >> volume