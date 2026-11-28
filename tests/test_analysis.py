import networkx as nx
import numpy as np
import pandas as pd
import pytest
from sklearn.metrics import adjusted_rand_score

import hatvis as hv
from hatvis import Hypergraph, community, metrics, models, motifs, partition, patterns, problems
from hatvis import representations as rep


@pytest.fixture
def H():
    return hv.datasets.hatvis_example()


@pytest.fixture
def planted():
    return models.planted_partition(60, 3, 150, sizes=(2, 3, 4), p_in=0.9, random_state=1)


def test_expansions(H):
    A = rep.clique_adjacency(H)
    assert A[0, 1] == 2 and A[0, 4] == 0 and np.allclose(A, A.T)
    assert rep.clique_adjacency(H, "size")[0, 1] == pytest.approx(2 / 3)
    G = rep.star_expansion(H)
    assert nx.is_bipartite(G) and G.number_of_edges() == 9
    L1 = rep.line_graph(H, 1)
    L2 = rep.line_graph(H, 2)
    assert L1.number_of_edges() == 3 and L2.number_of_edges() == 1 and L2.edges["e1", "e2"]["weight"] == 2
    assert rep.s_line_graph(H, 2, edges=False).has_edge("v1", "v2")
    layers = rep.uniform_layers(Hypergraph([["a", "b"], ["a", "b", "c"], ["c", "d"]]))
    assert sorted(layers) == [2, 3] and layers[2].n_edges == 2


def test_laplacians(H):
    for kind in ("normalized", "randomwalk", "bolla", "clique"):
        L = rep.laplacian(H, kind)
        ev = np.linalg.eigvals(L).real
        assert ev.min() > -1e-9
    assert np.allclose(rep.laplacian(H, "bolla").sum(axis=1), 0)
    assert np.linalg.eigvalsh(rep.laplacian(H, "normalized")).max() <= 2 + 1e-9


def test_tensors():
    H = Hypergraph([["a", "b", "c"], ["b", "c", "d"]])
    T = rep.adjacency_tensor(H)
    assert T.shape == (4, 4, 4) and T[0, 1, 2] == pytest.approx(0.5) and T[2, 1, 0] == pytest.approx(0.5)
    x = np.array([1.0, 2.0, 3.0, 4.0])
    y = np.einsum("ijk,j,k->i", T, x, x)
    assert np.allclose(y, rep.tensor_apply(H, x))
    with pytest.raises(ValueError):
        rep.adjacency_tensor(Hypergraph([["a", "b"], ["a", "b", "c"]]))


def test_simplicial_closure_and_simpliciality():
    H = Hypergraph([["a", "b", "c"]])
    C = rep.simplicial_closure(H)
    assert C.n_edges == 7
    s = metrics.simpliciality(C)
    assert s["simplicial fraction"] == 1 and s["edit simpliciality"] == 1
    s0 = metrics.simpliciality(Hypergraph([["a", "b", "c"], ["c", "d", "e"]]))
    assert s0["simplicial fraction"] == 0 and s0["edit simpliciality"] == pytest.approx(2 / 8)


def test_similarity(H):
    S = hv.vertex_similarity(H)
    assert S[0, 2] == pytest.approx(1 / 3) and S[0, 4] == 0
    T = hv.transitive_closure(S)
    assert T[0, 4] == pytest.approx(1 / 6) and np.all(T >= S - 1e-12)
    assert hv.transitive_closure(S, "max-min")[0, 4] == pytest.approx(1 / 3)
    E = hv.edge_similarity(H)
    assert E.shape == (3, 3) and E[0, 1] == pytest.approx(2 / 4)
    for m in ("dice", "overlap", "cosine", "inclusion", "hamming", "count"):
        assert hv.vertex_similarity(H, m).shape == (5, 5)
    G = Hypergraph(H.edge_dict())
    assert hv.similarity.hypergraph_distance(H, G) == 0
    assert hv.similarity.hypergraph_distance(H, G, "spectral") == pytest.approx(0, abs=1e-9)


