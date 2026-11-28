"""Reading, writing and converting hypergraphs.

Formats
-------
* **HIF** – the Hypergraph Interchange Format (Coll et al. 2025), a JSON schema
  shared by HyperNetX, XGI, Hypergraphx and HAT;
* **HyperGodot** text format – one hyperedge per line with ``#WEIGHT`` and
  ``#GROUP`` tags (Ficsor et al. 2025);
* **SPMF** itemset and rule output (``#SUP:``, ``#CONF:``);
* incidence lists (CSV) and incidence matrices (CSV, Excel).

Converters to and from HyperNetX, XGI, Hypergraphx and networkx bipartite
graphs import those packages lazily.
"""

from __future__ import annotations

import json
import pathlib
import re
from collections.abc import Hashable

import networkx as nx
import numpy as np
import pandas as pd

from .core import DirectedHypergraph, Hypergraph

__all__ = [
    "to_hif", "from_hif", "write_hif", "read_hif",
    "write_hypergodot", "read_hypergodot", "parse_hypergodot",
    "read_spmf_itemsets", "read_spmf_rules", "write_spmf_itemsets",
    "read_incidence_csv", "write_incidence_csv", "read_incidence_excel",
    "to_hypernetx", "from_hypernetx", "to_xgi", "from_xgi", "to_hypergraphx", "from_hypergraphx",
    "from_bipartite", "to_networkx_bipartite",
]


def _jsonable(x):
    if isinstance(x, (np.integer,)):
        return int(x)
    if isinstance(x, (np.floating,)):
        return float(x)
    if isinstance(x, (np.bool_,)):
        return bool(x)
    if isinstance(x, float) and np.isnan(x):
        return None
    if isinstance(x, (str, int, float, bool)) or x is None:
        return x
    return str(x)


def _attrs(row: pd.Series) -> dict:
    return {str(k): _jsonable(v) for k, v in row.items() if not (isinstance(v, float) and np.isnan(v))}


# ------------------------------------------------------------------------ HIF
def to_hif(H: Hypergraph | DirectedHypergraph, metadata: dict | None = None) -> dict:
    """Convert to a HIF dictionary (``network-type``, ``nodes``, ``edges``, ``incidences``).

    Hyperedge weights go to the ``weight`` field of the edge records, incidence
    values to the ``weight`` field of the incidence records, attribute tables to
    ``attrs``. A :class:`DirectedHypergraph` gets ``direction`` = ``tail``/``head``.
    """
    meta = {"generator": "hatvis"}
    if getattr(H, "name", None):
        meta["name"] = H.name
    meta.update(metadata or {})
    if isinstance(H, DirectedHypergraph):
        inc = []
        for side, M in (("tail", H.tail_incidence), ("head", H.head_incidence)):
            C = M.tocoo()
            inc += [{"node": _jsonable(H.nodes[i]), "edge": _jsonable(H.edges[k]), "direction": side}
                    for i, k in zip(C.row, C.col, strict=True)]
        edges = [{"edge": _jsonable(e), "weight": float(w)} for e, w in zip(H.edges, H.weights, strict=True)]
        return {"network-type": "directed", "metadata": meta, "nodes": [{"node": _jsonable(v)} for v in H.nodes],
                "edges": edges, "incidences": inc}
    C = H.incidence.tocoo()
    inc = [{"node": _jsonable(H.nodes[i]), "edge": _jsonable(H.edges[k]), "weight": float(val)}
           for i, k, val in zip(C.row, C.col, C.data, strict=True)]
    nodes = []
    for v in H.nodes:
        rec = {"node": _jsonable(v)}
        a = _attrs(H.node_data.loc[v]) if len(H.node_data.columns) else {}
        if a:
            rec["attrs"] = a
        nodes.append(rec)
    edges = []
    for e, w in zip(H.edges, H.weights, strict=True):
        rec = {"edge": _jsonable(e), "weight": float(w)}
        a = _attrs(H.edge_data.loc[e]) if len(H.edge_data.columns) else {}
        if a:
            rec["attrs"] = a
        edges.append(rec)
    return {"network-type": "undirected", "metadata": meta, "nodes": nodes, "edges": edges, "incidences": inc}


