> Write a self-contained interactive HTML view of a hypergraph and return the HTML text. Output file; if omitted only the HTML string is returned.

Source: https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.interactive.to_html.html

# hatvis.interactive.to_html

hatvis.interactive.to_html(*H*, *path=None*, *layouts=('similarity','force','membership','circular')*, *pos=None*, *group=None*, *node_color=None*, *edge_color=None*, *title=None*, *random_state=0*)[[source]](https://complexsystemsintelligence.github.io/hatvis/_modules/hatvis/interactive.html#to_html)

Write a self-contained interactive HTML view of a hypergraph and return the HTML text.

Parameters:

**H**`Hypergraph`

**path**[`str`](https://docs.python.org/3/builtins/stdtypes.html#str) or `Path`, `optional`

Output file; if omitted only the HTML string is returned.

**layouts**[sequence](https://docs.python.org/3/glossary.html#term-sequence)`of`[`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

Layouts precomputed for the layout switch (names of [`hatvis.plotting.resolve_layout()`](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.plotting.resolve_layout.html#hatvis.plotting.resolve_layout)).

**pos**[`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict), `optional`

An additional user layout, listed first as `"custom"`.

**group**[`str`](https://docs.python.org/3/builtins/stdtypes.html#str), `optional`

`edge_data` column used as group tag (line styles, toggles).

**node_color, edge_color**`mapping``label` -> `color`, `optional`
