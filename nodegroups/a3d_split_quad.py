from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DSplitQuad(CustomGeometryGroup):
    _name = "A3D_Split Quad"
    _color_tag = "GEOMETRY"
    _tree_properties = {"description": "Subdivides quad faces along a chosen direction.", "default_group_node_width": 200}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        mesh = tree.inputs.geometry("Mesh", description="Mesh containing the quads to split")
        factor = tree.inputs.float("Factor", 0.5, description="How far along to split the face. 0.5 is the middle of the face", min_value=0.0, max_value=1.0, subtype="FACTOR")
        direction = tree.inputs.menu("Direction", description="Relative direction to split the face", optional_label=True)
        mesh_1 = tree.outputs.geometry("Mesh", description="Mesh with the quads split")

        evaluate_on_domain = g.Index().o.index.corner.evaluate()
        evaluate_on_domain_1 = g.Index().o.index.corner.evaluate()
        integer_math = evaluate_on_domain.modulo(4) // 2
        integer_math_1 = integer_math * 3
        with g.Frame("left"):
            integer_math_2 = evaluate_on_domain // 4 * 4
            integer_math_3 = integer_math_1 + integer_math_2
        with g.Frame("right"):
            integer_math_4 = integer_math + 1 + integer_math_2
        integer_math_5 = (evaluate_on_domain_1 + 1).modulo(4) // 2
        with g.Frame("face corner offset"):
            integer_math_6 = evaluate_on_domain_1 // 4 * 4
        with g.Frame("top"):
            integer_math_7 = integer_math_6 + integer_math_5
        with g.Frame("bottom"):
            integer_math_8 = integer_math_6 + (1 - integer_math_5 + 2)
        menu_switch = g.MenuSwitch.boolean(direction, {"Horizontal": True, "Vertical": False})
        mix = g.Mix.float(factor, b=1.0, clamp_factor=True)
        split_edges = g.SplitEdges(mesh=mesh)
        evaluate_at_index = g.Position().o.position.corner.at(menu_switch.o.output.switch.integer(integer_math_4, integer_math_8))
        mix_1 = g.Mix.vector(1.0 - mix.o.result_float, g.Position(), evaluate_at_index, blend_type="OVERLAY", clamp_factor=True)
        evaluate_at_index_1 = g.Position().o.position.corner.at(menu_switch.o.output.switch.integer(integer_math_3, integer_math_7))
        mix_2 = g.Mix.vector(mix.o.result_float, g.Position(), evaluate_at_index_1, blend_type="OVERLAY", clamp_factor=True)
        join_geometry = g.JoinGeometry(geometry=(g.SetPosition(geometry=split_edges, position=mix_2.o.result_vector), g.SetPosition(geometry=split_edges, position=mix_1.o.result_vector)))

        join_geometry >> mesh_1

        direction.default_value = "Horizontal"