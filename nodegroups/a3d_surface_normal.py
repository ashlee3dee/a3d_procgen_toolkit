from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DSurfaceNormal(CustomGeometryGroup):
    _name = "A3D_Surface Normal"
    _color_tag = "GEOMETRY"
    _tree_properties = {"description": "Samples a mesh's surface normal at a position.", "default_group_node_width": 200, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        mesh = tree.inputs.geometry("Mesh", description="Mesh to sample")
        group_id = tree.inputs.integer("Group ID", 0, description="Splits the faces of the input mesh into groups which can be sampled individually", hide_value=True)
        sample_position = tree.inputs.vector("Sample Position", (0.0, 0.0, 0.0), description="Position to sample the normal at", hide_value=True, default_input="POSITION")
        sample_group_id = tree.inputs.integer("Sample Group ID", 0, description="Group to sample from", hide_value=True)
        normal = tree.outputs.vector("Normal", description="Surface normal at the sample position")
        is_valid = tree.outputs.boolean("Is Valid", description="Whether the sampling was successful. It can fail when the sampled group is empty")

        sample_nearest_surface = g.SampleNearestSurface.vector(mesh, g.Normal().o.normal, group_id, sample_position, sample_group_id)

        sample_nearest_surface >> normal
        sample_nearest_surface.o.is_valid >> is_valid