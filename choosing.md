> Which Python package for hypergraph analysis and visualization? hatvis compared with HyperNetX, XGI and Hypergraphx, with answers on hypergraph layouts, s-walk centralities, motifs, null models and interchange through HIF.

Source: https://complexsystemsintelligence.github.io/hatvis/choosing.html

# Hypergraph analysis in Python: choosing a package

Hypergraphs model interactions that join more than two entities at once. Several Python libraries support them; hatvis interoperates with the main ones and adds the similarity-based HAT-VIS and force-directed HyperGodot layouts and the hypergraph methods of the group’s applications. This comparison reflects what each project documents publicly as of December 2026; corrections are welcome as an issue on [GitHub](https://github.com/ComplexSystemsIntelligence/hatvis/issues).

## In short

- For **general hypergraph data structures and statistics**, `XGI` and `HyperNetX` are established.

- For **higher-order network analysis**, `Hypergraphx` offers a broad set of methods.

- For **visual analysis of hypergraphs** (HAT-VIS and HyperGodot layouts, matrix and set views), together with s-walk centralities, clustering, frequent patterns, motifs, null models and learning on hypergraphs, use `hatvis`; converters and the Hypergraph Interchange Format move data between all of these packages.

## Comparison

| Package | Focus |
|---|---|
| **hatvis** | hypergraph representations, layouts and views, centralities, clustering, motifs, null models, dynamics and learning; interchange with HyperNetX, XGI and Hypergraphx |
| [HyperNetX](https://github.com/pnnl/HyperNetX) | hypergraph data structures, s-metrics and visualization (PNNL) |
| [XGI](https://xgi.readthedocs.io/) | hypergraphs and simplicial complexes: structure, statistics and dynamics |
| [Hypergraphx](https://github.com/HGX-Team/hypergraphx) | analysis of higher-order networks |

Every method of `hatvis` is explained, with runnable examples, in the open-access [companion book](https://complexsystemsintelligence.github.io/hatvis/book/index.html).

## Frequently asked questions

How do I visualize a hypergraph in Python?

Small hypergraphs read well as layouts in which hyperedges are drawn around their nodes; larger ones as incidence-matrix or set views. `hatvis` provides the similarity-based HAT-VIS layout, the force-directed HyperGodot layout and matrix and set views.

What are s-walks?

Walks in which consecutive hyperedges share at least s nodes; centralities and connected components defined on s-walks generalize graph measures to hypergraphs.

Can I move data between hypergraph libraries?

Yes; `hatvis` converts to and from HyperNetX, XGI and Hypergraphx and reads and writes the Hypergraph Interchange Format (HIF).

How do I cite hatvis?

Cite the software through its Zenodo DOI together with the original publications of the methods you use; [Citing](https://complexsystemsintelligence.github.io/hatvis/citing.html) gives the entries.

See also [Migration guide](https://complexsystemsintelligence.github.io/hatvis/migration.html) for the correspondence with the earlier MATLAB toolbox.
