from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from .a3d_inside_prism import A3DInsidePrism


class A3DOctree(CustomGeometryGroup):
    _name = "A3D_Octree"
    _color_tag = "GEOMETRY"
    _tree_properties = {"description": "Organizes a point cloud into a hierarchical subdivision of cubic cells.", "default_group_node_width": 160, "node_tool_idname": "geometry.a3d_octree", "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        points = tree.inputs.geometry("Points", description="Points to subdivide")
        iterations = tree.inputs.integer("Iterations", 1, description="Number of subdivision levels", min_value=0)
        min = tree.inputs.vector("Min", (-1.0, -1.0, -1.0), description="Minimum corner of the bounds")
        max = tree.inputs.vector("Max", (1.0, 1.0, 1.0), description="Maximum corner of the bounds")
        geometry = tree.outputs.geometry("Geometry", description="Generated octree geometry")

        with g.Frame("set up initial cell"):
            points_to_vertices = (
                g.Points()
                >> g.StoreNamedAttribute.point.integer(name="depth")
                >> g.StoreNamedAttribute.point.vector(name="size", value=(min - max) * (0.5, 0.5, 0.5))
                >> g.StoreNamedAttribute.point.boolean(name="contains point", value=g.DomainSize(geometry=points, component="POINTCLOUD").o.point_count > 0)
                >> g.PointsToVertices()
            )
        with g.Frame("check if point in cell bounding box"):
            named_attribute = g.NamedAttribute.vector("size")
            vector = named_attribute.o.attribute * 2.0
            vector_math = g.Position().o.position - named_attribute.o.attribute
            a3d_inside_prism = A3DInsidePrism(Position=g.SampleIndex.point.vector(points, g.Position(), g.SampleNearest.point(points)), A=vector_math, B=vector_math + g.CombineXYZ(x=vector.x), C=vector_math + g.CombineXYZ(y=vector.y), D=vector_math + g.CombineXYZ(z=vector.z))
        repeat_zone = g.RepeatZone(iterations)
        network = repeat_zone.items.geometry(points_to_vertices, "Network")
        points_1 = repeat_zone.items.geometry(points, "Points")
        with g.Frame():
            compare = g.Compare.integer.equal(repeat_zone.iteration, g.NamedAttribute.integer("depth").o.attribute)
            boolean_math = compare.o.result & g.NamedAttribute.boolean("contains point").o.attribute
        store_named_attribute = g.StoreNamedAttribute.point.boolean(network.current, name="center", value=boolean_math)
        with g.Frame("extrude new cell edges"):
            repeat_zone_1 = g.RepeatZone(8)
            depth = repeat_zone_1.items.integer(name="Depth")
            points_2 = repeat_zone_1.items.geometry(store_named_attribute, "Points")
            top = repeat_zone_1.items.boolean(name="Top")
            vector_math_1 = g.NamedAttribute.vector("size").o.attribute * g.SampleIndex.point.vector(g.Cube(), g.Position(), depth.current)
            extrude_mesh = g.ExtrudeMesh.vertices(points_2.current, g.NamedAttribute.boolean("center").o.attribute, vector_math_1)
            store_named_attribute_1 = (
                extrude_mesh
                >> g.StoreNamedAttribute.point.boolean(selection=extrude_mesh.o.top, name="center")
            )
            depth.current + 1.0 >> depth.next
            store_named_attribute_1 >> points_2.next
            (extrude_mesh.o.top | top.current) >> top.next
        with g.Frame("update cell depth, check for points, scale bounds"):
            store_named_attribute_2 = (
                g.StoreNamedAttribute.point.vector(points_2.result, top.result, "size", g.NamedAttribute.vector("size").o.attribute * 0.5)
                >> g.StoreNamedAttribute.point.boolean(selection=top.result, name="contains point", value=a3d_inside_prism)
                >> g.StoreNamedAttribute.point.integer(selection=top.result, name="depth", value=g.NamedAttribute.integer("depth").o.attribute + 1.0)
                >> g.StoreNamedAttribute.point.integer(name="points")
            )
        store_named_attribute_2 >> network.next
        points_1.current >> points_1.next

        network.result >> geometry