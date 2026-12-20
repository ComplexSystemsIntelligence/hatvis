> Minimum-volume enclosing ellipse of a point set. The ellipse is {x:(x-c)^mathsfTA(x-c)≤1}. Khachiyan’s barycentric coordinate-ascent algorithm (Khachiyan 1996; Todd and Yildirim 2007).

Source: https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.plotting.min_volume_ellipse.html

# hatvis.plotting.min_volume_ellipse

hatvis.plotting.min_volume_ellipse(*points*, *tol=0.001*, *max_iter=1000*)[[source]](https://complexsystemsintelligence.github.io/hatvis/_modules/hatvis/plotting/geometry.html#min_volume_ellipse)

Minimum-volume enclosing ellipse of a point set.

The ellipse is $\{\mathbf{x}:(\mathbf{x}-\mathbf{c})^\mathsf{T}\mathbf{A}(\mathbf{x}-\mathbf{c})\le1\}$.

Khachiyan’s barycentric coordinate-ascent algorithm (Khachiyan 1996; Todd and Yildirim 2007). Needs at least three affinely independent points; otherwise a small circle/segment-shaped ellipse is returned.
