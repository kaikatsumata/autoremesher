cmake_minimum_required(VERSION 3.12)
project(autoremesher_cli CXX C)
set(CMAKE_CXX_STANDARD 14)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
add_compile_definitions(NDEBUG _USE_MATH_DEFINES NOMINMAX)
set(SRCS src/cli_main.cpp
  src/AutoRemesher/autoremesher.cpp
  src/AutoRemesher/isotropicremesher.cpp
  thirdparty/isotropicremesher/isotropicremesher.cpp
  thirdparty/isotropicremesher/isotropichalfedgemesh.cpp
  thirdparty/isotropicremesher/axisalignedboundingboxtree.cpp
  src/AutoRemesher/parameterizer.cpp
  src/AutoRemesher/quadextractor.cpp
  src/AutoRemesher/positionkey.cpp
  src/AutoRemesher/meshseparator.cpp
  thirdparty/geogram/geogram-1.8.3/src/lib/geogram/basic/algorithm.cpp
  thirdparty/geogram/geogram-1.8.3/src/lib/geogram/basic/assert.cpp
  thirdparty/geogram/geogram-1.8.3/src/lib/geogram/basic/attributes.cpp
  thirdparty/geogram/geogram-1.8.3/src/lib/geogram/basic/b_stream.cpp
  thirdparty/geogram/geogram-1.8.3/src/lib/geogram/basic/command_line.cpp
  thirdparty/geogram/geogram-1.8.3/src/lib/geogram/basic/command_line_args.cpp
  thirdparty/geogram/geogram-1.8.3/src/lib/geogram/basic/common.cpp
  thirdparty/geogram/geogram-1.8.3/src/lib/geogram/basic/counted.cpp
  thirdparty/geogram/geogram-1.8.3/src/lib/geogram/basic/environment.cpp
  thirdparty/geogram/geogram-1.8.3/src/lib/geogram/basic/factory.cpp
  thirdparty/geogram/geogram-1.8.3/src/lib/geogram/basic/file_system.cpp
  thirdparty/geogram/geogram-1.8.3/src/lib/geogram/basic/geofile.cpp
  thirdparty/geogram/geogram-1.8.3/src/lib/geogram/basic/geometry.cpp
  thirdparty/geogram/geogram-1.8.3/src/lib/geogram/basic/line_stream.cpp
  thirdparty/geogram/geogram-1.8.3/src/lib/geogram/basic/logger.cpp
  thirdparty/geogram/geogram-1.8.3/src/lib/geogram/basic/numeric.cpp
  thirdparty/geogram/geogram-1.8.3/src/lib/geogram/basic/packed_arrays.cpp
  thirdparty/geogram/geogram-1.8.3/src/lib/geogram/basic/process.cpp
  thirdparty/geogram/geogram-1.8.3/src/lib/geogram/basic/process_unix.cpp
  thirdparty/geogram/geogram-1.8.3/src/lib/geogram/basic/progress.cpp
  thirdparty/geogram/geogram-1.8.3/src/lib/geogram/basic/quaternion.cpp
  thirdparty/geogram/geogram-1.8.3/src/lib/geogram/basic/stopwatch.cpp
  thirdparty/geogram/geogram-1.8.3/src/lib/geogram/basic/string.cpp
  thirdparty/geogram/geogram-1.8.3/src/lib/geogram/bibliography/bibliography.cpp
  thirdparty/geogram/geogram-1.8.3/src/lib/geogram/bibliography/embedded_references.cpp
  thirdparty/geogram/geogram-1.8.3/src/lib/geogram/delaunay/LFS.cpp
  thirdparty/geogram/geogram-1.8.3/src/lib/geogram/delaunay/delaunay.cpp
  thirdparty/geogram/geogram-1.8.3/src/lib/geogram/delaunay/delaunay_2d.cpp
  thirdparty/geogram/geogram-1.8.3/src/lib/geogram/delaunay/delaunay_3d.cpp
  thirdparty/geogram/geogram-1.8.3/src/lib/geogram/delaunay/delaunay_nn.cpp
  thirdparty/geogram/geogram-1.8.3/src/lib/geogram/delaunay/delaunay_tetgen.cpp
  thirdparty/geogram/geogram-1.8.3/src/lib/geogram/delaunay/delaunay_triangle.cpp
  thirdparty/geogram/geogram-1.8.3/src/lib/geogram/delaunay/parallel_delaunay_3d.cpp
  thirdparty/geogram/geogram-1.8.3/src/lib/geogram/delaunay/periodic.cpp
  thirdparty/geogram/geogram-1.8.3/src/lib/geogram/delaunay/periodic_delaunay_3d.cpp
  thirdparty/geogram/geogram-1.8.3/src/lib/geogram/image/colormap.cpp
  thirdparty/geogram/geogram-1.8.3/src/lib/geogram/image/image.cpp
  thirdparty/geogram/geogram-1.8.3/src/lib/geogram/image/image_library.cpp
  thirdparty/geogram/geogram-1.8.3/src/lib/geogram/image/image_rasterizer.cpp
  thirdparty/geogram/geogram-1.8.3/src/lib/geogram/image/image_serializer.cpp
  thirdparty/geogram/geogram-1.8.3/src/lib/geogram/image/image_serializer_pgm.cpp
  thirdparty/geogram/geogram-1.8.3/src/lib/geogram/image/image_serializer_stb.cpp
  thirdparty/geogram/geogram-1.8.3/src/lib/geogram/image/image_serializer_xpm.cpp
  thirdparty/geogram/geogram-1.8.3/src/lib/geogram/image/morpho_math.cpp
  thirdparty/geogram/geogram-1.8.3/src/lib/geogram/mesh/mesh.cpp
  thirdparty/geogram/geogram-1.8.3/src/lib/geogram/mesh/mesh_AABB.cpp
  thirdparty/geogram/geogram-1.8.3/src/lib/geogram/mesh/mesh_fill_holes.cpp
  thirdparty/geogram/geogram-1.8.3/src/lib/geogram/mesh/mesh_frame_field.cpp
  thirdparty/geogram/geogram-1.8.3/src/lib/geogram/mesh/mesh_geometry.cpp
  thirdparty/geogram/geogram-1.8.3/src/lib/geogram/mesh/mesh_halfedges.cpp
  thirdparty/geogram/geogram-1.8.3/src/lib/geogram/mesh/mesh_io.cpp
  thirdparty/geogram/geogram-1.8.3/src/lib/geogram/mesh/mesh_partition.cpp
  thirdparty/geogram/geogram-1.8.3/src/lib/geogram/mesh/mesh_preprocessing.cpp
  thirdparty/geogram/geogram-1.8.3/src/lib/geogram/mesh/mesh_reorder.cpp
  thirdparty/geogram/geogram-1.8.3/src/lib/geogram/mesh/mesh_repair.cpp
  thirdparty/geogram/geogram-1.8.3/src/lib/geogram/mesh/mesh_topology.cpp
  thirdparty/geogram/geogram-1.8.3/src/lib/geogram/numerics/expansion_nt.cpp
  thirdparty/geogram/geogram-1.8.3/src/lib/geogram/numerics/lbfgs_optimizers.cpp
  thirdparty/geogram/geogram-1.8.3/src/lib/geogram/numerics/matrix_util.cpp
  thirdparty/geogram/geogram-1.8.3/src/lib/geogram/numerics/multi_precision.cpp
  thirdparty/geogram/geogram-1.8.3/src/lib/geogram/numerics/optimizer.cpp
  thirdparty/geogram/geogram-1.8.3/src/lib/geogram/numerics/predicates.cpp
  thirdparty/geogram/geogram-1.8.3/src/lib/geogram/parameterization/mesh_global_param.cpp
  thirdparty/geogram/geogram-1.8.3/src/lib/geogram/points/co3ne.cpp
  thirdparty/geogram/geogram-1.8.3/src/lib/geogram/points/colocate.cpp
  thirdparty/geogram/geogram-1.8.3/src/lib/geogram/points/kd_tree.cpp
  thirdparty/geogram/geogram-1.8.3/src/lib/geogram/points/nn_search.cpp
  thirdparty/geogram/geogram-1.8.3/src/lib/geogram/points/principal_axes.cpp
  thirdparty/geogram/geogram-1.8.3/src/lib/geogram/voronoi/CVT.cpp
  thirdparty/geogram/geogram-1.8.3/src/lib/geogram/voronoi/RVD.cpp
  thirdparty/geogram/geogram-1.8.3/src/lib/geogram/voronoi/RVD_callback.cpp
  thirdparty/geogram/geogram-1.8.3/src/lib/geogram/voronoi/RVD_mesh_builder.cpp
  thirdparty/geogram/geogram-1.8.3/src/lib/geogram/voronoi/convex_cell.cpp
  thirdparty/geogram/geogram-1.8.3/src/lib/geogram/voronoi/generic_RVD_cell.cpp
  thirdparty/geogram/geogram-1.8.3/src/lib/geogram/voronoi/generic_RVD_polygon.cpp
  thirdparty/geogram/geogram-1.8.3/src/lib/geogram/voronoi/integration_simplex.cpp
  thirdparty/geogram/geogram-1.8.3/src/lib/exploragram/hexdom/basic.cpp
  thirdparty/geogram/geogram-1.8.3/src/lib/exploragram/hexdom/frame.cpp
  thirdparty/geogram/geogram-1.8.3/src/lib/exploragram/hexdom/spherical_harmonics_l4.cpp
  thirdparty/geogram/geogram-1.8.3/src/lib/exploragram/hexdom/polygon.cpp
  thirdparty/geogram/geogram-1.8.3/src/lib/exploragram/hexdom/quad_cover.cpp
  thirdparty/geogram/geogram-1.8.3/src/lib/geogram/NL/nl_api.c
  thirdparty/geogram/geogram-1.8.3/src/lib/geogram/NL/nl_matrix.c
  thirdparty/geogram/geogram-1.8.3/src/lib/geogram/NL/nl_context.c
  thirdparty/geogram/geogram-1.8.3/src/lib/geogram/NL/nl_blas.c
  thirdparty/geogram/geogram-1.8.3/src/lib/geogram/NL/nl_arpack.c
  thirdparty/geogram/geogram-1.8.3/src/lib/geogram/NL/nl_iterative_solvers.c
  thirdparty/geogram/geogram-1.8.3/src/lib/geogram/NL/nl_preconditioners.c
  thirdparty/geogram/geogram-1.8.3/src/lib/geogram/NL/nl_os.c
  src/AutoRemesher/nl_ext_stubs.c
  thirdparty/geogram/geogram-1.8.3/src/lib/geogram/third_party/libMeshb/sources/libmeshb7.c
  thirdparty/geogram/geogram-1.8.3/src/lib/geogram/third_party/rply/rply.c
)
add_executable(autoremesher-cli ${SRCS})
target_include_directories(autoremesher-cli PRIVATE
  cli_shim src include thirdparty/eigen thirdparty/isotropicremesher
  thirdparty/geogram/geogram-1.8.3/src/lib
  thirdparty/geogram/geogram-1.8.3/src/lib/geogram/third_party/libMeshb/sources
  thirdparty/geogram
  thirdparty/geogram/geogram-1.8.3/src/lib/geogram/NL)
find_library(TBB_LIB tbb)
target_link_libraries(autoremesher-cli ${TBB_LIB} z dl pthread)
