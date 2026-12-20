> The s-profile (new in hatvis): how every hyperedge behaves as the overlap threshold s grows. Columns are s=1,2,…, rows are hyperedges (or vertices).

Source: https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.plotting.plot_s_profile.html

# hatvis.plotting.plot_s_profile

hatvis.plotting.plot_s_profile(*H*, *s_values=None*, *edges=True*, *measure='component'*, *ax=None*, *labels=True*, *title=None*)[[source]](https://complexsystemsintelligence.github.io/hatvis/_modules/hatvis/plotting/analysis.html#plot_s_profile)

The *s-profile* (new in hatvis): how every hyperedge behaves as the overlap threshold $s$ grows.

Columns are $s=1,2,\dots$, rows are hyperedges (or vertices). With `measure="component"` a cell shows which $s$-connected component the element belongs to (empty if $|e|<s$); with `"betweenness"` it shows the $s$-betweenness. Strongly overlapping groups persist to the right, weakly attached elements drop out early.

## Examples using `hatvis.plotting.plot_s_profile`

!

[s-walks: how strongly are hyperedges connected?](https://complexsystemsintelligence.github.io/hatvis/auto_examples/05_structure/plot_17_s_walks.html)

s-walks: how strongly are hyperedges connected?
