from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DPokeTriangle(CustomGeometryGroup):
    _name = "A3D_Poke Triangle"
    _color_tag = "GEOMETRY"
    _tree_properties = {"description": "Splits a face into a triangle fan around a position."}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        mesh = tree.inputs.geometry("Mesh", description="Mesh containing the face to poke")
        position = tree.inputs.vector("Position", (0.0, 0.0, 0.0), description="Location of central vertex", hide_value=True, default_input="POSITION")
        mesh_1 = tree.outputs.geometry("Mesh", description="Mesh with the face poked")

        edge_vertices = g.EdgeVertices()
        duplicate_elements = g.DuplicateElements.face(g.MeshCircle.n_gon(3), amount=g.DomainSize(geometry=mesh).o.edge_count)
        compare = g.Compare(a=g.Normal(legacy_corner_normals=True).o.normal, b=(0.0, 0.0, -1.0), data_type="VECTOR", mode="DOT_PRODUCT")
        sample_index = g.SampleIndex.edge.vector(mesh, edge_vertices.o.position_1, duplicate_elements.o.duplicate_index)
        sample_index_1 = g.SampleIndex.edge.vector(mesh, edge_vertices.o.position_2, duplicate_elements.o.duplicate_index)
        index_switch = g.IndexSwitch.vector(g.Index().o.index.modulo(3), (sample_index, sample_index_1, position.face.evaluate()))
        (
            duplicate_elements
            >> g.SetPosition(position=index_switch)
            >> g.FlipFaces(selection=compare)
            >> g.MergeByDistance()
            >> mesh_1
        )