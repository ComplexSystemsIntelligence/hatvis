# hatvis — design contract

This document fixes the notation, the data model and the API conventions of the
package. Every module, docstring, example and book chapter follows it.

## 1. Unified notation (docstrings, documentation and the book)

| Symbol | Meaning | Code |
|---|---|---|
| $H=(V,E,w)$ | hypergraph: vertex set, family of hyperedges, hyperedge weights | `Hypergraph` |
| $n=\lvert V\rvert$, $m=\lvert E\rvert$ | number of vertices and hyperedges | `H.n_nodes`, `H.n_edges` |
| $i,j$ | vertex indices | rows of `H.incidence` |
| $e,f,g$ | hyperedges (indices) | columns of `H.incidence` |
| $\mathbf{B}=[b_{ie}]\in\mathbb{R}^{n\times m}$ | incidence matrix, $b_{ie}=1$ if $v_i\in e$ (real values: weighted or fuzzy incidence) | `H.incidence` (CSR, float) |
| $w_e$, $\mathbf{W}=\operatorname{diag}(w_e)$ | hyperedge weights | `H.weights` |
| $\lvert e\rvert = \sum_i [b_{ie}>0]$ | size (cardinality) of a hyperedge | `H.edge_sizes()` |
| $d_i = \sum_e w_e b_{ie}$ | (weighted) degree of a vertex | `H.degrees(weighted=True)` |
| $\mathbf{D}_v$, $\mathbf{D}_e$ | diagonal vertex-degree and hyperedge-size matrices | |
| $H^*$ | dual hypergraph (incidence $\mathbf{B}^\mathsf{T}$) | `H.dual()` |
| $L_s(H)$ | $s$-line graph of hyperedges, $e\sim f \iff \lvert e\cap f\rvert\ge s$ | `s_line_graph(H, s)` |
| $\mathbf{A}=\mathbf{B}\mathbf{W}\mathbf{B}^\mathsf{T}-\mathbf{D}_v$ | weighted clique-expansion adjacency | `clique_adjacency(H)` |
| $\mathbf{S}=[s_{ij}]$ | vertex similarity matrix, $s_{ij}\in[0,1]$ | `vertex_similarity(H, ...)` |
| $\boldsymbol{\Delta}=[\delta_{ij}]=\mathbf{1}-\mathbf{S}$ | dissimilarity (distance) matrix | |
| $\mathbf{y}_i\in\mathbb{R}^2$, $\mathbf{Y}$ | layout coordinates of vertex $i$ | `pos` dict `label -> (x, y)` |
| $\mathcal{T}=\{T_1,\dots,T_N\}$ | transaction database (one transaction per hyperedge) | |
| $\operatorname{supp}(X)$ | relative support of an itemset $X$ | |
| $\boldsymbol{\sigma}$ | partition (community labels) of vertices | `pandas.Series` of `int` |

Index $i,j$ always runs over vertices, $e,f,g$ over hyperedges. A vertex is
also called a node; the book says *vertex*, the code says `node` (as in
networkx, HyperNetX and XGI).

## 2. Data model

`Hypergraph` stores

* `incidence`: `scipy.sparse.csr_array` of shape `(n_nodes, n_edges)`; the
  stored values are incidence weights $b_{ie}$ (1.0 for a plain hypergraph);
* `nodes`, `edges`: lists of hashable labels (unique), positions = matrix indices;
* `weights`: `numpy.ndarray` of shape `(n_edges,)`, default 1.0;
* `node_data`, `edge_data`: `pandas.DataFrame` indexed by the labels (free
  attributes: `group`, `time`, `type`, `name`, ...).

Multi-hyperedges (repeated vertex sets) are allowed; `H.collapse()` merges them
and adds the multiplicities to the weights. Empty hyperedges are allowed, isolated
vertices are allowed. Hypergraphs are immutable in spirit: every transformation
returns a new object.

`DirectedHypergraph` stores a tail and a head incidence matrix (both `n x m`),
`TemporalHypergraph` is a `Hypergraph` whose `edge_data` has a `time` column.

## 3. API conventions

* Functions take the hypergraph as first argument: `hv.s_betweenness(H, s=2)`.
* Vertex- or edge-level results are `pandas.Series` indexed by the labels;
  tables are `pandas.DataFrame`; matrices are `numpy.ndarray` (dense, aligned
  with `H.nodes` / `H.edges`) or `scipy.sparse` arrays when stated.
* Partitions are `pandas.Series` of consecutive integers `0..k-1`.
* Randomness goes through `random_state` (`None`, `int` or `numpy.random.Generator`);
  examples use `random_state=0`.
* Optional dependencies (`hypernetx`, `xgi`, `hypergraphx`, `openpyxl`) are
  imported inside the functions that need them and raise a clear `ImportError`.
* Plotting functions are named `plot_*` (or `draw_*` for node-link drawings),
  take `ax=None`, return the `Axes`, never call `plt.show()`, and use
  `hatvis.plotting.PALETTE` (Okabe–Ito) for categorical colors.
* Layout functions are named `layout_*`, return `dict label -> numpy.ndarray(2)`.

## 4. Package layout

```
src/hatvis/
  core.py            Hypergraph, DirectedHypergraph, TemporalHypergraph
  representations.py expansions, line graphs, Laplacians, tensors, generalized/fuzzy hypergraphs
  io.py              HIF, HyperGodot, SPMF, CSV/Excel readers and writers; interop converters
  similarity.py      vertex/edge similarities, transitive closure, hypergraph distances
  metrics.py         statistics, s-walk metrics, clustering, assortativity, simpliciality
  centrality.py      degree, s-centralities, eigenvector family, PageRank, hypercoreness
  spectral.py        random walks, spectral embedding and clustering
  community.py       modularity, Louvain variants, IRMM, label propagation, co-clustering
  partition.py       min-cut hypergraph partitioning (multilevel FM)
  patterns.py        frequent/closed/maximal itemsets, rules, validated hyperedges, lattices
  motifs.py          h-motifs, node motifs
  models.py          random hypergraphs and null models
  problems.py        set cover, transversals, matching, coloring, acyclicity, directed reachability
  qfd.py             quality function deployment: hypergraph view and optimization
  dynamics.py        diffusion, consensus, contagion, random-walk simulation
  learning.py        embeddings, label propagation, simplified HGNN, hyperedge prediction
  temporal.py        snapshots, turnover, group comparison
  layout.py          layouts (similarity MDS, force-directed, radial, spectral, membership-aware)
  seriation.py       incidence-matrix seriation and bicluster detection
  interactive.py     self-contained interactive HTML viewer
  datasets.py        built-in data (QFD, ICMS wire harness, manufacturing) and generators
  plotting/          matrix, node-link, geometry, analysis plots
```
