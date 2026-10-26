import math
from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DTrianglesToQuads(CustomGeometryGroup):
    _name = "A3D_Triangles to Quads"
    _color_tag = "GEOMETRY"
    _tree_properties = {"description": "Pairs mutually chosen adjacent XY triangles into convex quads while preserving protected edges and unpaired faces.", "default_group_node_width": 240}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        mesh = tree.inputs.geometry("Mesh", description="Planar XY mesh with upward-facing triangles. Other faces are retained but never paired")
        selection = tree.inputs.boolean("Eligible Edge", True, description="EDGE field permitting a shared edge to be removed; false protects boundary or guide constraints", hide_value=True)
        max_angle = tree.inputs.float("Max Angle", math.radians(150.0), min_value=0.0, max_value=math.pi, subtype="ANGLE", description="Largest permitted angle at either shared-edge endpoint after pairing", structure_type="SINGLE", force_non_field=True)
        output = tree.outputs.geometry("Mesh", description="Unpaired faces plus rebuilt quads. Quad vertices are unwelded; weld downstream as needed. Rebuilt faces inherit leader-face data; corner data is not preserved")
        is_quad = tree.outputs.boolean("Is Quad", description="True on output faces with four corners, including pre-existing quads", attribute_domain="FACE")

        with g.Frame("1. Each triangle picks its longest eligible shared edge"):
            eligible = g.Compare.integer.equal(g.EdgeNeighbors(), 2).o.result & selection
            edge_vertices = g.EdgeVertices()
            edges_of_corner = g.EdgesOfCorner()
            edge_length = (edge_vertices.o.position_1 - edge_vertices.o.position_2).length()
            with g.Frame("Sort weight: longest shared edge first, outline edges last"):
                edge_weight = eligible.edge.at(edges_of_corner.o.next_edge_index).switch.float(1_000_000_000.0, edge_length.edge.at(edges_of_corner.o.next_edge_index) * -1.0)
            chosen_corner = g.CornersOfFace(face_index=g.Index(), weights=edge_weight)
            chosen_corners = g.EdgesOfCorner(corner_index=chosen_corner.o.corner_index)
        with g.Frame("2. Partner triangle across the chosen edge"):
            side_a = g.CornersOfEdge(edge_index=chosen_corners.o.next_edge_index)
            side_b = g.CornersOfEdge(edge_index=chosen_corners.o.next_edge_index, sort_index=1)
            side_a_face = g.FaceOfCorner(corner_index=side_a.o.corner_index)
            is_side_a = g.Compare.integer.equal(side_a_face.o.face_index, g.Index())
            partner_face = is_side_a.o.result.switch.integer(side_a_face.o.face_index, g.FaceOfCorner(corner_index=side_b.o.corner_index).o.face_index)
            with g.Frame("Mutual: the partner picked the same edge"):
                mutual = g.Compare.integer.equal(chosen_corners.o.next_edge_index.face.at(partner_face), chosen_corners.o.next_edge_index)
            partner_corner = is_side_a.o.result.switch.integer(side_a.o.corner_index, side_b.o.corner_index)
        with g.Frame("3. Read quad corners in counter-clockwise order"):
            corner_a0 = g.Position().o.position.point.at(g.VertexOfCorner(corner_index=chosen_corner.o.corner_index))
            corner_b = g.Position().o.position.point.at(g.VertexOfCorner(corner_index=g.OffsetCornerInFace(corner_index=partner_corner, offset=2)))
            vertex_a1 = g.VertexOfCorner(corner_index=g.OffsetCornerInFace(corner_index=chosen_corner.o.corner_index, offset=1))
            corner_a1 = g.Position().o.position.point.at(vertex_a1)
            vertex_a2 = g.VertexOfCorner(corner_index=g.OffsetCornerInFace(corner_index=chosen_corner.o.corner_index, offset=2))
            corner_a2 = g.Position().o.position.point.at(vertex_a2)
        with g.Frame("4. Mutual convex pair: only its lower index builds a quad"):
            is_leader = eligible.edge.at(chosen_corners.o.next_edge_index) & mutual & (g.Index() < partner_face) & (g.FaceNeighbors().o.vertex_count == 3) & (g.FaceNeighbors().o.vertex_count.face.at(partner_face) == 3)
            with g.Frame("Corner A0: convex and below the angle limit"):
                convex_a0 = (corner_a0 - corner_a2).cross(corner_b - corner_a0).z > 0.0
                cos_a0 = (corner_a2 - corner_a0).normalize().dot((corner_b - corner_a0).normalize())
                valid_a0 = convex_a0 & (cos_a0 > max_angle.cos())
            with g.Frame("Corner A1: convex and below the angle limit"):
                turn_a1 = (corner_a1 - corner_b).cross(corner_a2 - corner_a1)
                cos_a1 = (corner_b - corner_a1).normalize().dot((corner_a2 - corner_a1).normalize())
                valid_a1 = (turn_a1.z > 0.0) & (cos_a1 > max_angle.cos())
            leader = (is_leader & valid_a0 & valid_a1).face.evaluate()
            paired = leader | mutual.o.result & leader.face.at(partner_face)
        with g.Frame("5. Rebuild one quad per leader from its corner positions"):
            capture = g.CaptureAttribute.face(geometry=mesh)
            a0 = capture.items.vector("A0", corner_a0)
            b = capture.items.vector("B", corner_b)
            a1 = capture.items.vector("A1", corner_a1)
            a2 = capture.items.vector("A2", corner_a2)
            corner_position = g.IndexSwitch.vector(g.Index().o.index.modulo(4), (a0.output, b.output, a1.output, a2.output))
            quads = (
                capture.o.geometry
                >> g.MeshToPoints.faces(selection=leader)
                >> g.InstanceOnPoints(instance=g.MeshCircle.n_gon(4))
                >> g.RealizeInstances()
                >> g.SetPosition(position=corner_position)
            )
        with g.Frame("6. Keep unpaired input faces and join the new quads"):
            unpaired = g.DeleteGeometry.face(mesh, paired)
            result = g.JoinGeometry(geometry=(unpaired, quads))

        with g.Frame("7. Publish mesh and face classification"):
            result >> output
            (g.FaceNeighbors().o.vertex_count == 4) >> is_quad