def from_hif(data: dict) -> Hypergraph | DirectedHypergraph:
    """Build a hypergraph from a HIF dictionary.

    Weights are read from the ``weight`` field or, as written by XGI, from
    ``attrs["weight"]``. Simplicial complexes (``network-type: asc``) are read
    as undirected hypergraphs.
    """
    inc = data.get("incidences", [])
    node_recs = data.get("nodes", [])
    edge_recs = data.get("edges", [])
    nodes = list(dict.fromkeys([r["node"] for r in node_recs] + [r["node"] for r in inc]))
    edges = list(dict.fromkeys([r["edge"] for r in edge_recs] + [r["edge"] for r in inc]))

    def weight(r):
        if "weight" in r:
            return float(r["weight"])
        return float(r.get("attrs", {}).get("weight", 1.0))

    ew = {r["edge"]: weight(r) for r in edge_recs}
    w = [ew.get(e, 1.0) for e in edges]
    name = data.get("metadata", {}).get("name")
    if data.get("network-type") == "directed":
        tails = {e: [] for e in edges}
        heads = {e: [] for e in edges}
        for r in inc:
            (heads if r.get("direction") == "head" else tails)[r["edge"]].append(r["node"])
        return DirectedHypergraph({e: (tails[e], heads[e]) for e in edges}, nodes=nodes, weights=w, name=name)
    members = {e: {} for e in edges}
    for r in inc:
        members[r["edge"]][r["node"]] = weight(r) if ("weight" in r or "weight" in r.get("attrs", {})) else 1.0
    nd = pd.DataFrame({r["node"]: r.get("attrs", {}) for r in node_recs}).T if node_recs else None
    ed = pd.DataFrame({r["edge"]: {k: v for k, v in r.get("attrs", {}).items() if k != "weight"}
                       for r in edge_recs}).T if edge_recs else None
    return Hypergraph(members, nodes=nodes, weights=w, node_data=nd, edge_data=ed, name=name)


def write_hif(H, path, **kwargs) -> None:
    """Write a HIF JSON file."""
    pathlib.Path(path).write_text(json.dumps(to_hif(H, **kwargs), indent=1, ensure_ascii=False), encoding="utf-8")


def read_hif(path):
    """Read a HIF JSON file."""
    return from_hif(json.loads(pathlib.Path(path).read_text(encoding="utf-8")))


# ----------------------------------------------------------------- HyperGodot
_TAG = re.compile(r"#\s*([A-Za-z_]+)\s*:?\s*([^#]*)")


def parse_hypergodot(text: str, name: str | None = None) -> Hypergraph:
    """Parse the HyperGodot text format.

    Every non-empty line is a hyperedge: vertex labels separated by spaces,
    followed by optional tags such as ``#WEIGHT: 12`` and ``#GROUP: 2023``
    (the colon is optional). ``#WEIGHT`` becomes the hyperedge weight, every
    other tag a column of ``edge_data`` (lower-case name).

    >>> H = parse_hypergodot("v1 v2 v3 #WEIGHT: 12 #GROUP: 2023\\nv4 v5 #WEIGHT: 8 #GROUP: 2022")
    >>> H.weights.tolist(), H.edge_data["group"].tolist()
    ([12.0, 8.0], ['2023', '2022'])
    """
    edges, weights, rows = [], [], []
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("//"):
            continue
        head, _, rest = line.partition("#")
        verts = head.split()
        if not verts:
            continue
        tags = {m.group(1).lower(): m.group(2).strip() for m in _TAG.finditer("#" + rest)} if rest else {}
        weights.append(float(tags.pop("weight", 1.0)))
        edges.append(verts)
        rows.append(tags)
    ed = pd.DataFrame(rows) if any(rows) else None
    labels = [f"E{k + 1}" for k in range(len(edges))]
    if ed is not None:
        ed.index = labels
    return Hypergraph(edges, edge_labels=labels, weights=weights, edge_data=ed, name=name)


def read_hypergodot(path, name: str | None = None) -> Hypergraph:
    """Read a HyperGodot input file (see :func:`parse_hypergodot`)."""
    p = pathlib.Path(path)
    return parse_hypergodot(p.read_text(encoding="utf-8"), name=name or p.stem)


def write_hypergodot(H: Hypergraph, path, group: str | None = "group") -> None:
    """Write a hypergraph in the HyperGodot text format (vertex labels must not contain spaces)."""
    lines = []
    has_group = group is not None and group in H.edge_data
    for (e, mem), w in zip(H, H.weights, strict=True):
        if any(" " in str(v) for v in mem):
            raise ValueError("vertex labels with spaces cannot be written in the HyperGodot format")
        s = " ".join(map(str, mem)) + f" #WEIGHT: {w:g}"
        if has_group and pd.notna(H.edge_data.loc[e, group]):
            s += f" #GROUP: {H.edge_data.loc[e, group]}"
        lines.append(s)
    pathlib.Path(path).write_text("\n".join(lines) + "\n", encoding="utf-8")


