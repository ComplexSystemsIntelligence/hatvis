> Downward closure: add every non-empty subset of every hyperedge (an abstract simplicial complex). Exponential in the hyperedge size; max_size limits the size of the faces that are added.

Source: https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.representations.simplicial_closure.html

# hatvis.representations.simplicial_closure

hatvis.representations.simplicial_closure(*H*, *max_size=None*)[[source]](https://complexsystemsintelligence.github.io/hatvis/_modules/hatvis/representations.html#simplicial_closure)

Downward closure: add every non-empty subset of every hyperedge (an abstract simplicial complex).

Exponential in the hyperedge size; `max_size` limits the size of the faces that are added. The faces get labels `"{a,b,...}"` and `edge_data["kind"]` records whether a face was `"original"` or `"added"`.

## Examples using `hatvis.representations.simplicial_closure`

!

[Simpliciality and nestedness: hypergraph or simplicial complex?](https://complexsystemsintelligence.github.io/hatvis/auto_examples/08_higher_order/plot_29_simpliciality.html)

Simpliciality and nestedness: hypergraph or simplicial complex?
