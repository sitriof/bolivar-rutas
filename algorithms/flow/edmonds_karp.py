# algorithms/flow/edmonds_karp.py
# DE_LA_BARRERA_ORTEGA_ALDO_ENGELHS_0222010029

"""
Edmonds–Karp  (máximo flujo O(V · E²))

Entrada
-------
G : networkx.DiGraph        – arcos con atributo 'capacity'
s, t : str                  – fuente y sumidero
cap_key : str               – nombre del atributo de capacidad

Salida
------
max_flow : int
residual : networkx.DiGraph   (contiene capacity, flow)
"""

import collections
import networkx as nx


def _bfs_augmenting_path(R: nx.DiGraph, s: str, t: str):
    """
    BFS sobre el residual para obtener:
        • parent dict  (para reconstruir camino)
        • bottleneck   (min cap residual a lo largo del camino)
    Devuelve (parent, bottleneck) o (None, 0) si no hay camino.
    """
    parent = {s: None}
    q = collections.deque([s])

    while q and t not in parent:
        u = q.popleft()
        for v, data in R[u].items():
            res_cap = data["capacity"] - data["flow"]
            if res_cap > 0 and v not in parent:
                parent[v] = u
                q.append(v)
                if v == t:
                    break

    if t not in parent:
        return None, 0

    # bottleneck
    bottleneck = float("inf")
    v = t
    while v != s:
        u = parent[v]
        res_cap = R[u][v]["capacity"] - R[u][v]["flow"]
        bottleneck = min(bottleneck, res_cap)
        v = u

    return parent, bottleneck


def max_flow_edmonds_karp(G: nx.DiGraph,
                          s: str,
                          t: str,
                          cap_key: str = "capacity"):
    #  construir residual 
    R = nx.DiGraph()
    for u, v, d in G.edges(data=True):
        c = d.get(cap_key, 0)
        R.add_edge(u, v, capacity=c, flow=0)
        if not R.has_edge(v, u):
            R.add_edge(v, u, capacity=0, flow=0)

    max_flow = 0

    #  bucle principal (BFS) 
    while True:
        parent, aug = _bfs_augmenting_path(R, s, t)
        if aug == 0:
            break  # no queda camino aumentante

        # actualizar flujos en el residual
        v = t
        while v != s:
            u = parent[v]
            R[u][v]["flow"] += aug
            R[v][u]["flow"] -= aug
            v = u

        max_flow += aug

    return max_flow, R
