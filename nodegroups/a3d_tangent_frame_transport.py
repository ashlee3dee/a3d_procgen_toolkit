from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DTangentFrameTransport(CustomGeometryGroup):
    _name = "A3D_Tangent Frame Transport"
    _color_tag = "VECTOR"
    _tree_properties = {
        "description": "Transports a tangent vector between surface normals by the shortest rotation. Opposite normals use a deterministic, but non-unique, half turn.",
        "default_group_node_width": 240,
    }

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        direction = tree.inputs.vector("Vector", (1.0, 0.0, 0.0), description="Vector to transport; its component along Source Normal is removed")
        source = tree.inputs.vector("Source Normal", (0.0, 0.0, 1.0), description="Normal of the source tangent plane")
        target = tree.inputs.vector("Target Normal", (0.0, 0.0, 1.0), description="Normal of the destination tangent plane")
        result = tree.outputs.vector("Vector", description="Transported tangent vector, preserving the length of the source-plane projection; zero if either normal is invalid")
        valid = tree.outputs.boolean("Valid", description="Both input normals have nonzero length")
        ambiguous = tree.outputs.boolean("Ambiguous", description="The normals are opposite, so the half-turn axis is not unique")

        with g.Frame("1. Normalize the normals and project onto the source plane"):
            source_normal = source.normalize()
            target_normal = target.normalize()
            normals_valid = (source.length() > 1e-12) & (target.length() > 1e-12)
            tangent = direction - source_normal * direction.dot(source_normal)
        with g.Frame("2. Shortest rotation between the two normals"):
            cross = source_normal.cross(target_normal)
            sine = cross.length()
            cosine = source_normal.dot(target_normal).clamp(-1.0, 1.0)
            angle = sine.atan2(cosine)
            with g.Frame("Opposite normals need a deterministic half-turn axis"):
                reference = (source_normal.z.abs() < 0.9).switch.vector((1.0, 0.0, 0.0), (0.0, 0.0, 1.0))
                fallback_axis = source_normal.cross(reference).normalize()
                axis = (sine > 1e-12).switch.vector(fallback_axis, cross.normalize())
                is_ambiguous = (sine <= 1e-12) & (cosine < 0.0) & normals_valid
            transported = g.VectorRotate(vector=tangent, axis=axis, angle=angle).o.vector
        with g.Frame("3. Return the transported vector and validity"):
            normals_valid.switch.vector((0.0, 0.0, 0.0), transported) >> result
            normals_valid >> valid
            is_ambiguous >> ambiguous