def test_s_metrics(H):
    assert len(metrics.s_connected_components(H, 1)) == 1
    assert len(metrics.s_connected_components(H, 2)) == 2
    assert metrics.s_distance(H, "e1", "e3", 1) == 1
    assert metrics.s_distance(H, "e1", "e3", 2) == np.inf
    prof = metrics.s_component_profile(H)
    assert prof.loc[1, "components"] == 1 and prof.loc[3, "elements"] == 3
    assert 0 <= metrics.two_node_clustering(H).max() <= 1


def test_centralities():
    path = Hypergraph({"a": [1, 2, 3], "b": [3, 4, 5], "c": [5, 6, 7]})
    bc = hv.s_betweenness(path, 1)
    assert bc["b"] == 1 and bc["a"] == 0
    hc = hv.s_harmonic_closeness(path, 1)
    assert hc["b"] == pytest.approx(1.0) and hc["a"] == pytest.approx(0.75)
    avg = hv.average_s_centrality(path, hv.s_betweenness, s_max=2)
    assert avg["b"] == pytest.approx(0.5)
    cec = hv.clique_eigenvector(path)
    assert cec.idxmax() in (3, 5) and cec.sum() == pytest.approx(1)
    hec = hv.h_eigenvector(path)
    zec = hv.z_eigenvector(path)
    assert hec[4] > hec[1] and zec.sum() == pytest.approx(1)
    x, y = hv.node_edge_eigenvector(path, "linear")
    B = path.incidence.toarray()
    u = np.abs(np.linalg.svd(B)[0][:, 0])
    assert np.allclose(x.to_numpy(), u / u.sum(), atol=1e-6)
    for kind in ("log-exp", "max"):
        x, y = hv.node_edge_eigenvector(path, kind)
        assert y["b"] >= y["a"] - 1e-9
    pr = hv.pagerank(path)
    assert pr.sum() == pytest.approx(1) and pr[3] > pr[1]


def test_hypercores():
    H = Hypergraph([["a", "b", "c"], ["a", "b", "c"], ["a", "b", "d"], ["d", "e"]])
    c2 = hv.hypercore_numbers(H, m=2)
    assert c2["a"] == 3 and c2["e"] == 1
    c3 = hv.hypercore_numbers(H, m=3)
    assert c3["e"] == 0 and c3["a"] == 2 and c3["d"] == 1
    assert hv.hypercoreness(H).idxmax() in ("a", "b")


def test_walks(H):
    for kind in ("zhou", "edge_dependent", "carletti", "clique"):
        P = hv.transition_matrix(H, kind)
        assert np.allclose(P.sum(axis=1), 1)
    pi = hv.spectral.stationary_distribution(H)
    d = H.degrees(weighted=True)
    assert np.allclose(pi.to_numpy(), (d / d.sum()).to_numpy(), atol=1e-8)


def test_modularity_and_louvain(planted):
    H, truth = planted
    q_true = community.modularity(H, truth)
    q_rand = community.modularity(H, np.random.default_rng(0).integers(0, 3, H.n_nodes))
    assert q_true > q_rand
    lab = community.hypergraph_louvain(H, random_state=0)
    assert adjusted_rand_score(truth, lab) > 0.8
    assert community.modularity(H, lab) >= q_true - 0.05
    for f in (lambda: community.louvain(H, random_state=0), lambda: community.label_propagation(H, random_state=0),
              lambda: hv.spectral_clustering(H, 3, random_state=0)):
        assert adjusted_rand_score(truth, f()) > 0.6
    e_lab = community.louvain(H, target="edges", random_state=0)
    assert len(e_lab) == H.n_edges
    r, c = community.spectral_coclustering(H, 3, random_state=0)
    assert len(r) == H.n_nodes and len(c) == H.n_edges
    assert community.graph_modularity(H, truth) > 0.3


