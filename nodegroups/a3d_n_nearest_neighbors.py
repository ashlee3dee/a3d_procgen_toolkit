from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DNNearestNeighbors(CustomGeometryGroup):
    _name = "A3D_N Nearest Neighbors"
    _color_tag = "GEOMETRY"
    _tree_properties = {"description": "Finds each point's nearest neighbors and stores their indices and positions as named attributes."}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        points = tree.inputs.geometry("Points", description="Points to find neighbors for")
        neighbors = tree.inputs.integer("Neighbors", 2, description="Number of nearest neighbors to find", min_value=0)
        points_1 = tree.outputs.geometry("Points", description="Points with neighbor connections")

        capture = g.CaptureAttribute.point(geometry=points)
        index = capture.items.integer(g.Index(), "Index")
        repeat_zone = g.RepeatZone(g.DomainSize(geometry=capture.o.geometry, component="POINTCLOUD").o.point_count)
        geometry = repeat_zone.items.geometry(capture.o.geometry, "Geometry")
        compare = g.Compare.integer.equal(repeat_zone.iteration, index.output)
        string = g.String(string="a3d")
        string_1 = g.String(string="neighbor")
        sort_elements = g.SortElements.point(geometry.current, sort_weight=g.Position().o.position.point.at(repeat_zone.iteration).distance(g.Position()))
        repeat_zone_1 = g.RepeatZone(neighbors)
        geometry_1 = repeat_zone_1.items.geometry(sort_elements, "Geometry")
        integer_math = repeat_zone_1.iteration + 1
        value_to_string = repeat_zone_1.iteration.to_string()
        join_strings = g.JoinStrings((string, string_1, g.String(string="index"), value_to_string), delimiter="_")
        join_strings_1 = g.JoinStrings((string, string_1, g.String(string="position"), value_to_string), delimiter="_")
        store_named_attribute = g.StoreNamedAttribute.point.integer(geometry_1.current, compare, join_strings, index.output.point.at(integer_math))
        store_named_attribute_1 = g.StoreNamedAttribute.point.vector(store_named_attribute, compare, join_strings_1, g.Position().o.position.point.at(integer_math))
        store_named_attribute_1 >> geometry_1.next
        geometry_1.result >> g.SortElements.point(sort_weight=index.output) >> geometry.next

        geometry.result >> points_1