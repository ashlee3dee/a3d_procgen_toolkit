from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from ._graph_builders import angular_rays


def _integer(name):
    return g.NamedAttribute.integer("_a3d_ray_" + name).o.attribute


class A3DAngularGraphAdjacency2D(CustomGeometryGroup):
    _name = "A3D_Angular Graph Adjacency 2D"
    _color_tag = "GEOMETRY"
    _tree_properties = {"description": "Expands mesh edges into directed rays sorted counter-clockwise around each origin vertex, with local and twin adjacency.", "default_group_node_width": 250}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        graph = tree.inputs.geometry("Graph", description="Mesh edge graph; source vertex heights are retained while angular ordering uses XY only")
        output = tree.outputs.geometry("Rays", description="Two point records per edge, sorted by origin vertex and XY angle; zero-length edges are retained")
        edge = tree.outputs.integer("Edge Index", description="Source undirected mesh edge index")
        origin = tree.outputs.integer("Origin", description="Source vertex index at the start of this ray")
        target = tree.outputs.integer("Target", description="Source vertex index at the other end of this ray")
        direction = tree.outputs.vector("Direction", description="Unit XY heading, or zero for a zero-length XY edge")
        length = tree.outputs.float("Length", description="Length of the source edge projected into XY")
        previous = tree.outputs.integer("Previous", description="Previous ray at the same origin in counter-clockwise order, wrapping locally")
        following = tree.outputs.integer("Next", description="Next ray at the same origin in counter-clockwise order, wrapping locally")
        twin = tree.outputs.integer("Twin", description="Index in Rays of the opposite directed ray belonging to the same source edge")
        degree = tree.outputs.integer("Degree", description="Number of rays at this origin; self-loop edges contribute twice")
        with g.Frame("1. Build and sort two directed rays per source edge"):
            names = {key: "_a3d_ray_" + key for key in ("id", "origin", "target", "angle", "direction", "length")}
            rays = angular_rays(graph, names)
        with g.Frame("2. Circular neighbors stay within the origin's ray group"):
            counts = g.AccumulateField.point.integer(group_index=_integer("origin"))
            first = g.Index().o.index - counts.o.trailing
            last = first + counts.o.total - 1
            next_index = (counts.o.trailing + 1 >= counts.o.total).switch.integer(g.Index().o.index + 1, first)
            previous_index = (counts.o.trailing == 0).switch.integer(g.Index().o.index - 1, last)
            indexed = g.StoreNamedAttribute.point.integer(rays, name="_a3d_ray_sorted", value=g.Index())
        with g.Frame("3. Map the original edge twin into sorted ray order"):
            by_id = g.SortElements.point(indexed, sort_weight=_integer("id") + 0.0)
            twin_id = (_integer("id").modulo(2) == 0).switch.integer(_integer("id") - 1, _integer("id") + 1)
            twin_index = g.SampleIndex.point.integer(by_id, _integer("sorted"), twin_id).o.value
        with g.Frame("4. Capture public fields and remove temporary attributes"):
            capture = g.CaptureAttribute.point(geometry=indexed)
            fields = (("Edge", _integer("id") // 2, edge, "integer"), ("Origin", _integer("origin"), origin, "integer"), ("Target", _integer("target"), target, "integer"), ("Direction", g.NamedAttribute.vector("_a3d_ray_direction").o.attribute.normalize(), direction, "vector"), ("Length", g.NamedAttribute.float("_a3d_ray_length").o.attribute, length, "float"), ("Previous", previous_index, previous, "integer"), ("Next", next_index, following, "integer"), ("Twin", twin_index, twin, "integer"), ("Degree", counts.o.total, degree, "integer"))
            for name, field, socket, kind in fields:
                getattr(capture.items, kind)(name, field).output >> socket
            clean = capture.o.geometry
            for name in (*names.values(), "_a3d_ray_sorted"):
                clean = g.RemoveNamedAttribute(geometry=clean, name=name)
            clean >> output