def test_partitioning():
    left = [[f"a{i}", f"a{j}"] for i in range(5) for j in range(i + 1, 5)]
    right = [[f"b{i}", f"b{j}"] for i in range(5) for j in range(i + 1, 5)]
    H = Hypergraph(left + right + [["a0", "b0"]])
    part = partition.fm_bisection(H, random_state=0)
    m = partition.cut_metrics(H, part)
    assert m["cut"] == 1 and m["imbalance"] == 0
    rb = partition.recursive_bisection(H, 4, random_state=0)
    assert rb.nunique() == 4
    assert partition.normalized_cut(H, [f"a{i}" for i in range(5)]) < 0.2


def test_frequent_patterns():
    tr = [["a", "b", "c"], ["a", "b"], ["a", "c"], ["b", "c"], ["a", "b", "c"], ["d"]]
    fi = patterns.frequent_itemsets(tr, 2 / 6)
    fi2 = patterns.frequent_itemsets(tr, 2 / 6, algorithm="apriori")
    def key(d):
        return dict(zip(d["itemset"], d["count"], strict=True))

    assert key(fi) == key(fi2)
    sup = key(fi)
    assert sup[frozenset("ab")] == 3 and sup[frozenset("abc")] == 2 and frozenset("d") not in sup
    rules = patterns.association_rules(fi, 0.6)
    r = rules[(rules["antecedent"] == frozenset("ab")) & (rules["consequent"] == frozenset("c"))].iloc[0]
    assert r["confidence"] == pytest.approx(2 / 3)
    assert r["lift"] == pytest.approx((2 / 3) / (4 / 6))
    cl = patterns.closed_itemsets(fi)
    mx = patterns.maximal_itemsets(fi)
    assert set(mx["itemset"]) == {frozenset("abc")}
    assert frozenset("abc") in set(cl["itemset"])
    IH = patterns.itemset_hypergraph(fi)
    assert IH.n_edges == (fi["size"] >= 2).sum()
    D = patterns.rule_hypergraph(rules)
    assert D.n_edges == len(rules)
    H = patterns.transactions_to_hypergraph(tr)
    assert key(patterns.frequent_itemsets(H, 2 / 6)) == sup
    lat = patterns.inclusion_lattice(fi["itemset"])
    assert nx.is_directed_acyclic_graph(lat)
    fc = patterns.formal_concepts(Hypergraph(tr))
    assert ("a", "b", "c") in set(fc["intent"])
    w = patterns.arhp_weights(fi)
    assert w[frozenset("abc")] == pytest.approx(np.mean([2 / 3, 2 / 3, 2 / 3]))


def test_validated_hyperedges():
    rng = np.random.default_rng(0)
    edges = [["x", "y", "z"]] * 12 + [list(rng.choice(list("abcdefghij"), 3, replace=False)) for _ in range(60)]
    df = patterns.validated_hyperedges(Hypergraph(edges))
    top = df.iloc[0]
    assert top["hyperedge"] == frozenset("xyz") and top["validated"]
    assert df["validated"].sum() <= 3


def test_motifs():
    H = Hypergraph([["a", "b", "c"], ["c", "d"], ["a", "d", "e"], ["e", "f"]])
    cnt = motifs.h_motifs(H)
    G = rep.line_graph(H)
    triples = sum(1 for b in G for _ in __import__("itertools").combinations(list(G.neighbors(b)), 2))
    closed = sum(nx.triangles(G).values()) // 3
    assert cnt.sum() == triples - 2 * closed
    nm = motifs.node_motifs(Hypergraph([["a", "b", "c"], ["a", "b"], ["b", "c"], ["c", "d"]]))
    assert nm["3-hyperedge + 2 pairs"] == 1 and nm["open wedge"] >= 1
    z = motifs.motif_zscores(H, n_samples=5, random_state=0)
    assert set(z.columns) >= {"observed", "z"}


def test_null_models(H):
    R = models.configuration_model(hv.datasets.load_wire_harness(), random_state=0)
    W = hv.datasets.load_wire_harness()
    assert (R.degrees() == W.degrees()).all() and (R.edge_sizes() == W.edge_sizes()).all()
    U = models.uniform_random(10, 20, 4, random_state=0)
    assert U.is_uniform() and U.n_edges == 20
    C = models.chung_lu({"a": 5, "b": 1, "c": 1, "d": 1}, [2] * 10, random_state=0)
    assert C.degrees()["a"] >= C.degrees()["b"]
    T = models.temporal_random(20, 10, 4, random_state=0)
    assert T.times == [0, 1, 2, 3]


