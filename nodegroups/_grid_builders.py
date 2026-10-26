"""Typed authoring helpers; nodes are created inline in the caller's tree."""
from nodebpy import geometry as g
from .a3d_coordinate_of_grid_index import A3DCoordinateOfGridIndex
from .a3d_index_of_grid_coordinate import A3DIndexOfGridCoordinate


def build_grid_neighbors(tree, data_type):
    resolution = tree.inputs.integer("Resolution", 3, description="Vertices per side of a square Y-fast Blender grid", min_value=2, max_value=1000)
    value = getattr(tree.inputs, data_type)("Value", description="Point-domain field to sample at the eight neighboring grid vertices", hide_value=True)
    index = tree.inputs.integer("Index", 0, description="Index of the center cell", optional_label=True, hide_value=True, default_input="INDEX")
    # Keep the public socket order used by the fluid solver.
    with g.Frame("1. Decode the grid center once"):
        center = A3DCoordinateOfGridIndex(Resolution=resolution, Index=index)
    for column, dx in enumerate((-1, 0, 1), 1):
        with tree.outputs.panel("Column " + str(column)):
            for row, dy in enumerate((1, 0, -1), 1):
                if dx == 0 and dy == 0:
                    continue
                output = getattr(tree.outputs, data_type)("Row " + str(row), description=f"Offset ({dx}, {dy}) from the center; zero outside the square grid")
                with g.Frame(f"2.{column}.{row}. Sample offset ({dx}, {dy}); zero outside"):
                    neighbor = A3DIndexOfGridCoordinate(Resolution=resolution, X=center.o.x + dx, Y=center.o.y + dy)
                    sample = value.point.at(neighbor.o.index)
                    getattr(neighbor.o.in_bounds.switch, data_type)(true=sample) >> output
