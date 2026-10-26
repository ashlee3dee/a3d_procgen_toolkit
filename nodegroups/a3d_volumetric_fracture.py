from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


def note(value, label):
    value.node.label = label
    return value


class A3DVolumetricFracture(CustomGeometryGroup):
    _name = "A3D_Volumetric Fracture"
    _color_tag = "GEOMETRY"
    _tree_properties = {
        "description": "Samples a mesh volume, groups samples by seeded 4D Voronoi noise and builds a convex hull for each cell. Sharp uses a regular grid; Rounded uses random volume samples. This preserves the original volumetric fracture method: pieces approximate the source and can bridge concavities. Use Cell Fracture for explicit point sites and source-preserving boolean cuts.",
        "default_group_node_width": 220,
        "node_tool_idname": "geometry.a3d_volumetric_fracture",
        "is_modifier": True,
    }

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        geometry = tree.inputs.geometry("Geometry", description="Mesh to sample as a volume; convex cell hulls approximate its shape")
        fracture_scale = tree.inputs.float("Fracture Scale", 1.0, description="Scale of the 4D Voronoi noise; larger magnitudes create smaller cells", min_value=-1000.0, max_value=1000.0)
        fracture_detail = tree.inputs.float("Fracture Detail", 2.0, description="Lacunarity of the second Voronoi octave relative to the first", min_value=0.0, max_value=1000.0)
        fracture_gap = tree.inputs.float("Fracture Gap", 0.0, description="Discard samples this close to a Voronoi boundary in normalized texture space. This is a noise threshold, not a uniform world-space gap", min_value=-10_000.0, max_value=10_000.0, subtype="DISTANCE")
        seed = tree.inputs.integer("Seed", 0, description="Seed for the Voronoi pattern; independent of the Rounded sampling seed")
        with tree.inputs.panel("Remesh"):
            remesh_mode = tree.inputs.menu("Remesh Mode", description="Sharp uses grid samples; Rounded uses random samples. Each retained sample cluster becomes a convex hull", optional_label=True)
            voxel_size = tree.inputs.float("Remesh Voxel Size", 0.01, description="Voxel size used to convert the source mesh to a volume, and the grid spacing in Sharp mode. Use a positive value", min_value=0.0, subtype="DISTANCE")
            accuracy = tree.inputs.integer("Remesh Accuracy", 3, description="Rounded sampling density is 10^Accuracy divided by Voxel Size. Ignored in Sharp mode; increasing this by one uses ten times as many samples", min_value=1, max_value=5)
            sampling_seed = tree.inputs.integer("Edge Wear Seed", 0, description="Seed for random volume samples in Rounded mode. Ignored in Sharp mode; does not change the Voronoi sites", min_value=-10000, max_value=10000)
        instances = tree.outputs.geometry("Instances", description="One convex-hull instance per retained noise cell. Small clusters can produce degenerate hulls; concave exterior details are approximated")

        with g.Frame("1. Convert the source mesh to a sampling volume"):
            volume = note(g.MeshToVolume(
                mesh=geometry, voxel_size=voxel_size, resolution_mode="Size",
                voxel_amount=16.0, interior_band_width=0.0001), "Source Volume")

        with g.Frame("2. Sample volume: regular grid or random points"):
            with g.Frame("Sharp: voxel-sized grid gives regular edges"):
                grid_samples = note(g.DistributePointsInVolume(
                    volume=volume, spacing=voxel_size, mode="Grid",
                    density=10_000_000.0, threshold=0.0001), "Grid Samples")
            with g.Frame("Rounded: density controls the sampled hull detail"):
                density = note(10.0 ** accuracy / voxel_size, "Random Sample Density")
                random_samples = note(g.DistributePointsInVolume(
                    volume=volume, density=density, seed=sampling_seed,
                    spacing=(0.01, 0.01, 0.01), threshold=0.0001), "Random Samples")
            samples = g.MenuSwitch.geometry(remesh_mode, {
                "Sharp": grid_samples, "Rounded": random_samples})

        def noise_phase():
            # Preserve the original seeded float range and constant ID exactly.
            return note(g.RandomValue.float(
                -2_147_483_600.0, 2_147_483_600.0,
                g.Integer(integer=0), seed), "Seeded Fourth Dimension")

        with g.Frame("3. Identify noise cells and exclude boundary samples"):
            with g.Frame("Cell color identifies the nearest Voronoi site"):
                cells = g.VoronoiTexture(
                    w=noise_phase(), scale=fracture_scale,
                    lacunarity=fracture_detail, detail=1.0, roughness=1.0,
                    voronoi_dimensions="4D", normalize=True)
                cell_id = note(g.HashValue.color(cells.o.color), "Noise Cell ID")
            with g.Frame("Keep samples beyond the boundary threshold"):
                boundaries = g.VoronoiTexture(
                    w=noise_phase(), scale=fracture_scale,
                    lacunarity=fracture_detail, detail=1.0, roughness=1.0,
                    voronoi_dimensions="4D", feature="DISTANCE_TO_EDGE",
                    normalize=True)
                keep = note(boundaries.o.distance > fracture_gap, "Beyond Gap?")

        with g.Frame("4. Split sample clusters and form convex pieces"):
            pieces = g.SplitToInstances.point(
                geometry=samples, selection=keep, group_id=cell_id)
            note(g.ConvexHull(geometry=pieces), "Hull per Cell Instance") >> instances

        remesh_mode.default_value = "Sharp"