# ----------------------------------------------------------------------- SPMF
def read_spmf_itemsets(path_or_text, item_names: dict | None = None) -> Hypergraph:
    """Read SPMF itemset output (``1 4 7 #SUP: 25``); the support becomes the hyperedge weight."""
    text = _text(path_or_text)
    edges, sup = [], []
    for line in text.splitlines():
        if "#SUP" not in line:
            continue
        items, _, rest = line.partition("#SUP:")
        it = items.split()
        edges.append([item_names.get(x, x) for x in it] if item_names else it)
        sup.append(float(rest.split("#")[0]))
    return Hypergraph(edges, weights=sup, edge_labels=[f"I{k + 1}" for k in range(len(edges))])


def read_spmf_rules(path_or_text, item_names: dict | None = None) -> DirectedHypergraph:
    """Read SPMF association rules (``1 2 ==> 5 #SUP: 3 #CONF: 0.75``) as a directed hypergraph.

    Support and confidence are stored in ``edge_data``; the confidence is the weight.
    """
    text = _text(path_or_text)
    arcs, rows = [], []
    for line in text.splitlines():
        if "==>" not in line:
            continue
        body, _, tags = line.partition("#")
        lhs, _, rhs = body.partition("==>")
        tg = {m.group(1).lower(): float(m.group(2)) for m in _TAG.finditer("#" + tags)}
        f = (lambda xs: [item_names.get(x, x) for x in xs]) if item_names else (lambda xs: xs)
        arcs.append((f(lhs.split()), f(rhs.split())))
        rows.append(tg)
    ed = pd.DataFrame(rows)
    labels = [f"R{k + 1}" for k in range(len(arcs))]
    ed.index = labels
    w = ed["conf"].to_numpy() if "conf" in ed else None
    return DirectedHypergraph(arcs, edge_labels=labels, weights=w, edge_data=ed)


def write_spmf_itemsets(H: Hypergraph, path) -> None:
    """Write hyperedges as SPMF itemsets (the weight is written as ``#SUP``)."""
    lines = [" ".join(map(str, mem)) + f" #SUP: {w:g}" for (_, mem), w in zip(H, H.weights, strict=True)]
    pathlib.Path(path).write_text("\n".join(lines) + "\n", encoding="utf-8")


def _text(path_or_text) -> str:
    if isinstance(path_or_text, pathlib.Path) or ("\n" not in str(path_or_text) and pathlib.Path(
            str(path_or_text)).exists()):
        return pathlib.Path(path_or_text).read_text(encoding="utf-8")
    return str(path_or_text)


# ------------------------------------------------------------- CSV and Excel
def read_incidence_csv(path, node_col: str = "node", edge_col: str = "edge", value_col: str | None = None,
                       matrix: bool = False, **read_kwargs) -> Hypergraph:
    """Read a CSV file.

    ``matrix=False``: an incidence list with one row per vertex–hyperedge pair;
    ``matrix=True``: an incidence matrix with vertex labels in the first column
    and hyperedge labels in the header.
    """
    if matrix:
        df = pd.read_csv(path, index_col=0, **read_kwargs)
        return Hypergraph.from_incidence(df)
    df = pd.read_csv(path, **read_kwargs)
    return Hypergraph.from_dataframe(df, node_col, edge_col, value_col)


def write_incidence_csv(H: Hypergraph, path, matrix: bool = False) -> None:
    """Write an incidence list (default) or the incidence matrix as CSV."""
    if matrix:
        H.to_dataframe().to_csv(path)
    else:
        from .representations import to_bipartite_frame
        to_bipartite_frame(H).to_csv(path, index=False)


def read_incidence_excel(path, sheet_name=0, index_col=0, header=0, weights_col: Hashable | None = None,
                         **kwargs) -> Hypergraph:
    """Read an incidence matrix from an Excel sheet (vertices in rows, hyperedges in columns).

    ``weights_col`` names a column of vertex weights (for example the importance
    rating of a QFD house of quality); it is removed from the matrix and stored
    in ``node_data["weight"]``. Requires ``openpyxl``.
    """
    df = pd.read_excel(path, sheet_name=sheet_name, index_col=index_col, header=header, **kwargs)
    nd = None
    if weights_col is not None:
        nd = pd.DataFrame({"weight": df.pop(weights_col).astype(float)})
    df = df.apply(pd.to_numeric, errors="coerce").fillna(0.0)
    H = Hypergraph.from_incidence(df)
    if nd is not None:
        H.node_data["weight"] = nd["weight"].to_numpy()
    return H


