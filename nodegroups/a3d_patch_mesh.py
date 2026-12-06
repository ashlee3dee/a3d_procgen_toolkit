from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from .a3d_mesh_boundary import A3DMeshBoundary


class A3DPatchMesh(CustomGeometryGroup):
    _name = "A3D_Patch Mesh"
    _color_tag = "GEOMETRY"
    _tree_properties = {"description": "Fills holes in a mesh.", "default_group_node_width": 180}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        mesh = tree.inputs.geometry("Mesh", description="Mesh to patch")
        mesh_1 = tree.outputs.geometry("Mesh", description="Mesh with holes filled")

        for_each = g.ForEachGeometryElementZone(geometry=mesh >> g.SeparateGeometry.edge(selection=A3DMeshBoundary()) >> g.MeshToCurve(), domain="CURVE")
        curve_to_mesh = g.CurveToMesh(curve=for_each.input.o.element)
        set_position = g.SetPosition(geometry=g.MeshCircle.n_gon(g.DomainSize(geometry=curve_to_mesh).o.point_count), position=g.SampleIndex.point.vector(curve_to_mesh, g.Position(), g.Index()))
        patch = for_each.generated_items.geometry(set_position, "Patch")
        (
            g.JoinGeometry(geometry=(patch.output, mesh))
            >> g.MergeByDistance()
            >> mesh_1
        )