from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DRelaxPositions(CustomGeometryGroup):
    _name = "A3D_Relax Positions"
    _color_tag = "GEOMETRY"
    _tree_properties = {"description": "Relaxes selected mesh or curve points toward neighbor averages while keeping unselected points fixed.", "default_group_node_width": 220}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        geometry = tree.inputs.geometry("Geometry", description="Connected mesh or curve geometry to relax")
        selection = tree.inputs.boolean("Selection", True, description="Movable point field, evaluated on the current geometry at every iteration", hide_value=True)
        iterations = tree.inputs.integer("Iterations", 10, min_value=0, description="Neighbor-average updates; zero leaves geometry unchanged", structure_type="SINGLE", force_non_field=True)
        strength = tree.inputs.float("Strength", 1.0, min_value=0.0, max_value=1.0, description="Fraction of each averaging displacement to apply")
        output = tree.outputs.geometry("Geometry", description="Relaxed geometry with unchanged topology; points outside Selection stay exactly fixed")
        with g.Frame("1. Repeat point relaxation on the evolving geometry"):
            repeat = g.RepeatZone(iterations)
            state = repeat.items.geometry("Geometry", geometry)
        with g.Frame("2. Evaluate selection and strength on this iteration"):
            # Pass fields through an explicit source-geometry sampling context.
            selected = g.SampleIndex.point.boolean(state.current, selection, g.Index()).o.value
            amount = g.SampleIndex.point.float(state.current, strength, g.Index()).o.value.clamp(0.0, 1.0)
            position = g.Position().o.position
            average = g.BlurAttribute.vector(g.Position()).o.value
            moved = g.SetPosition(geometry=state.current, selection=selected, position=position + (average - position) * amount)
        with g.Frame("3. Publish relaxed positions"):
            moved >> state.next
            state.result >> output
