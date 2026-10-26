from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DPolarDecomposition(CustomGeometryGroup):
    _name = "A3D_Polar Decomposition"
    _color_tag = "CONVERTER"
    _tree_properties = {"description": "Decomposes a matrix's linear transform into rotation and symmetric stretch."}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        matrix = tree.inputs.matrix("Matrix", description="Matrix to decompose; only the upper 3x3 part is used")
        rotation_matrix = tree.outputs.matrix("Rotation Matrix", description="Orthogonal factor R of the polar decomposition")
        stretch = tree.outputs.matrix("Stretch", description="Symmetric positive semi-definite factor P, so that Matrix = R x P")
        rotation = tree.outputs.rotation("Rotation", description="Rotation factor R as a rotation")

        matrix_svd = matrix.svd()
        combine_matrix = g.CombineMatrix(column_1_row_1=matrix_svd.s.x, column_2_row_2=matrix_svd.s.y, column_3_row_3=matrix_svd.s.z)
        transpose_matrix = matrix_svd.v.transpose()
        multiply_matrices = g.MultiplyMatrices(matrix=matrix_svd.u, matrix_001=transpose_matrix)
        multiply_matrices_1 = g.MultiplyMatrices(matrix=g.MultiplyMatrices(matrix=matrix_svd.v, matrix_001=combine_matrix), matrix_001=transpose_matrix)

        multiply_matrices >> rotation_matrix
        multiply_matrices_1 >> stretch
        multiply_matrices.o.matrix.rotation >> rotation