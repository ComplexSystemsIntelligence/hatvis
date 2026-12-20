> Coming from HAT-VIS (MATLAB): the incidence matrix becomes a hatvis.Hypergraph (Hypergraph.from_incidence(IM)); the barycentric sorting loops are hatvis.seriate();

Source: https://complexsystemsintelligence.github.io/hatvis/migration.html

# Migration guide

Coming from **HAT-VIS** (MATLAB): the incidence matrix becomes a `hatvis.Hypergraph` (`Hypergraph.from_incidence(IM)`); the barycentric sorting loops are `hatvis.seriate()`; the weighted Jaccard similarity and its max-product closure are `hatvis.vertex_similarity()` (`transitive=True`); `cmdscale` is `hatvis.layout_similarity()`; the spanning-tree hyperedges are [`hatvis.plotting.draw_hatvis()`](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.plotting.draw_hatvis.html#hatvis.plotting.draw_hatvis).

Coming from **HyperGodot**: input files are read and written with [`hatvis.io.read_hypergodot()`](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.io.read_hypergodot.html#hatvis.io.read_hypergodot) and [`hatvis.io.write_hypergodot()`](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.io.write_hypergodot.html#hatvis.io.write_hypergodot); the force-directed layout with the same parameters is `hatvis.layout_force()`; convex-hull hyperedges, line styles by group, line widths by weight and the vertex filter are arguments of [`hatvis.plotting.draw_hypergraph()`](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.plotting.draw_hypergraph.html#hatvis.plotting.draw_hypergraph) (`style="hull"`, `group=`, `width_by=`, `highlight=`); the interactive window is `hatvis.to_html()`.

Coming from **HyperNetX, XGI or Hypergraphx**: convert with the functions `to_*` / `from_*` of [`hatvis.io`](https://complexsystemsintelligence.github.io/hatvis/api/io.html#module-hatvis.io) or exchange HIF files ([`hatvis.io.write_hif()`](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.io.write_hif.html#hatvis.io.write_hif), [`hatvis.io.read_hif()`](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.io.read_hif.html#hatvis.io.read_hif)).

Appendix B of the [book](https://complexsystemsintelligence.github.io/hatvis/book.html) gives complete tables.
