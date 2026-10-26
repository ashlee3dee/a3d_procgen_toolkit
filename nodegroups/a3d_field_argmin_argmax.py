from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


# Largest finite float32; nonfinite field values are excluded from reductions.
_MAX_FLOAT = 3.4028234663852886e38
# Integer index reduction avoids float32 rounding above 2^24 elements.
_NO_INDEX = 2147483647


class A3DFieldArgminArgmax(CustomGeometryGroup):
    _name = "A3D_Field Argmin Argmax"
    _color_tag = "CONVERTER"
    _tree_properties = {"description": "Finds a field minimum or maximum and its lowest selected index, with deterministic ties and explicit empty-selection handling.", "default_group_node_width": 240}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        geometry = tree.inputs.geometry("Geometry", description="One geometry component containing the requested domain; instances are not realized")
        value = tree.inputs.float("Value", description="Field to minimize or maximize on the chosen domain. Nonfinite values are ignored", hide_value=True)
        selection = tree.inputs.boolean("Selection", True, description="Eligible elements on the chosen domain", hide_value=True)
        domain = tree.inputs.menu("Domain", description="Domain on which Value and Selection are evaluated", structure_type="SINGLE", force_non_field=True)
        mode = tree.inputs.menu("Mode", description="Find the Minimum or Maximum selected finite value", structure_type="SINGLE", force_non_field=True)
        tolerance = tree.inputs.float("Tie Tolerance", 0.0, description="Lowest index within this absolute distance of the true extremum wins; Value remains the true extremum", min_value=0.0, structure_type="SINGLE", force_non_field=True)
        index = tree.outputs.integer("Index", description="Lowest eligible index within Tie Tolerance of the extremum; -1 when Found is false", structure_type="SINGLE")
        extremum = tree.outputs.float("Value", description="True selected minimum or maximum, or zero when Found is false. With nonzero Tie Tolerance, the winning index's value may differ", structure_type="SINGLE")
        found = tree.outputs.boolean("Found", description="At least one finite selected value exists on the requested domain", structure_type="SINGLE")

        domains = (("Point", "point"), ("Edge", "edge"), ("Face", "face"), ("Corner", "corner"), ("Curve", "spline"), ("Instance", "instance"))
        with g.Frame("1. Resolve operation and domain once"):
            chosen = g.MenuSwitch.integer(domain, {name: i for i, (name, _) in enumerate(domains)}).o.output
            maximize = g.MenuSwitch.boolean(mode, {"Minimum": False, "Maximum": True}).o.output
            mesh_size = g.DomainSize(geometry)
            curve_size = g.DomainSize(geometry, component="CURVE")
            point_size = g.DomainSize(geometry, component="POINTCLOUD")
            instance_size = g.DomainSize(geometry, component="INSTANCES")
            sizes = {
                "point": mesh_size.o.point_count + curve_size.o.point_count + point_size.o.point_count,
                "edge": mesh_size.o.edge_count,
                "face": mesh_size.o.face_count,
                "corner": mesh_size.o.face_corner_count,
                "spline": curve_size.o.spline_count,
                "instance": instance_size.o.instance_count,
            }
        results = []
        for label, key in domains:
            with g.Frame("2. " + label + ": extremum and exact integer tie index"):
                eligible = selection & (abs(value) <= _MAX_FLOAT)
                stats = getattr(g.AttributeStatistic, key).float(geometry, selection=eligible, attribute=value)
                target = maximize.switch.float(stats.o.min, stats.o.max)
                candidate = eligible & (abs(value - target) <= tolerance.max(0.0))
                winner_field = getattr(g.FieldMinAndMax, key).integer(candidate.switch.integer(_NO_INDEX, g.Index())).o.min
                sampler = getattr(g.SampleIndex, "face_corner" if key == "corner" else key)
                winner = sampler.integer(geometry, winner_field, 0).o.value
                exists = (sizes[key] > 0) & (winner != _NO_INDEX)
                results.append((exists.switch.integer(-1, winner), exists.switch.float(0.0, target), exists))
        with g.Frame("3. Publish the chosen domain's scalar results"):
            for column, (kind, output) in enumerate((("integer", index), ("float", extremum), ("boolean", found))):
                getattr(g.IndexSwitch, kind)(chosen, tuple(result[column] for result in results)).o.output >> output
        domain.default_value = "Point"
        mode.default_value = "Minimum"
