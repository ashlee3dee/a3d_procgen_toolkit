from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DMeshToLattice(CustomGeometryGroup):
    _name = "A3D_Mesh to Lattice"
    _color_tag = "GEOMETRY"
    _tree_properties = {"description": "Converts a mesh into a repeating lattice-cell structure.", "default_group_node_width": 220, "node_tool_idname": "geometry.a3d_mesh_to_lattice", "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        mesh = tree.inputs.geometry("Mesh", description="Mesh to convert")
        cell_type = tree.inputs.menu("Cell Type", description="Type of cell to use for each lattice element", optional_label=True)
        cell_object = tree.inputs.object("Cell Object", description="Object used as the lattice cell, must be exactly 1m³")
        cell_size = tree.inputs.float("Cell Size", 0.1, description="Size of each lattice cell", min_value=0.01, subtype="DISTANCE")
        interior_band_width = tree.inputs.float("Interior Band Width", 0.2, description="Width of the gradient inside of the mesh", min_value=0.0001, subtype="DISTANCE")
        mesh_1 = tree.outputs.geometry("Mesh", description="Lattice generated from the mesh")

        with g.Frame("Lattice Cell Instnace"):
            cube = g.Cube(size=cell_size)
            with g.Frame():
                dual_mesh = g.DualMesh(mesh=cube)
            with g.Frame():
                extrude_mesh = g.ExtrudeMesh(mesh=cube, offset_scale=0.0)
                merge_by_distance = (
                    extrude_mesh
                    >> g.ScaleElements.face(selection=extrude_mesh.o.top, scale=0.0)
                    >> g.MergeByDistance()
                )
            with g.Frame():
                merge_by_distance_1 = g.MergeByDistance(geometry=g.JoinGeometry(geometry=(merge_by_distance, dual_mesh)))
            vector_math = g.Position().o.position * -1.0
            with g.Frame():
                extrude_mesh_1 = g.ExtrudeMesh.vertices(cube, offset=vector_math)
                merge_by_distance_2 = (
                    extrude_mesh_1
                    >> g.ScaleElements.face(selection=extrude_mesh_1.o.top, scale=0.0)
                    >> g.MergeByDistance()
                )
            delete_geometry = (
                g.MenuSwitch.geometry(cell_type, {"Cubic": cube, "Face Centered Cubic": merge_by_distance, "Body Centered Cubic": merge_by_distance_2, "Fully Connected": merge_by_distance_1, "Object": g.ObjectInfo(object=cell_object).o.geometry})
                >> g.DeleteGeometry.only_faces(domain="FACE")
            )
        with g.Frame():
            distribute_points_in_volume = (
                mesh
                >> g.MeshToVolume(voxel_size=cell_size, interior_band_width=interior_band_width, resolution_mode="Size")
                >> g.DistributePointsInVolume(spacing=cell_size, mode="Grid", threshold=0.0)
            )
        (
            distribute_points_in_volume
            >> g.InstanceOnPoints(instance=delete_geometry)
            >> g.RealizeInstances(realize_to_point_domain=True)
            >> g.MergeByDistance()
            >> g.SortElements.point(group_id=g.MeshIsland().o.island_index, sort_weight=g.RandomValue.float())
            >> mesh_1
        )

        cell_type.default_value = "Cubic"