from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DStraightSkeletonRoof(CustomGeometryGroup):
    _name = "A3D_Straight Skeleton Roof"
    _color_tag = "GEOMETRY"
    _tree_properties = {"description": "Builds roof facets from a straight skeleton, adding roof rise to each polygon elevation independently.", "default_group_node_width": 220}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        skeleton = tree.inputs.geometry("Skeleton", description="Output of A3D_Straight Skeleton with Include Boundary enabled")
        offset = tree.inputs.float("Offset", 0.0, description="Distance in from the outline at each skeleton point. Connect the skeleton's Offset output", hide_value=True)
        facet_a = tree.inputs.integer("Facet A", 0, description="Roof facet on one side of each skeleton edge. Connect the skeleton's Facet A output", hide_value=True)
        facet_b = tree.inputs.integer("Facet B", 0, description="Roof facet on the other side of each skeleton edge. Connect the skeleton's Facet B output", hide_value=True)
        slope = tree.inputs.float("Slope", 1.0, description="Height gained per unit of distance in from the outline. 0 gives a flat roof")
        fill_mode = tree.inputs.menu("Fill Mode", description="Mode for filling in facets. Triangles produce more stable results.")
        roof = tree.outputs.geometry("Roof", description="Roof mesh at source polygon elevation plus Offset times Slope, with one facet per polygon edge")
        facet = tree.outputs.integer("Facet", description="On faces, the polygon edge the face belongs to: the index of the curve point it starts from")

        named_attribute = g.NamedAttribute.integer("roof_facet")
        split_to_instances = g.SplitToInstances.edge(skeleton, group_id=g.MeshIsland().o.island_index.edge.evaluate())
        for_each = g.ForEachGeometryElementZone(geometry=split_to_instances.o.instances, domain="INSTANCE")
        realize_instances = g.RealizeInstances(geometry=for_each.input.o.element)
        float_to_integer = g.FloatToInteger(float=g.AttributeStatistic.edge.float(realize_instances, attribute=facet_a).o.min)
        float_to_integer_1 = g.FloatToInteger(float=g.AttributeStatistic.edge.float(realize_instances, attribute=facet_a).o.max)
        with g.Frame("Fill each facet"):
            repeat_zone = g.RepeatZone(float_to_integer_1.o.integer - float_to_integer + 1)
            faces = repeat_zone.items.geometry(name="Faces")
            integer_math = repeat_zone.iteration + float_to_integer
            boolean_math = g.Compare.integer.equal(facet_a, integer_math).o.result | g.Compare.integer.equal(facet_b, integer_math)
            store_named_attribute = (
                g.SeparateGeometry.edge(realize_instances, boolean_math)
                >> g.MeshToCurve()
                >> g.FillCurve(mode=fill_mode)
                >> g.StoreNamedAttribute.face.integer(name="roof_facet", value=integer_math)
            )
            g.JoinGeometry(geometry=(store_named_attribute, faces.current)) >> faces.next
        with g.Frame("Restore elevation and roof rise within each polygon"):
            nearest = g.SampleNearest.point(realize_instances)
            rise = g.SampleIndex.point.float(realize_instances, offset, nearest).o.value * slope
            elevation = g.SampleIndex.point.vector(realize_instances, g.Position(), nearest).o.value.z
            roof_instance = for_each.generated_items.geometry(
                g.MergeByDistance(geometry=faces.result, distance=0.00001)
                >> g.SetPosition(offset=g.CombineXYZ(z=elevation + rise))
                >> g.FlipFaces(selection=g.Normal().o.normal.z < 0.0),
                "Roof",
            )
        roof_instance.output >> roof

        named_attribute >> facet

        fill_mode.default_value = "Triangles"
