import math

from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup

from .a3d_tangent_frame_transport import A3DTangentFrameTransport


def _vector(name):
    return g.NamedAttribute.vector("_a3d_orientation_" + name).o.attribute


def _compatible_neighbor(offset, symmetry):
    with g.Frame("Neighbor across the next edge" if offset == 1 else "Neighbor across the previous edge"):
        corner = g.OffsetCornerInFace(offset=offset)
        vertex = g.VertexOfCorner(corner_index=corner)
        other_direction = _vector("direction").point.at(vertex)
        other_normal = _vector("normal").point.at(vertex)
        transported = A3DTangentFrameTransport(
            Vector=other_direction,
            **{"Source Normal": other_normal, "Target Normal": _vector("normal")},
        )
        neighbor = transported.o.vector
        current = _vector("direction")
        best = neighbor
        best_score = current.dot(neighbor)
        for turn in range(1, 12):
            candidate = g.VectorRotate(
                vector=neighbor, axis=_vector("normal"),
                angle=(2.0 * math.pi * turn) / symmetry,
            ).o.vector
            score = current.dot(candidate)
            better = (turn < symmetry) & (score > best_score)
            best = better.switch.vector(best, candidate)
            best_score = better.switch.float(best_score, score)
        return transported.o.valid.switch.vector((0.0, 0.0, 0.0), best)


class A3DNFoldOrientationField(CustomGeometryGroup):
    _name = "A3D_N-fold Orientation Field"
    _color_tag = "GEOMETRY"
    _tree_properties = {
        "description": "Smooths tangent directions on mesh faces as an N-fold rotationally symmetric orientation field, with fixed point constraints.",
        "default_group_node_width": 240,
    }

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        mesh = tree.inputs.geometry("Mesh", description="Surface mesh. Directions propagate over face edges; loose edges and isolated points do not contribute")
        direction = tree.inputs.vector("Direction", (1.0, 0.0, 0.0), description="Initial direction on each point, projected into its tangent plane", hide_value=True)
        fixed = tree.inputs.boolean("Fixed", False, description="Keep the initial tangent direction at these points", hide_value=True)
        symmetry = tree.inputs.integer("Symmetry", 4, min_value=2, max_value=12, description="Number of equivalent directions in one full turn", structure_type="SINGLE", force_non_field=True)
        iterations = tree.inputs.integer("Iterations", 20, min_value=0, description="Number of parallel neighbor-smoothing iterations", structure_type="SINGLE", force_non_field=True)
        output = tree.outputs.geometry("Mesh", description="Input mesh carrying the output orientation field")
        orientation = tree.outputs.vector("Direction", description="Unit tangent direction representing the N-fold orientation; zero where the normal is invalid")
        valid = tree.outputs.boolean("Valid", description="The point has a nonzero surface normal")

        with g.Frame("1. Freeze initial directions and fixed constraints"):
            normal = g.Normal().o.normal.normalize()
            tangent = direction - normal * direction.dot(normal)
            reference = (normal.z.abs() < 0.9).switch.vector((1.0, 0.0, 0.0), (0.0, 0.0, 1.0))
            fallback = normal.cross(reference).normalize()
            projected = (tangent.length() > 1e-12).switch.vector(fallback, tangent.normalize())
            initial_direction = (normal.length() > 1e-12).switch.vector((0.0, 0.0, 0.0), projected)
            prepared = (
                mesh
                >> g.StoreNamedAttribute.point.vector(name="_a3d_orientation_normal", value=normal)
                >> g.StoreNamedAttribute.point.vector(name="_a3d_orientation_direction", value=initial_direction)
                >> g.StoreNamedAttribute.point.boolean(name="_a3d_orientation_fixed", value=fixed)
            )
        with g.Frame("2. Align symmetric neighbor directions and smooth"):
            repeat = g.RepeatZone(iterations)
            state = repeat.items.geometry("Mesh", prepared)
            left = _compatible_neighbor(-1, symmetry)
            right = _compatible_neighbor(1, symmetry)
            average = (left + right).corner.evaluate()
            next_direction = (average.length() > 1e-12).switch.vector(_vector("direction"), average.normalize())
            (
                state.current
                >> g.StoreNamedAttribute.point.vector(
                    selection=~g.NamedAttribute.boolean("_a3d_orientation_fixed").o.attribute,
                    name="_a3d_orientation_direction", value=next_direction,
                )
            ) >> state.next
        with g.Frame("3. Return the field and remove temporary attributes"):
            capture = g.CaptureAttribute.point(geometry=state.result)
            field = capture.items.vector("Direction", _vector("direction"))
            valid_field = capture.items.boolean("Valid", _vector("normal").length() > 1e-12)
            clean = capture.o.geometry
            for name in ("normal", "direction", "fixed"):
                clean = g.RemoveNamedAttribute(geometry=clean, name="_a3d_orientation_" + name)
            clean >> output
            field.output >> orientation
            valid_field.output >> valid