def test_problems():
    H = Hypergraph({"A": [1, 2, 3], "B": [3, 4], "C": [4, 5, 6], "D": [1, 6], "E": [2, 5]})
    g = problems.greedy_set_cover(H)
    opt = problems.set_cover(H)
    assert set().union(*(set(H.members(e)) for e in opt)) == set(H.nodes)
    assert len(opt) <= len(g)
    hs = problems.hitting_set(H)
    assert all(set(m) & set(hs) for _, m in H)
    tri = Hypergraph([["a", "b"], ["b", "c"], ["a", "c"]])
    T = problems.minimal_transversals(tri)
    assert sorted(map(sorted, T)) == [["a", "b"], ["a", "c"], ["b", "c"]]
    TT = problems.transversal_hypergraph(problems.transversal_hypergraph(tri))
    assert set(TT.edge_sets()) == set(tri.edge_sets())
    assert problems.maximum_matching(tri, weighted=False).__len__() == 1
    col = problems.greedy_coloring(H)
    for _, m in H:
        assert len({col[v] for v in m}) > 1
    sc = problems.greedy_coloring(H, strong=True)
    for _, m in H:
        assert len({sc[v] for v in m}) == len(m)
    assert not problems.is_two_colorable(tri)[0]
    ok, c2 = problems.is_two_colorable(Hypergraph([['a', 'b'], ['b', 'c'], ['c', 'd', 'e']]))
    assert ok
    fano = Hypergraph([[1, 2, 3], [1, 4, 5], [1, 6, 7], [2, 4, 6], [2, 5, 7], [3, 4, 7], [3, 5, 6]])
    assert not problems.is_two_colorable(fano)[0]
    assert not problems.is_alpha_acyclic(tri)
    assert problems.is_alpha_acyclic(Hypergraph([["a", "b", "c"], ["c", "d"], ["a", "b", "e"]]))
    assert problems.is_alpha_acyclic(Hypergraph([["a", "b"], ["b", "c"], ["a", "c"], ["a", "b", "c"]]))
    jt = problems.join_tree(Hypergraph({"x": ["a", "b", "c"], "y": ["c", "d"], "z": ["a", "b", "e"]}))
    assert nx.is_tree(jt)
    with pytest.raises(ValueError):
        problems.join_tree(tri)
    assert not problems.is_conformal(tri) and problems.is_conformal(Hypergraph([["a", "b", "c"]]))
    assert not problems.has_helly_property(tri) and problems.has_helly_property(Hypergraph([["a", "b"], ["b", "c"]]))


def test_directed_problems():
    D = hv.DirectedHypergraph({"r1": (["a", "b"], ["c"]), "r2": (["c"], ["d"]), "r3": (["d", "x"], ["y"])},
                              weights=[2, 1, 1])
    assert problems.b_reachable(D, ["a", "b"]) == {"a", "b", "c", "d"}
    dist = problems.shortest_hyperpaths(D, ["a", "b"])
    assert dist["c"] == 2 and dist["d"] == 3 and dist["y"] == np.inf


def test_qfd():
    q = hv.datasets.load_electric_car_qfd()
    sel = hv.qfd.qfd_select(q.relationship, budget=5, costs=np.ones(11))
    assert sel["selected"].sum() == 5
    top5 = q.relationship.sum().sort_values(ascending=False).index[:5]
    assert set(sel.index[sel["selected"]]) == set(top5)
    mc = hv.qfd.qfd_select(q.relationship, costs=np.arange(1, 12), requirement=np.full(8, 9),
                           objective="min_cost")
    assert (mc.attrs["requirement_satisfaction"] >= 9).all()
    asg = hv.qfd.qfd_min_cost_assignment(q.relationship, costs=np.arange(1, 12))
    assert set(asg["requirement"]) == set(q.relationship.index)
    G = hv.qfd.generalized_qfd_hypergraph(q.relationship, importance=q.importance)
    assert G.n_nodes == 19 and (G.node_data["kind"] == "DP").sum() == 11
    ti = hv.qfd.technical_importance(q.relationship, q.importance)
    assert ti["ES1"] == 5 * 9 + 3 * 3 + 4 * 9 + 5 * 1


