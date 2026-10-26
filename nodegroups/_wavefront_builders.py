"""Shared wavefront state kernels, authored inline in each caller's tree.

The sk_* attributes are private runtime state. Callers retain responsibility
for event selection, distance limits, skeleton tracing and final cleanup.
"""
from nodebpy import geometry as g


def initialize_wavefront(curve, outward=None, remember_winding=False):
    with g.Frame("Initialize linked polygon loops and inward edge directions"):
        source = curve >> g.StoreNamedAttribute.point.integer(name="sk_spline", value=g.CurveOfPoint().o.curve_index)
        points = g.CurveToPoints.evaluated(source)
        counts = g.AccumulateField.point.integer(group_index=g.NamedAttribute.integer("sk_spline").o.attribute)
        first = g.Index().o.index - counts.o.trailing
        following = (counts.o.trailing + 1 >= counts.o.total).switch.integer(g.Index().o.index + 1, first)
        previous = (counts.o.trailing == 0).switch.integer(g.Index().o.index - 1, first + counts.o.total - 1)
        next_position = g.SampleIndex.point.vector(points, g.Position(), following).o.value
        signed_area = (g.Position().o.position.x * next_position.y - next_position.x * g.Position().o.position.y).point.total(g.NamedAttribute.integer("sk_spline").o.attribute)
        ccw = signed_area >= 0.0
        if outward is not None:
            ccw = (ccw | outward) & ~(ccw & outward)
        state = points >> g.StoreNamedAttribute.point.integer(name="sk_next", value=ccw.switch.integer(previous, following)) >> g.StoreNamedAttribute.point.integer(name="sk_prev", value=ccw.switch.integer(following, previous))
        neighbor = g.SampleIndex.point.vector(state, g.Position(), g.NamedAttribute.integer("sk_next").o.attribute).o.value
        state = state >> g.StoreNamedAttribute.point.vector(name="sk_dir", value=(neighbor - g.Position()).normalize()) >> g.StoreNamedAttribute.point.integer(name="sk_eid", value=ccw.switch.integer(previous, g.Index())) >> g.StoreNamedAttribute.point.vector(name="sk_start", value=g.Position()) >> g.StoreNamedAttribute.point.float(name="sk_start_t") >> g.StoreNamedAttribute.point.boolean(name="sk_dead")
        if remember_winding:
            state = g.StoreNamedAttribute.point.boolean(state, name="sk_cw", value=~ccw)
        return state


def vertex_kinematics(state):
    with g.Frame("Wavefront velocity: bisector of adjacent edge normals"):
        edge = g.NamedAttribute.vector("sk_dir").o.attribute
        previous = g.SampleIndex.point.vector(state, g.NamedAttribute.vector("sk_dir").o.attribute, g.NamedAttribute.integer("sk_prev").o.attribute).o.value
        cross = previous.x * g.NamedAttribute.vector("sk_dir").o.attribute.y - previous.y * g.NamedAttribute.vector("sk_dir").o.attribute.x
        dot = previous.dot(g.NamedAttribute.vector("sk_dir").o.attribute)
        spike = dot < -0.999999
        normals = g.CombineXYZ(x=-previous.y, y=previous.x).o.vector + g.CombineXYZ(x=-edge.y, y=edge.x)
        velocity = spike.switch.vector(normals * (1.0 / (dot + 1.0).max(0.000001)), (0.0, 0.0, 0.0))
        return state >> g.StoreNamedAttribute.point.vector(name="sk_vel", value=velocity) >> g.StoreNamedAttribute.point.boolean(name="sk_spike", value=spike) >> g.StoreNamedAttribute.point.boolean(name="sk_reflex", value=cross < -0.000001)


def edge_event_times(state):
    with g.Frame("Edge collapse times; spikes receive deterministic priority"):
        following = g.NamedAttribute.integer("sk_next").o.attribute
        next_position = g.SampleIndex.point.vector(state, g.Position(), following).o.value
        next_velocity = g.SampleIndex.point.vector(state, g.NamedAttribute.vector("sk_vel").o.attribute, following).o.value
        next_spike = g.SampleIndex.point.boolean(state, g.NamedAttribute.boolean("sk_spike").o.attribute, following).o.value
        length = (next_position - g.Position()).length()
        closing_speed = (g.NamedAttribute.vector("sk_vel").o.attribute - next_velocity).dot(g.NamedAttribute.vector("sk_dir").o.attribute)
        time = (closing_speed > 0.000000001).switch.float(1.0e30, length / closing_speed.max(0.000000001))
        time = (g.NamedAttribute.boolean("sk_spike").o.attribute | next_spike).switch.float(time, -1.0 / (length + 1.0))
        return g.StoreNamedAttribute.point.float(state, name="sk_tedge", value=time)


