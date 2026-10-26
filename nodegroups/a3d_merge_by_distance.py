from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DMergeByDistance(CustomGeometryGroup):
    _name = "A3D_Merge by Distance"
    _color_tag = "GEOMETRY"
    _tree_properties = {"description": "Welds nearby mesh vertices within geometry groups.", "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        mesh = tree.inputs.geometry("Mesh", description="Point cloud or mesh to merge points of")
        limit_islands = tree.inputs.boolean("Limit Islands", False, description="Only merge elements within the same island")
        group_id = tree.inputs.integer("Group ID", 0, description="Only merge elements with the same group ID", hide_value=True, hide_in_modifier=True)
        position = tree.inputs.vector("Position", (0.0, 0.0, 0.0), description="Position used to measure distances", hide_value=True, default_input="POSITION")
        distance = tree.inputs.float("Distance", 0.001, description="Maximum distance between elements to merge", min_value=0.0, subtype="DISTANCE")
        mesh_1 = tree.outputs.geometry("Mesh", description="Mesh with nearby elements merged")

        cluster_by_distance = g.ClusterByDistance(group_id=limit_islands.switch.integer(group_id, g.MeshIsland().o.island_index), position=position, distance=distance)
        mesh >> g.MergePoints(merge_id=cluster_by_distance) >> mesh_1