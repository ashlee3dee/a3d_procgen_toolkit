"""Domain-specialized split construction, expanded in each public tree."""
from nodebpy import geometry as g


def build_split_to_instances(tree, domain):
    pivot = tree.inputs.integer("Pivot Point Type", 0, description="Pivot: 0 element-position average, 1 bounding-box center, 2 world origin", min_value=0, max_value=2)
    geometry = tree.inputs.geometry("Geometry", description="Geometry to split into instances")
    selection = tree.inputs.boolean("Selection", True, description="Elements to include", hide_value=True)
    group_id = tree.inputs.integer("Group ID", 0, description="Elements with the same ID go into the same instance", hide_value=True)
    output = tree.outputs.geometry("Instances", description="Generated instances with the selected pivot convention")
    ids = tree.outputs.integer("Group ID", description="Group ID of each output instance")
    split = getattr(g.SplitToInstances, domain)
    with g.Frame("1. Average-position pivot per group"):
        counts = getattr(g.AccumulateField, domain).integer(group_index=group_id)
        capture = getattr(g.CaptureAttribute, "curve" if domain == "spline" else domain)(geometry=geometry)
        center = capture.items.vector("Center", getattr(g.Position().o.position, domain).total(group_id) * (1.0 / counts.o.total))
        representatives = getattr(g.DeleteGeometry, domain)(capture.o.geometry, counts.o.trailing)
        ordered = getattr(g.SortElements, domain)(representatives, selection=selection, group_id=group_id)
        offsets = getattr(g.SampleIndex, domain).vector(ordered, center.output, g.Index())
        average_parts = split(g.SetPosition(geometry=capture.o.geometry, offset=-center.output), selection, group_id)
        average_instances = g.SetPosition(geometry=average_parts, offset=offsets)
    with g.Frame("2. Bounding-box-center pivot per group"):
        if domain == "instance":
            capture_ids = g.CaptureAttribute.instance(geometry=geometry)
            captured_id = capture_ids.items.integer("Group ID", group_id)
            bounded = capture_ids.o.geometry >> g.RealizeInstances(realize_to_point_domain=True) >> g.SplitToInstances.point(selection=selection, group_id=captured_id.output)
            rebuild = g.SplitToInstances.point
            rebuilt_id = captured_id.output
        else:
            bounded = split(geometry, selection, group_id)
            rebuild = split
            rebuilt_id = group_id
        with g.Frame("Keep the established eight-corner bounds sampling order"):
            boxes = g.RealizeInstances(geometry=g.BoundingBox(geometry=bounded), realize_to_point_domain=True)
            minimum = g.SampleIndex.point.vector(boxes, g.Position(), g.Index().o.index * 8.0)
            maximum = g.SampleIndex.point.vector(boxes, g.Position(), g.Math.multiply_add(g.Index(), 8.0, 7.0))
            midpoint = g.Mix.vector(0.5, minimum, maximum, clamp_factor=True).o.result_vector
        capture_bounds = g.CaptureAttribute.instance(geometry=bounded)
        bounds_center = capture_bounds.items.vector("Center", midpoint)
        centered = capture_bounds.o.geometry >> g.RealizeInstances(realize_to_point_domain=True) >> g.SetPosition(offset=-bounds_center.output)
        box_parts = rebuild(centered, selection=selection, group_id=rebuilt_id)
        box_instances = g.SetPosition(geometry=box_parts, offset=g.SampleIndex.instance.vector(capture_bounds.o.geometry, bounds_center.output, g.Index()))
    with g.Frame("3. World-origin pivot and output selection"):
        origin_parts = split(geometry, selection, group_id)
        g.IndexSwitch.geometry(pivot, (average_instances, box_instances, origin_parts)).o.output >> output
        g.IndexSwitch.integer(pivot, (average_parts.o.group_id, box_parts.o.group_id, origin_parts.o.group_id)).o.output >> ids
