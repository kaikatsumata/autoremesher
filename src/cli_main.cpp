// 非Qt CLI: AutoRemesher core を直接叩く。Qt/MainWindow は使わない。
// パラメータ既定・マッピングは upstream の GUI/headless 経路
// （mainwindow.cpp:751-753 / quadmeshgenerator.cpp:59-66）に一致させる。
#include <geogram/basic/common.h>
#include <AutoRemesher/AutoRemesher>
#include <AutoRemesher/Vector3>
#include <vector>
#include <string>
#include <iostream>
#include <fstream>
#include <chrono>
#include <cstring>
#define TINYOBJLOADER_IMPLEMENTATION
#include "tiny_obj_loader.h"

namespace {
void onProgress(void*, float p, const char* status) {
    std::cerr << "[autoremesher-cli] " << int(p * 100) << "% " << (status ? status : "") << "\n";
}
const char* argValue(int argc, char** argv, const char* key) {
    for (int i = 1; i + 1 < argc; ++i) if (std::strcmp(argv[i], key) == 0) return argv[i + 1];
    return nullptr;
}
}

int main(int argc, char** argv) {
    const char* inPath  = argValue(argc, argv, "-i");
    if (!inPath) inPath = argValue(argc, argv, "--input");
    const char* outPath = argValue(argc, argv, "-o");
    if (!outPath) outPath = argValue(argc, argv, "--output");
    if (!inPath || !outPath) { std::cerr << "Error: -i and -o required\n"; return 1; }

    const char* reportPath    = argValue(argc, argv, "--report");
    const char* sTargetQuads  = argValue(argc, argv, "--target-quads");
    const char* sEdgeScaling  = argValue(argc, argv, "--edge-scaling");
    const char* sSharpEdge    = argValue(argc, argv, "--sharp-edge");
    const char* sSmoothNormal = argValue(argc, argv, "--smooth-normal");
    const char* sAdaptivity   = argValue(argc, argv, "--adaptivity");

    // 既定値は main.cpp HeadlessParams（targetQuads=50000, edgeScaling=1.0,
    // sharp=90, smooth=0, adaptivity=1.0）に一致させる。
    size_t targetQuads  = sTargetQuads  ? (size_t)std::stoul(sTargetQuads) : 50000;
    double edgeScaling  = sEdgeScaling  ? std::stod(sEdgeScaling)  : 1.0;
    double sharpEdge    = sSharpEdge    ? std::stod(sSharpEdge)    : 90.0;
    double smoothNormal = sSmoothNormal ? std::stod(sSmoothNormal) : 0.0;
    double adaptivity   = sAdaptivity   ? std::stod(sAdaptivity)   : 1.0;

    tinyobj::attrib_t attrib;
    std::vector<tinyobj::shape_t> shapes;
    std::vector<tinyobj::material_t> materials;
    std::string warn, err;
    if (!tinyobj::LoadObj(&attrib, &shapes, &materials, &warn, &err, inPath)) {
        std::cerr << "Error: failed to load " << inPath << ": " << err << "\n"; return 1;
    }
    std::vector<AutoRemesher::Vector3> vertices;
    vertices.reserve(attrib.vertices.size() / 3);
    for (size_t i = 0; i + 2 < attrib.vertices.size(); i += 3)
        vertices.push_back(AutoRemesher::Vector3(attrib.vertices[i], attrib.vertices[i+1], attrib.vertices[i+2]));
    std::vector<std::vector<size_t>> triangles;
    for (const auto& sh : shapes) {
        size_t off = 0;
        for (size_t f = 0; f < sh.mesh.num_face_vertices.size(); ++f) {
            int fv = sh.mesh.num_face_vertices[f];
            if (fv == 3) triangles.push_back({
                (size_t)sh.mesh.indices[off+0].vertex_index,
                (size_t)sh.mesh.indices[off+1].vertex_index,
                (size_t)sh.mesh.indices[off+2].vertex_index});
            off += fv;
        }
    }

    GEO::initialize();
    AutoRemesher::AutoRemesher remesher(vertices, triangles);
    // upstream: scaling は常に設定（core 既定 0.0 だと degenerate）、triCount = quads*2。
    remesher.setScaling(edgeScaling);
    remesher.setTargetTriangleCount(targetQuads * 2);
    remesher.setGradientAdaptivity(adaptivity);
    remesher.setSharpEdgeDegrees(sharpEdge);
    remesher.setSmoothNormalDegrees(smoothNormal);
    remesher.setProgressHandler(onProgress);

    auto t0 = std::chrono::steady_clock::now();
    if (!remesher.remesh()) { std::cerr << "Error: remesh failed\n"; return 1; }
    double elapsed = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();

    const auto& V = remesher.remeshedVertices();
    const auto& Q = remesher.remeshedQuads();

    std::ofstream os(outPath);
    if (!os) { std::cerr << "Error: cannot write " << outPath << "\n"; return 1; }
    for (const auto& p : V) os << "v " << p[0] << " " << p[1] << " " << p[2] << "\n";
    size_t quads = 0, nonQuads = 0;
    for (const auto& face : Q) {
        os << "f";
        for (size_t idx : face) os << " " << (idx + 1);
        os << "\n";
        (face.size() == 4 ? quads : nonQuads)++;
    }
    os.close();

    std::cout << "=== AutoRemesher Report ===\n"
              << "quads: " << quads << "\nnon-quads: " << nonQuads
              << "\nvertices: " << V.size() << "\ntime: " << elapsed << "\n";
    if (reportPath) {
        std::ofstream rp(reportPath);
        rp << "AutoRemesher Report\nquads: " << quads << "\nnon-quads: " << nonQuads
           << "\nvertices: " << V.size() << "\ntime: " << elapsed << "\n";
    }
    return 0;
}
