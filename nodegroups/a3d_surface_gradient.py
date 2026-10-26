from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DSurfaceGradient(CustomGeometryGroup):
    _name = "A3D_Surface Gradient"
    _color_tag = "CONVERTER"
    _tree_properties = {"description": "Computes the scalar-field gradient on triangle faces, averaged onto points without discarding its magnitude.", "default_group_node_width": 200}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        value = tree.inputs.float("Value", 0.0, description="Point-domain scalar field on a triangulated mesh; triangulate n-gons first")
        vector = tree.outputs.vector("Vector", description="Point-domain average of incident triangle gradients; magnitude is change in Value per mesh unit")
        direction = tree.outputs.vector("Direction", description="Normalized Vector, pointing toward increasing Value; zero where the averaged gradient is zero")

        with g.Frame("1. Read the triangle's positions and scalar differences"):
            corners_of_face = g.CornersOfFace(sort_index=1)
            corners_of_face_1 = g.CornersOfFace(sort_index=2)
            corners_of_face_2 = g.CornersOfFace()
            position = g.Position()
            evaluate_at_index = position.o.position.corner.at(corners_of_face.o.corner_index)
            vector_math = position.o.position.corner.at(corners_of_face_1.o.corner_index) - evaluate_at_index
            vector_math_1 = position.o.position.corner.at(corners_of_face_2.o.corner_index) - evaluate_at_index
            evaluate_at_index_1 = value.point.at(g.VertexOfCorner(corner_index=corners_of_face.o.corner_index))
            math_1 = value.point.at(g.VertexOfCorner(corner_index=corners_of_face_1.o.corner_index)) - evaluate_at_index_1
            math_2 = value.point.at(g.VertexOfCorner(corner_index=corners_of_face_2.o.corner_index)) - evaluate_at_index_1
        with g.Frame("2. Gradient = (n cross e1 * df2 - n cross e2 * df1) / 2A"):
            vector_math_2 = g.Normal().o.normal.face.evaluate().cross(vector_math)
            vector_math_3 = g.Normal().o.normal.face.evaluate().cross(vector_math_1)
            face_gradient = ((vector_math_2 * math_2 - vector_math_3 * math_1) / (g.FaceArea().o.area * 2.0)).face.evaluate()
        with g.Frame("3. Average triangle gradients onto vertices"):
            point_gradient = face_gradient.point.evaluate()
            point_gradient >> vector
            point_gradient.normalize() >> direction
        with g.Frame("4. Warn when input faces are not triangles"):
            g.Warning.info(g.FaceNeighbors().o.vertex_count != 3, "Surface Gradient requires triangle faces")
