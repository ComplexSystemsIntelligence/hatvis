"""Generate docs/api/*.rst (autosummary stubs) from the public API of every module."""

from __future__ import annotations

import importlib
import inspect
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent / "api"
ROOT.mkdir(exist_ok=True)

SECTIONS = [
    ("hatvis.core", "Hypergraph data structures", "Undirected (multi-, weighted, fuzzy), directed and temporal hypergraphs."),
    ("hatvis.representations", "Expansions, matrices and tensors", "Clique and star expansions, s-line graphs, Laplacians, adjacency tensors, uniform layers, simplicial closure."),
    ("hatvis.io", "Interchange formats and converters", "HIF, HyperGodot, SPMF, CSV and Excel; converters to and from HyperNetX, XGI and Hypergraphx."),
    ("hatvis.similarity", "Similarity", "Weighted Jaccard and other profile similarities, transitive closure, hypergraph distances."),
    ("hatvis.layout", "Layouts", "Similarity (HAT-VIS), force-directed (HyperGodot), membership-aware, circular, radial, spectral and bipartite layouts; layout quality."),
    ("hatvis.seriation", "Seriation and biclusters", "Barycentric, correspondence and hierarchical seriation; biclusters of the incidence matrix."),
    ("hatvis.metrics", "Structural statistics", "Distributions, s-walk connectivity, clustering coefficients, assortativity, nestedness, simpliciality."),
    ("hatvis.centrality", "Centrality", "Degree, s-centralities, clique/Z/H-eigenvector and nonlinear node-edge centralities, PageRank, hyper-cores."),
    ("hatvis.spectral", "Random walks and spectra", "Transition matrices, stationary distributions, spectral embedding and clustering."),
    ("hatvis.community", "Communities", "Strict hypergraph modularity, hypergraph Louvain, Louvain on projections, label propagation, co-clustering."),
    ("hatvis.partition", "Partitioning", "Cut metrics, Fiduccia-Mattheyses bisection, recursive bisection, normalized cut."),
    ("hatvis.patterns", "Frequent patterns", "Eclat and Apriori, closed and maximal itemsets, association rules, ARHP weights, validated hyperedges, lattices, formal concepts."),
    ("hatvis.motifs", "Motifs", "h-motifs, node motifs of order three, motif z-scores."),
    ("hatvis.models", "Random hypergraph models", "Uniform, size-preserving, Chung-Lu, configuration model, planted partition, temporal."),
    ("hatvis.problems", "Combinatorial problems", "Set cover, hitting set, minimal transversals, matching, coloring, acyclicity and join trees, conformality, Helly property, directed hyperpaths."),
    ("hatvis.qfd", "Quality function deployment", "QFD hypergraphs, technical importance, MILP selection, minimum-cost assignment."),
    ("hatvis.dynamics", "Dynamics", "Diffusion, nonlinear group consensus, threshold contagion, random walks."),
    ("hatvis.learning", "Learning", "Label spreading, simplified hypergraph neural network, hyperedge prediction."),
    ("hatvis.temporal", "Temporal and comparative analysis", "Turnover, persistence, differences, group statistics."),
    ("hatvis.interactive", "Interactive viewer", "Self-contained HTML viewer of a hypergraph."),
    ("hatvis.datasets", "Data sets", "The example data sets of the book and of the papers integrated into the toolbox."),
    ("hatvis.plotting", "Plotting", "Node-link drawings, matrix views (incidence, PAOH, UpSet, house of quality) and analysis plots."),
]


def kind(obj):
    if inspect.isclass(obj):
        return "class"
    if callable(obj):
        return "function"
    return "data"


def main():
    index = ["API reference", "=" * 13, "", "The public API of ``hatvis`` by module. Every function takes the hypergraph as its first argument and returns pandas objects indexed by the labels; the notation of the docstrings is the one of the :doc:`book <../book>`.", "", ".. toctree::", "   :maxdepth: 1", ""]
    for modname, title, blurb in SECTIONS:
        mod = importlib.import_module(modname)
        names = list(getattr(mod, "__all__", []))
        classes = [n for n in names if kind(getattr(mod, n)) == "class"]
        funcs = [n for n in names if kind(getattr(mod, n)) == "function"]
        data = [n for n in names if kind(getattr(mod, n)) == "data"]
        slug = modname.split(".")[-1]
        lines = [f"``{modname}``", "=" * (len(modname) + 4), "", f".. currentmodule:: {modname}", "", f".. automodule:: {modname}", "   :no-members:", "", blurb, ""]
        for heading, items, tmpl in [("Classes", classes, "autosummary/class.rst"), ("Functions", funcs, "autosummary/function.rst"), ("Constants", data, None)]:
            if not items:
                continue
            lines += [heading, "-" * len(heading), "", ".. autosummary::", "   :toctree: generated/"]
            if tmpl:
                lines.append(f"   :template: {tmpl}")
            lines.append("")
            lines += [f"   {n}" for n in items]
            lines.append("")
        (ROOT / f"{slug}.rst").write_text("\n".join(lines))
        index.append(f"   {slug}")
    (ROOT / "index.rst").write_text("\n".join(index) + "\n")
    print("api pages written")


if __name__ == "__main__":
    main()
