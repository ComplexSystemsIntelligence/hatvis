Migration guide
===============

Coming from **HAT-VIS** (MATLAB): the incidence matrix becomes a
:class:`hatvis.Hypergraph` (``Hypergraph.from_incidence(IM)``); the
barycentric sorting loops are :func:`hatvis.seriate`; the weighted Jaccard
similarity and its max-product closure are :func:`hatvis.vertex_similarity`
(``transitive=True``); ``cmdscale`` is :func:`hatvis.layout_similarity`; the
spanning-tree hyperedges are :func:`hatvis.plotting.draw_hatvis`.

Coming from **HyperGodot**: input files are read and written with
:func:`hatvis.io.read_hypergodot` and :func:`hatvis.io.write_hypergodot`; the
force-directed layout with the same parameters is :func:`hatvis.layout_force`;
convex-hull hyperedges, line styles by group, line widths by weight and the
vertex filter are arguments of :func:`hatvis.plotting.draw_hypergraph`
(``style="hull"``, ``group=``, ``width_by=``, ``highlight=``); the interactive
window is :func:`hatvis.to_html`.

Coming from **HyperNetX, XGI or Hypergraphx**: convert with the functions
``to_*`` / ``from_*`` of :mod:`hatvis.io` or exchange HIF files
(:func:`hatvis.io.write_hif`, :func:`hatvis.io.read_hif`).

Appendix B of the :doc:`book <book>` gives complete tables.