# ------------------------------------------------------------------- interop
def _need(mod: str):
    import importlib
    try:
        return importlib.import_module(mod)
    except ImportError as exc:  # pragma: no cover
        raise ImportError(f"this function needs the optional package '{mod}' (pip install {mod})") from exc


def to_hypernetx(H: Hypergraph):
    """Convert to a ``hypernetx.Hypergraph`` (weights as the edge property ``weight``)."""
    hnx = _need("hypernetx")
    props = pd.DataFrame({"id": H.edges, "weight": H.weights})
    return hnx.Hypergraph({e: list(m) for e, m in H.edge_dict().items()}, edge_properties=props, name=H.name)


def from_hypernetx(Hx) -> Hypergraph:
    """Convert from a ``hypernetx.Hypergraph`` (edge weights are read when available)."""
    d = Hx.incidence_dict
    try:
        w = [float(Hx.edges[e].weight) for e in d]
    except Exception:  # pragma: no cover - old HyperNetX versions
        w = None
    return Hypergraph({e: list(m) for e, m in d.items()}, nodes=list(Hx.nodes), weights=w,
                      name=getattr(Hx, "name", None))


def to_xgi(H: Hypergraph):
    """Convert to an ``xgi.Hypergraph`` (weights as the edge attribute ``weight``)."""
    xgi = _need("xgi")
    X = xgi.Hypergraph()
    X.add_nodes_from(H.nodes)
    X.add_edges_from({e: list(m) for e, m in H.edge_dict().items()})
    X.set_edge_attributes(dict(zip(H.edges, map(float, H.weights), strict=True)), name="weight")
    return X


def from_xgi(X) -> Hypergraph:
    """Convert from an ``xgi.Hypergraph``."""
    mem = X.edges.members(dtype=dict)
    attrs = X.edges.attrs("weight").asdict() if len(mem) else {}
    w = [float(attrs.get(e) if attrs.get(e) is not None else 1.0) for e in mem]
    return Hypergraph({e: sorted(m, key=str) for e, m in mem.items()}, nodes=list(X.nodes), weights=w)


def to_hypergraphx(H: Hypergraph):
    """Convert to a ``hypergraphx.Hypergraph`` (hyperedge labels are not kept by Hypergraphx)."""
    hgx = _need("hypergraphx")
    edges = [tuple(m) for m in H.edge_dict().values()]
    return hgx.Hypergraph(edges, weighted=True, weights=[float(w) for w in H.weights])


def from_hypergraphx(G) -> Hypergraph:
    """Convert from a ``hypergraphx.Hypergraph``."""
    edges = [list(e) for e in G.get_edges()]
    try:
        w = list(G.get_weights())
    except Exception:  # pragma: no cover
        w = None
    return Hypergraph(edges, nodes=list(G.get_nodes()), weights=w)


def from_bipartite(G: nx.Graph, edge_nodes=None, kind_attr: str = "bipartite", edge_value: int = 1) -> Hypergraph:
    """Build a hypergraph from a bipartite graph (inverse of :func:`~hatvis.representations.star_expansion`).

    The hyperedge side is ``edge_nodes`` or the nodes whose ``kind_attr`` equals
    ``edge_value`` (``kind="edge"`` is also recognized). Graph edge weights become
    incidence values.
    """
    if edge_nodes is None:
        edge_nodes = [u for u, d in G.nodes(data=True)
                      if d.get(kind_attr) == edge_value or d.get("kind") == "edge"]
    edge_nodes = list(edge_nodes)
    es = set(edge_nodes)
    nodes = [u for u in G.nodes if u not in es]
    members = {}
    for e in edge_nodes:
        lab = G.nodes[e].get("label", e)
        members[lab] = {u: float(G.edges[e, u].get("weight", 1.0)) for u in G.neighbors(e)}
    w = [float(G.nodes[e].get("weight", 1.0)) for e in edge_nodes]
    return Hypergraph(members, nodes=nodes, weights=w)


def to_networkx_bipartite(H: Hypergraph) -> nx.Graph:
    """Alias of :func:`hatvis.representations.star_expansion`."""
    from .representations import star_expansion
    return star_expansion(H)
