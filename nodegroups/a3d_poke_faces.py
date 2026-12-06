from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DPokeFaces(CustomGeometryGroup):
    _name = "A3D_Poke Faces"
    _color_tag = "GEOMETRY"
    _tree_properties = {"description": "Splits mesh faces into triangle fans around their centers."}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        geometry = tree.inputs.geometry("Geometry", description="Geometry to poke faces on")
        geometry_1 = tree.outputs.geometry("Geometry", description="Geometry with faces poked")

        for_each = g.ForEachGeometryElementZone(geometry=geometry, domain="FACE")
        sample_index = g.SampleIndex.face.integer(for_each.input.o.element, g.CornersOfFace().o.total)
        repeat_zone = g.RepeatZone(sample_index)
        geometry_2 = repeat_zone.items.geometry(g.MeshCircle.triangles(sample_index), "Geometry")
        sample_index_1 = g.SampleIndex.point.vector(for_each.input.o.element, g.Position(), repeat_zone.iteration)
        set_position = g.SetPosition(geometry=geometry_2.current, selection=g.Compare.integer.equal(repeat_zone.iteration, g.Index().o.index.point.evaluate()), position=sample_index_1)
        set_position >> geometry_2.next
        set_position_1 = (
            geometry_2.result
            >> g.SetPosition(selection=g.Compare.integer.equal(sample_index, g.Index().o.index.point.evaluate()), position=g.SampleIndex.face.vector(for_each.input.o.element, g.Position()))
        )
        poked_face = for_each.generated_items.geometry(set_position_1, "Geometry")
        merge_by_distance = g.MergeByDistance(geometry=poked_face.output)

        merge_by_distance >> geometry_1