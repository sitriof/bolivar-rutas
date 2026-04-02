# algorithms/flow/dinic.py
# DE_LA_BARRERA_ORTEGA_ALDO_ENGELHS_0222010029

"""
Dinic (Dinitz) max-flow algorithm

Tiempo: O(V² · E)  –  sin dynamic trees

Función principal:
    max_flow_dinic(G, s, t, cap_key='capacity') → (valor, residual)
"""

import collections
import networkx as nx


# 1. Construir grafo residual
def _build_residual(G: nx.DiGraph, cap_key: str):
    R = nx.DiGraph()
    for u, v, d in G.edges(data=True):
        c = d.get(cap_key, 0)
        R.add_edge(u, v, capacity=c, flow=0)
        if not R.has_edge(v, u):
            R.add_edge(v, u, capacity=0, flow=0)
    return R


# 2. BFS → niveles (level graph)
def _bfs_levels(R: nx.DiGraph, s: str, t: str):
    level = {s: 0}
    q = collections.deque([s])

    while q and t not in level:
        u = q.popleft()
        for v, d in R[u].items():
            if v not in level and d["capacity"] - d["flow"] > 0:
                level[v] = level[u] + 1
                q.append(v)

    return level if t in level else None


# 3. DFS bloqueante (envía flujo por el level graph)
def _dfs_blocking(u, t, flow_in, R, level, iters):
    if u == t:
        return flow_in

    n_edges = len(R[u])
    while iters[u] < n_edges:
        v = list(R[u])[iters[u]]
        iters[u] += 1

        # arista válida si respeta niveles y capacidad residual
        if level.get(v, -1) == level[u] + 1:
            res_cap = R[u][v]["capacity"] - R[u][v]["flow"]
            if res_cap > 0:
                pushed = _dfs_blocking(
                    v, t,
                    min(flow_in, res_cap),
                    R, level, iters
                )
                if pushed > 0:
                    R[u][v]["flow"] += pushed
                    R[v][u]["flow"] -= pushed
                    return pushed
    return 0


# 4. Dinic principal
def max_flow_dinic(G: nx.DiGraph,
                   s: str,
                   t: str,
                   cap_key: str = "capacity"):
    R = _build_residual(G, cap_key)
    max_flow = 0

    while True:
        level = _bfs_levels(R, s, t)
        if level is None:               # t no alcanzable
            break

        # iteradores para DFS (evita volver a revisar aristas)
        iters = {u: 0 for u in R.nodes}

        # enviar flujo mientras haya camino bloqueante
        while True:
            pushed = _dfs_blocking(s, t, float("inf"), R, level, iters)
            if pushed == 0:
                break
            max_flow += pushed

    return max_flow, R
