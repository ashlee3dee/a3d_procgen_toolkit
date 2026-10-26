"""Cull dangling roads from an undirected, edge-only road-network mesh.

For each original connected component, the algorithm considers vertex degree:
    1: road dead end (leaf)
    2: interior vertex along a road
    3+: road junction

Leaves in a component that contains a junction are traced to the nearest
junction using Shortest Edge Paths; all edges on those paths are removed.
Because each intervening vertex has degree 2, this removes whole dangling
road chains while preserving road paths connecting two junctions.

Components containing leaves but *no* junctions are open, standalone chains.
These may optionally be culled as well. Purely cyclic components have no
leaves and are retained. Finally, vertices without remaining edges can
optionally be deleted.

Assumptions:
- Input is a road graph represented as an edge-only mesh (no faces).
- Roads intersect topologically: crossing lines that do not share a mesh
  vertex are not considered connected.
- A junction is defined by original degree >= 3. Branches containing
  additional junctions are NOT removed beyond their first junction.
- The node does not move vertices, alter kept edge connectivity or smooth
  geometry. It only deletes unwanted edges/vertices.

This is nodebpy SOURCE ONLY. Blender has not been run to build this group.
"""

from bpy.types import GeometryNodeTree
from nodebpy import TreeBuilder, geometry as g
from nodebpy.builder import CustomGeometryGroup


class A3DCullDeadEndRoads(CustomGeometryGroup):
    _name = "A3D_Cull Dead End Roads"
    _color_tag = "GEOMETRY"
    _tree_properties = {
        "description": (
            "Removes dead-end road branches up to their first junction while preserving loops and connections between junctions."
        ),
        "default_group_node_width": 240,
    }

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        mesh = tree.inputs.geometry(
            "Mesh",
            description=(
                "Undirected road network represented by mesh vertices and edges "
                "(without faces; crossings must share a vertex)"
            ),
        )
        cull_standalone = tree.inputs.boolean(
            "Cull Standalone Chains",
            True,
            description=(
                "Remove disconnected open road chains that have no junction "
                "(e.g. a single edge or an unbranched polyline)"
            ),
        )
        remove_loose = tree.inputs.boolean(
            "Remove Loose Vertices",
            True,
            description=(
                "Remove vertices that have no remaining incident edges after culling"
            ),
        )
        result = tree.outputs.geometry(
            "Mesh", description="Mesh without terminal road chains"
        )

        with g.Frame("Classify original road vertices and islands"):
            # The Total output counts incident edges at each mesh point.
            # This is evaluated on the ORIGINAL mesh, before deletion.
            degree = g.EdgesOfVertex(vertex_index=g.Index()).o.total
            leaf = degree == 1
            junction = degree >= 3

            # Count leaves/junctions in each original connected component.
            # Using integer Switch avoids explicit casts; Geometry Nodes can
            # implicitly convert between supported socket types when needed.
            island = g.MeshIsland().o.island_index
            leaf_count = g.AccumulateField.point.integer(
                value=leaf.switch.integer(0, 1), group_index=island
            ).o.total
            junction_count = g.AccumulateField.point.integer(
                value=junction.switch.integer(0, 1), group_index=island
            ).o.total
            has_junction = junction_count > 0
            standalone_open_chain = (leaf_count > 0) & (junction_count == 0)

        with g.Frame("Find complete dangling paths to first junction"):
            # A positive unit edge cost gives a shortest path to the closest
            # original junction. An encountered junction is always a goal,
            # so a leaf's path cannot pass through a junction and continue.
            shortest = g.ShortestEdgePaths(
                end_vertex=junction, edge_cost=1.0
            )
            # Only start traces in islands that contain junctions.
            spur_edge = g.EdgePathsToSelection(
                start_vertices=leaf & has_junction,
                next_vertex_index=shortest.o.next_vertex_index,
            ).o.selection

        with g.Frame("Also remove standalone, open road components"):
            # The standalone classification is constant across each island.
            # Explicitly sample the flag from an endpoint in POINT domain to
            # produce an unambiguous EDGE-domain selection.
            edge_start = g.EdgeVertices().o.vertex_index_1
            standalone_edge = g.SampleIndex.point.boolean(
                mesh, standalone_open_chain, edge_start
            ).o.value
            delete_edge = spur_edge | (cull_standalone & standalone_edge)
            trimmed = g.DeleteGeometry.edge(
                geometry=mesh, selection=delete_edge
            )

        with g.Frame("Clean up loose mesh points"):
            # This degree is evaluated on the TRIMMED mesh, not the input.
            loose = g.EdgesOfVertex(vertex_index=g.Index()).o.total == 0
            cleaned = g.DeleteGeometry.point(
                geometry=trimmed, selection=remove_loose & loose
            )

        cleaned >> result