def apply_edge_event(state, index, duration, elapsed, epsilon):
    with g.Frame("Advance and collapse the chosen edge"):
        selected = g.Compare.integer.equal(g.Index(), index).o.result
        moved = g.SetPosition(geometry=state, offset=g.NamedAttribute.vector("sk_vel").o.attribute * duration)
        next_index = g.SampleIndex.point.integer(moved, g.NamedAttribute.integer("sk_next").o.attribute, index).o.value
        successor_previous = g.Compare.integer.equal(g.NamedAttribute.integer("sk_prev").o.attribute, next_index).o.result
        a = g.SampleIndex.point.vector(moved, g.Position(), index).o.value
        b = g.SampleIndex.point.vector(moved, g.Position(), next_index).o.value
        spike_a = g.SampleIndex.point.boolean(moved, g.NamedAttribute.boolean("sk_spike").o.attribute, index).o.value
        spike_b = g.SampleIndex.point.boolean(moved, g.NamedAttribute.boolean("sk_spike").o.attribute, next_index).o.value
        next_direction = g.SampleIndex.point.vector(moved, g.NamedAttribute.vector("sk_dir").o.attribute, next_index).o.value
        after_next = g.SampleIndex.point.integer(moved, g.NamedAttribute.integer("sk_next").o.attribute, next_index).o.value
        next_edge_id = g.SampleIndex.point.integer(moved, g.NamedAttribute.integer("sk_eid").o.attribute, next_index).o.value
        previous_index = g.SampleIndex.point.integer(moved, g.NamedAttribute.integer("sk_prev").o.attribute, index).o.value
        previous_direction = g.SampleIndex.point.vector(moved, g.NamedAttribute.vector("sk_dir").o.attribute, previous_index).o.value
        determinant = previous_direction.x * next_direction.y - previous_direction.y * next_direction.x
        numerator = (b - a).x * next_direction.y - (b - a).y * next_direction.x
        fallback_a = (spike_b & ~spike_a).switch.vector((a + b) * 0.5, a)
        fallback = (spike_a & ~spike_b).switch.vector(fallback_a, b)
        length = (b - a).length()
        candidate = a + previous_direction * (numerator / determinant)
        margin = epsilon * 2.0
        near_a = (length > margin) & ((candidate - a).length() <= length * 1.5 + margin)
        near_b = near_a & ((candidate - b).length() <= length * 1.5 + margin)
        collapse = (near_b & (abs(determinant) > 0.000001)).switch.vector(fallback, candidate)
        updated = moved >> g.StoreNamedAttribute.point.vector(selection=selected, name="sk_dir", value=next_direction) >> g.StoreNamedAttribute.point.integer(selection=selected, name="sk_eid", value=next_edge_id) >> g.StoreNamedAttribute.point.integer(selection=selected, name="sk_next", value=after_next) >> g.StoreNamedAttribute.point.vector(selection=selected, name="sk_start", value=collapse) >> g.StoreNamedAttribute.point.float(selection=selected, name="sk_start_t", value=elapsed) >> g.SetPosition(selection=selected, position=collapse) >> g.StoreNamedAttribute.point.integer(selection=successor_previous, name="sk_prev", value=index) >> g.StoreNamedAttribute.point.boolean(selection=g.Compare.integer.equal(g.Index(), next_index), name="sk_dead", value=True)
        return updated, collapse


def apply_split_event(state, vertex, edge, duration, elapsed):
    with g.Frame("Advance and reconnect the reflex vertex to its split edge"):
        count = g.DomainSize(state, component="POINTCLOUD").o.point_count
        selected = g.Compare.integer.equal(g.Index(), vertex).o.result
        moved = g.SetPosition(geometry=state, offset=g.NamedAttribute.vector("sk_vel").o.attribute * duration)
        next_edge = g.SampleIndex.point.integer(moved, g.NamedAttribute.integer("sk_next").o.attribute, edge).o.value
        next_vertex = g.SampleIndex.point.integer(moved, g.NamedAttribute.integer("sk_next").o.attribute, vertex).o.value
        position = g.SampleIndex.point.vector(moved, g.Position(), vertex).o.value
        vertex_direction = g.SampleIndex.point.vector(moved, g.NamedAttribute.vector("sk_dir").o.attribute, vertex).o.value
        edge_direction = g.SampleIndex.point.vector(moved, g.NamedAttribute.vector("sk_dir").o.attribute, edge).o.value
        vertex_edge_id = g.SampleIndex.point.integer(moved, g.NamedAttribute.integer("sk_eid").o.attribute, vertex).o.value
        edge_id = g.SampleIndex.point.integer(moved, g.NamedAttribute.integer("sk_eid").o.attribute, edge).o.value
        updated = moved >> g.StoreNamedAttribute.point.vector(selection=selected, name="sk_dir", value=edge_direction) >> g.StoreNamedAttribute.point.integer(selection=selected, name="sk_eid", value=edge_id) >> g.StoreNamedAttribute.point.integer(selection=selected, name="sk_next", value=next_edge) >> g.StoreNamedAttribute.point.vector(selection=selected, name="sk_start", value=position) >> g.StoreNamedAttribute.point.float(selection=selected, name="sk_start_t", value=elapsed) >> g.StoreNamedAttribute.point.integer(selection=g.Compare.integer.equal(g.Index(), edge), name="sk_next", value=count) >> g.StoreNamedAttribute.point.integer(selection=g.Compare.integer.equal(g.Index(), next_edge), name="sk_prev", value=vertex) >> g.StoreNamedAttribute.point.integer(selection=g.Compare.integer.equal(g.Index(), next_vertex), name="sk_prev", value=count)
        created = g.Points(position=position) >> g.StoreNamedAttribute.point.vector(name="sk_dir", value=vertex_direction) >> g.StoreNamedAttribute.point.integer(name="sk_eid", value=vertex_edge_id) >> g.StoreNamedAttribute.point.integer(name="sk_next", value=next_vertex) >> g.StoreNamedAttribute.point.integer(name="sk_prev", value=edge) >> g.StoreNamedAttribute.point.vector(name="sk_start", value=position) >> g.StoreNamedAttribute.point.float(name="sk_start_t", value=elapsed) >> g.StoreNamedAttribute.point.boolean(name="sk_dead")
        return moved, updated, created
