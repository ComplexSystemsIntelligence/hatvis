> Convex hull vertices in counter-clockwise order (Andrew’s monotone chain). Collinear and duplicate points are removed. Returns an (h, 2) array (h may be 1 or 2 for degenerate input).

Source: https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.plotting.convex_hull.html

# hatvis.plotting.convex_hull

hatvis.plotting.convex_hull(*points*)[[source]](https://complexsystemsintelligence.github.io/hatvis/_modules/hatvis/plotting/geometry.html#convex_hull)

Convex hull vertices in counter-clockwise order (Andrew’s monotone chain).

Collinear and duplicate points are removed. Returns an `(h,2)` array (`h` may be 1 or 2 for degenerate input).

```
>>> convex_hull([[0, 0], [1, 0], [1, 1], [0, 1], [0.5, 0.5]]).tolist()
[[0.0, 0.0], [1.0, 0.0], [1.0, 1.0], [0.0, 1.0]]

```
