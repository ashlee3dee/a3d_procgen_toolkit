from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DSphereCollision(CustomGeometryGroup):
    _name = "A3D_Sphere Collision"
    _color_tag = "CONVERTER"
    _tree_properties = {"description": "Tests two point-based spheres for overlap and computes their collision response direction.", "default_group_node_width": 240}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        index_a = tree.inputs.integer("Index A", 0, description="Index of the first sphere")
        index_b = tree.inputs.integer("Index B", 0, description="Index of the second sphere")
        collided = tree.outputs.boolean("Collided", description="True if the spheres collide")
        overlap = tree.outputs.float("Overlap", description="Amount the spheres overlap")
        normal = tree.outputs.vector("Normal", description="Collision normal")

        evaluate_at_index = g.Position().o.position.point.at(index_a)
        evaluate_at_index_1 = g.Position().o.position.point.at(index_b)
        math_1 = g.Radius().o.radius.point.at(index_a) + g.Radius().o.radius.point.at(index_b)
        vector_math = evaluate_at_index - evaluate_at_index_1
        vector = vector_math * vector_math
        (vector.x + vector.y + vector.z < math_1 * math_1) >> collided
        math_1 - evaluate_at_index.distance(evaluate_at_index_1) >> overlap
        vector_math.normalize() >> normal