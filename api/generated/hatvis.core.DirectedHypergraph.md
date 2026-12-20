> Directed hypergraph: every hyperarc e=(T(e),,H(e)) has a tail and a head set. Directed hypergraphs (Gallo et al. 1993) model AND-type dependencies: reactions, Horn clauses, assembly steps or association rules XRightarrow Y.

Source: https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.core.DirectedHypergraph.html

# hatvis.core.DirectedHypergraph

classhatvis.core.DirectedHypergraph(*arcs*, ***, *nodes=None*, *weights=None*, *edge_labels=None*, *name=None*, *edge_data=None*)[[source]](https://complexsystemsintelligence.github.io/hatvis/_modules/hatvis/core.html#DirectedHypergraph)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Directed hypergraph: every hyperarc $e=(T(e),\,H(e))$ has a tail and a head set.

Directed hypergraphs (Gallo et al. 1993) model AND-type dependencies: reactions, Horn clauses, assembly steps or association rules $X\Rightarrow Y$.

Parameters:

**arcs**[iterable](https://docs.python.org/3/glossary.html#term-iterable)`of` (`tail`, `head`) `pairs` or `mapping``label->(tail,head)`

**nodes, weights, edge_labels, name**`see`[`Hypergraph`](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.core.Hypergraph.html#hatvis.core.Hypergraph).

**>>> D = DirectedHypergraph([([“a”, “b”], [“c”]), ([“c”], [“d”, “e”])])**

**>>> D.tails(), D.heads()**

**({‘e0’: (‘a’, ‘b’), ‘e1’: (‘c’,)}, {‘e0’: (‘c’,), ‘e1’: (‘d’, ‘e’)})**

heads()[[source]](https://complexsystemsintelligence.github.io/hatvis/_modules/hatvis/core.html#DirectedHypergraph.heads)

Mapping `arc->headvertices`.

tails()[[source]](https://complexsystemsintelligence.github.io/hatvis/_modules/hatvis/core.html#DirectedHypergraph.tails)

Mapping `arc->tailvertices`.

to_undirected()[[source]](https://complexsystemsintelligence.github.io/hatvis/_modules/hatvis/core.html#DirectedHypergraph.to_undirected)

Forget directions: every hyperarc becomes the hyperedge $T(e)\cup H(e)$.
