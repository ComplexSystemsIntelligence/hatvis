import matplotlib.pyplot as plt
import numpy as np
import pytest

import hatvis as hv
from hatvis import plotting as hp


@pytest.fixture
def H():
    return hv.datasets.load_manufacturing_cps()


@pytest.mark.parametrize("layout", ["similarity", "force", "membership", "circular", "spectral", "radial",
                                    "bipartite", "grid"])
def test_layouts(H, layout):
    pos = hp.resolve_layout(H, None, layout)
    Y = np.array([pos[v] for v in H.nodes])
    assert Y.shape == (H.n_nodes, 2) and np.isfinite(Y).all()
    assert Y.min() >= -1e-9 and Y.max() <= 1 + 1e-9


def test_sammon_and_quality(H):
    pos = hv.layout_similarity(H, method="sammon")
    q = hv.layout_quality(H, pos)
    assert q["stress"] >= 0 and q["intrusions"] >= 0
    W = hv.datasets.load_wire_harness()
    q1 = hv.layout_quality(W, hv.layout_similarity(W, jitter=0.01, random_state=0))
    q2 = hv.layout_quality(W, hv.layout_membership(W, random_state=0))
    assert q2["intrusions"] <= q1["intrusions"]


@pytest.mark.parametrize("style", ["hull", "smooth", "bubble", "ellipse", "polygon", "star", "mst"])
def test_draw_styles(H, style):
    ax = hp.draw_hypergraph(H, style=style, group="group", edge_labels=True)
    assert ax is not None
    plt.close("all")


def test_node_link_views(H):
    hp.draw_hatvis(H)
    hp.draw_hatvis(H, mode="labels")
    hp.draw_hatvis(H, ego="C3", width_by=hv.s_betweenness(H), size_by=hv.degree_centrality(H))
    hp.draw_bipartite(H)
    hp.draw_bipartite(H, layout="columns")
    hp.draw_clique(H)
    hp.draw_line_graph(H, s=1)
    hp.draw_circular(H)
    hp.draw_primal_dual(H)
    hp.draw_hypergraph(H, highlight="C3", node_color=hv.louvain(H, random_state=0))
    plt.close("all")


def test_matrix_views(H):
    W = hv.datasets.load_wire_harness()
    blocks = hv.seriation.bicluster_blocks(W, 4, random_state=0, min_density=0.2)
    hp.plot_incidence(W, biclusters=blocks, transpose=True, node_groups="type")
    for order in ("correspondence", "hierarchical", None):
        hp.plot_incidence(H, order=order)
    T = hv.datasets.make_news_transactions(15, random_state=0)
    hp.plot_paoh(T, time="time")
    hp.plot_paoh(H)
    fig, axes = hp.plot_upset(H)
    assert set(axes) == {"bars", "matrix", "sets"}
    hp.plot_upset(H, by="nodes")
    q = hv.datasets.load_electric_car_qfd()
    corr = q.relationship.T.dot(q.relationship).clip(upper=1) * 0.3
    hp.plot_house_of_quality(q.relationship, q.importance, corr)
    hp.plot_similarity_matrix(H)
    plt.close("all")


def test_analysis_plots(H):
    hp.plot_distributions(H)
    hp.plot_s_profile(H)
    hp.plot_s_profile(H, measure="betweenness")
    hp.plot_ranking(hv.pagerank(H))
    fi = hv.frequent_itemsets(hv.datasets.make_news_transactions(30, random_state=0), 0.1)
    hp.plot_lattice(hv.patterns.inclusion_lattice(hv.closed_itemsets(fi)["itemset"]))
    z = hv.motifs.motif_zscores(H, n_samples=3, random_state=0)
    hp.plot_motif_profile(z)
    hp.plot_activity(hv.datasets.make_news_transactions(20, random_state=0))
    hp.plot_s_walks(H)
    plt.close("all")


def test_seriation_quality():
    H, truth = hv.models.planted_partition(40, 4, 80, sizes=(3, 4), p_in=1.0, random_state=0)
    q0 = hv.seriation.seriation_quality(H)
    rows, cols = hv.seriate(H)
    q1 = hv.seriation.seriation_quality(H, rows, cols)
    assert q1["moore stress"] < q0["moore stress"]
    r2, c2 = hv.seriate(H, "correspondence")
    assert sorted(r2) == sorted(H.nodes)


def test_geometry():
    P = np.random.default_rng(0).random((30, 2))
    h = hp.convex_hull(P)
    from scipy.spatial import ConvexHull
    assert len(h) == len(ConvexHull(P).vertices)
    poly = hp.padded_hull([[0, 0], [1, 0]], 0.1)
    assert hp.polygon_area(poly) == pytest.approx(0.2 + np.pi * 0.01, rel=0.02)
    A, c = hp.min_volume_ellipse(P, tol=1e-5)
    assert np.all(np.einsum("ij,jk,ik->i", P - c, A, P - c) <= 1 + 1e-2)
    assert len(hp.minimum_spanning_segments(P)) == 29


def test_html(tmp_path, H):
    txt = hv.to_html(H, tmp_path / "v.html", group="group")
    assert "<svg" in txt and "DATA" in txt and (tmp_path / "v.html").exists()
    assert "</script>" not in txt.split("const DATA=")[1].split(";\n")[0]
