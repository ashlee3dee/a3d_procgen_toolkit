from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from .a3d_surface_normal import A3DSurfaceNormal


class A3DConformToSurface(CustomGeometryGroup):
    _name = "A3D_Conform To Surface"
    _color_tag = "GEOMETRY"
    _tree_properties = {"description": "Snaps mesh vertices onto a target surface.", "default_group_node_width": 240}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        mesh = tree.inputs.geometry("Mesh", description="Mesh to snap")
        selection = tree.inputs.boolean("Selection", True, description="Vertices to snap", hide_value=True)
        surface_mesh = tree.inputs.geometry("Surface Mesh", description="Surface to snap to")
        snapping_distance = tree.inputs.float("Snapping Distance", 1.0, description="Maximum distance to search for the surface", min_value=0.0, max_value=10_000.0, subtype="DISTANCE")
        surface_offset = tree.inputs.float("Surface Offset", 0.0, description="Offset from the surface after snapping", min_value=-10_000.0, max_value=10_000.0, subtype="DISTANCE")
        mesh_1 = tree.outputs.geometry("Mesh", description="Mesh with vertices snapped to the surface")

        with g.Frame():
            sample_nearest_surface = g.SampleNearestSurface.vector(surface_mesh, g.Position())
            (
                mesh
                >> g.SetPosition(selection=selection & (sample_nearest_surface.o.value.distance(g.Position()) < snapping_distance), position=sample_nearest_surface.o.value, offset=A3DSurfaceNormal(Mesh=surface_mesh).o.normal * surface_offset)
                >> mesh_1
            )