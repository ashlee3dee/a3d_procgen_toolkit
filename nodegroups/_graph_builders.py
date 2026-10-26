"""Inline construction of directed graph rays and angular order."""
from nodebpy import geometry as g


def angular_rays(network, names, *, split_halves=False, minimum_length=None):
    """Build two rays per edge; caller-selected names retain legacy schemas."""
    with g.Frame("Directed edge rays: origin, target and XY azimuth"):
        count = g.DomainSize(network).o.edge_count
        if split_halves:
            edge_index = g.Index().o.index.modulo(g.IntegerMath.maximum(count, 1))
            reversed_edge = g.Index().o.index >= count
        else:
            edge_index = g.Index().o.index // 2
            reversed_edge = g.Index().o.index.modulo(2) != 0
        first = g.SampleIndex.edge.integer(network, g.EdgeVertices().o.vertex_index_1, edge_index).o.value
        second = g.SampleIndex.edge.integer(network, g.EdgeVertices().o.vertex_index_2, edge_index).o.value
        origin = reversed_edge.switch.integer(first, second)
        target = reversed_edge.switch.integer(second, first)
        start = g.SampleIndex.point.vector(network, g.Position(), origin).o.value
        end = g.SampleIndex.point.vector(network, g.Position(), target).o.value
        offset = end - start
        direction = g.CombineXYZ(x=offset.x, y=offset.y).o.vector
        rays = g.Points(count=count * 2, position=start)
        values = {"id": g.Index().o.index, "origin": origin, "target": target, "angle": direction.y.atan2(direction.x), "direction": direction, "length": direction.length(), "seed": False}
        for key, name in names.items():
            kind = "vector" if key == "direction" else "boolean" if key == "seed" else "float" if key in {"angle", "length"} else "integer"
            rays = getattr(g.StoreNamedAttribute.point, kind)(rays, name=name, value=values[key])
    with g.Frame("Sort each vertex's rays counter-clockwise"):
        if minimum_length is not None:
            rays = g.DeleteGeometry.point(rays, g.NamedAttribute.float(names["length"]).o.attribute <= minimum_length)
        rays = g.SortElements.point(rays, sort_weight=g.NamedAttribute.integer(names["origin"]).o.attribute + 0.0)
        rays = g.SortElements.point(rays, group_id=g.NamedAttribute.integer(names["origin"]).o.attribute, sort_weight=g.NamedAttribute.float(names["angle"]).o.attribute)
        return rays