def test_dynamics_learning_temporal(planted):
    H, truth = planted
    df = hv.dynamics.diffusion(H, np.arange(H.n_nodes, dtype=float), [0, 300])
    assert df.iloc[-1].std() < df.iloc[0].std() * 0.05
    gc = hv.dynamics.group_consensus(H, np.linspace(0, 1, H.n_nodes), t_max=5, dt=0.01)
    assert gc.iloc[-1].std() < gc.iloc[0].std()
    prev = hv.dynamics.threshold_contagion(H, beta=0.3, mu=0.1, theta=0.5, n_steps=30, n_runs=2, random_state=0)
    assert prev.shape == (31, 2)
    lab = truth.copy().astype(float)
    lab[np.random.default_rng(0).random(len(lab)) < 0.8] = np.nan
    pred = hv.learning.label_spreading(H, lab).idxmax(axis=1)
    assert (pred == truth).mean() > 0.8
    X = np.eye(H.n_nodes)
    p2 = hv.learning.hgnn_classifier(H, X, lab, n_layers=3)
    assert (p2.astype(float) == truth).mean() > 0.7
    res = hv.learning.hyperedge_prediction(H, random_state=0)
    assert res["AUC"] > 0.6
    T = hv.datasets.make_news_transactions(40, random_state=0)
    assert len(hv.temporal.turnover(T)) == 2
    assert hv.temporal.persistence(T)["occurrences"].max() >= 1
    cps = hv.datasets.load_manufacturing_cps()
    gs = hv.temporal.group_statistics(cps)
    assert gs.loc["H", "total weight"] == 85 and gs.loc["M", "total weight"] == 45
    d = hv.temporal.difference(cps, cps.restrict_edges(["E1", "E2"]))
    assert (d.edge_data["status"] == "both").sum() == 2
    tc = hv.temporal.temporal_centrality(T, hv.degree_centrality)
    assert tc.shape == (3, T.n_nodes)


def test_datasets():
    W = hv.datasets.load_wire_harness()
    assert W.shape == (31, 70)
    assert W.members("a31") == ("O4", "R3", "D2", "C6", "S3")
    assert set(W.dual().members("C3")) == {"a11", "a27", "a46", "a62"}
    assert set(W.dual().members("D1")) == {"a15", "a50"}
    assert len(W.dual().members("S1")) == 24
    q = hv.datasets.load_electric_car_qfd()
    assert q.hypergraph.incidence[0, 0] == 45


def test_label_spreading_class_mass_normalization(planted):
    H, truth = planted
    lab = pd.Series(np.nan, index=truth.index)
    # imbalanced labeled set: many labels of class 0, one label of each other class
    for c, k in ((0, 12), (1, 1), (2, 1)):
        lab[truth.index[truth == c][:k]] = c
    F = hv.learning.label_spreading(H, lab)
    G = hv.learning.label_spreading(H, lab, class_mass_normalization=True)
    assert F.shape == G.shape and list(G.columns) == list(F.columns)
    assert np.allclose(G.sum(axis=0), 1.0)
    acc_plain = (F.idxmax(axis=1) == truth).mean()
    acc_cmn = (G.idxmax(axis=1) == truth).mean()
    assert acc_cmn >= acc_plain


def test_configuration_model_independent_of_hash_seed():
    import os
    import subprocess
    import sys

    code = ("import hatvis as hv; R = hv.models.configuration_model(hv.datasets.load_wire_harness(), random_state=3); "
            "print(sorted(sorted(map(str, e)) for e in R.edge_sets()))")
    out = []
    for seed in ("1", "2"):
        env = dict(os.environ, PYTHONHASHSEED=seed)
        out.append(subprocess.run([sys.executable, "-c", code], env=env, capture_output=True, text=True, check=True).stdout)
    assert out[0] == out[1]
