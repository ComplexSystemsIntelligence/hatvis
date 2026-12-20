> Iterative barycentric order of the rows (axis=0) or columns (axis=1) of a matrix. With the co-occurrence matrix C=XX^mathsfT and the current rank vector x, every row gets the position b_i=Σ_n c_inx_n/Σ_n c_in and the rows are…

Source: https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.seriation.barycentric_order.html

# hatvis.seriation.barycentric_order

hatvis.seriation.barycentric_order(*X*, *n_iter=10*, *axis=0*)[[source]](https://complexsystemsintelligence.github.io/hatvis/_modules/hatvis/seriation.html#barycentric_order)

Iterative barycentric order of the rows (`axis=0`) or columns (`axis=1`) of a matrix.

With the co-occurrence matrix $\mathbf{C}=\mathbf{X}\mathbf{X}^\mathsf{T}$ and the current rank vector $\mathbf{x}$, every row gets the position $b_i=\sum_n c_{in}x_n/\sum_n c_{in}$ and the rows are re-ranked by $b$. This is the sorting step of the HAT-VIS scripts (ten iterations by default); it stops early when the order no longer changes. Empty rows are moved to the end.
