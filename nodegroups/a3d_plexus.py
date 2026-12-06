from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DPlexus(CustomGeometryGroup):
    _name = "A3D_Plexus"
    _color_tag = "GEOMETRY"
    _tree_properties = {"description": "Connects nearby points into a network of mesh edges.", "default_group_node_width": 160, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        points = tree.inputs.geometry("Points", description="Points to connect")
        connectivity = tree.inputs.integer("Connectivity", 4, description="Maximum number of connections per point", min_value=0)
        mesh = tree.outputs.geometry("Mesh", description="Generated network of connections")

        with g.Frame():
            domain_size = g.DomainSize(geometry=points, component="POINTCLOUD")
            switch = g.Compare.integer.equal(domain_size.o.point_count, 0).o.result.switch.integer(domain_size.o.point_count, g.DomainSize(geometry=points).o.point_count)
        with g.Frame():
            compare = g.Compare.integer.not_equal(g.DomainSize(geometry=points, component="POINTCLOUD").o.point_count, 0)
            switch_1 = compare.o.result.switch.geometry(points, g.PointsToVertices(points=points))
        position = g.Position()
        position_1 = g.Position()
        repeat_zone = g.RepeatZone(switch)
        mesh_1 = repeat_zone.items.geometry(name="Mesh")
        vector_math = g.SampleIndex.point.vector(switch_1, position, repeat_zone.iteration).o.value.distance(position)
        sort_elements = g.SortElements.point(switch_1, sort_weight=vector_math)
        duplicate_elements = g.DuplicateElements.point(sort_elements, g.Compare.integer.equal(g.Index(), 0), connectivity)
        sample_index = g.SampleIndex.point.vector(sort_elements, position_1, duplicate_elements.o.duplicate_index + 1)
        join_geometry = g.JoinGeometry(geometry=(duplicate_elements >> g.ExtrudeMesh.vertices(offset=sample_index.o.value - position_1), mesh_1.current))
        join_geometry >> mesh_1.next
        mesh_1.result >> g.MergeByDistance() >> mesh