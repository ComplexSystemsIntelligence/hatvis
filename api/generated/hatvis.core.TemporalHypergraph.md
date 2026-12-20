> Hypergraph whose hyperedges carry a time stamp (or any ordered group label). Hyperedges (repeated vertex sets at different times are separate hyperedges).

Source: https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.core.TemporalHypergraph.html

# hatvis.core.TemporalHypergraph

classhatvis.core.TemporalHypergraph(*edges=None*, *times=None*, ***kwargs*)[[source]](https://complexsystemsintelligence.github.io/hatvis/_modules/hatvis/core.html#TemporalHypergraph)

Bases: [`Hypergraph`](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.core.Hypergraph.html#hatvis.core.Hypergraph)

Hypergraph whose hyperedges carry a time stamp (or any ordered group label).

Parameters:

**edges**[`list`](https://docs.python.org/3/builtins/stdtypes.html#list)`of``iterables`

Hyperedges (repeated vertex sets at different times are separate hyperedges).

**times**[sequence](https://docs.python.org/3/glossary.html#term-sequence)

One time stamp per hyperedge (numbers, dates or ordered labels).

****kwargs**`passed``to`[`Hypergraph`](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.core.Hypergraph.html#hatvis.core.Hypergraph).

**>>> T = TemporalHypergraph([[“a”, “b”], [“a”, “b”, “c”], [“c”, “d”]], times=[1, 1, 2])**

**>>> [h.n_edges for h in T.snapshots().values()]**

**[2, 1]**

aggregate(*how='sum'*)[[source]](https://complexsystemsintelligence.github.io/hatvis/_modules/hatvis/core.html#TemporalHypergraph.aggregate)

Static hypergraph: repeated vertex sets merged, weights aggregated over time.

at(*t*)[[source]](https://complexsystemsintelligence.github.io/hatvis/_modules/hatvis/core.html#TemporalHypergraph.at)

Snapshot of the hyperedges stamped `t` (all vertices kept).

snapshots()[[source]](https://complexsystemsintelligence.github.io/hatvis/_modules/hatvis/core.html#TemporalHypergraph.snapshots)

Ordered mapping `time->snapshot`.

propertytimes

Sorted distinct time stamps.

window(*start*, *stop*)[[source]](https://complexsystemsintelligence.github.io/hatvis/_modules/hatvis/core.html#TemporalHypergraph.window)

Hyperedges with `start<=time<stop`.
