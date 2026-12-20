> Core data structures: Hypergraph, DirectedHypergraph and TemporalHypergraph. A hypergraph H=(V,E,w) is stored through its incidence matrix B∈mathbbR^n× m (rows: vertices, columns: hyperedges), the hyperedge weights w_e and two…

Source: https://complexsystemsintelligence.github.io/hatvis/api/core.html

# `hatvis.core`

Core data structures: [`Hypergraph`](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.core.Hypergraph.html#hatvis.core.Hypergraph), [`DirectedHypergraph`](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.core.DirectedHypergraph.html#hatvis.core.DirectedHypergraph) and [`TemporalHypergraph`](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.core.TemporalHypergraph.html#hatvis.core.TemporalHypergraph).

A hypergraph $H=(V,E,w)$ is stored through its incidence matrix $\mathbf{B}\in\mathbb{R}^{n\times m}$ (rows: vertices, columns: hyperedges), the hyperedge weights $w_e$ and two attribute tables.

Undirected (multi-, weighted, fuzzy), directed and temporal hypergraphs.

## Classes

| [`Hypergraph`](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.core.Hypergraph.html#hatvis.core.Hypergraph)([edges, nodes, weights, ...]) | Undirected (multi-, weighted, fuzzy) hypergraph. |
|---|---|
| [`DirectedHypergraph`](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.core.DirectedHypergraph.html#hatvis.core.DirectedHypergraph)(arcs, *[, nodes, ...]) | Directed hypergraph: every hyperarc $e=(T(e),\,H(e))$ has a tail and a head set. |
| [`TemporalHypergraph`](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.core.TemporalHypergraph.html#hatvis.core.TemporalHypergraph)([edges, times]) | Hypergraph whose hyperedges carry a time stamp (or any ordered group label). |
