# algorithms/flow/push_relabel.py
# DE_LA_BARRERA_ORTEGA_ALDO_ENGELHS_0222010029

"""
Push-Relabel (preflow-push) – variante relabel-to-front
Tiempo: O(V³) práctico, O(V²·E) teórico.

max_flow_push_relabel(G, s, t, cap_key='capacity')
    ▸ G : DiGraph con atributo 'capacity' (entero ≥0)
    ▸ Devuelve (valor_flujo, grafo_residual)
"""

import networkx as nx



def _build_residual(G: nx.DiGraph, cap_key: str):
    R = nx.DiGraph()
    for u, v, d in G.edges(data=True):
        c = d.get(cap_key, 0)
        R.add_edge(u, v, capacity=c, flow=0)
        if not R.has_edge(v, u):
            R.add_edge(v, u, capacity=0, flow=0)
    return R



def max_flow_push_relabel(G: nx.DiGraph,
                          s: str,
                          t: str,
                          cap_key: str = "capacity"):
    R = _build_residual(G, cap_key)
    n = len(R)

    #  estructuras 
    height = {u: 0 for u in R}
    excess = {u: 0 for u in R}
    # vecinos en orden fijo para iterar (evita O(V²) en discharge)
    neigh = {u: list(R[u]) for u in R}

    #  inicialización (pre-flow) 
    height[s] = n
    for v in R[s]:
        cap = R[s][v]["capacity"]
        R[s][v]["flow"] += cap
        R[v][s]["flow"] -= cap
        excess[v] += cap
        excess[s] -= cap

    # lista de nodos excepto s,t  (relabel-to-front)
    nodes = [u for u in R if u not in (s, t)]

    def push(u, v):
        res = R[u][v]["capacity"] - R[u][v]["flow"]
        delta = min(excess[u], res)
        R[u][v]["flow"] += delta
        R[v][u]["flow"] -= delta
        excess[u] -= delta
        excess[v] += delta
        return delta

    def relabel(u):
        # min altura de vecino alcanzable
        min_h = min(
            height[v]
            for v in neigh[u]
            if R[u][v]["capacity"] - R[u][v]["flow"] > 0
        )
        height[u] = min_h + 1

    # discharge con “current-arc” implícito por índice
    def discharge(u):
        i = 0
        while excess[u] > 0:
            if i < len(neigh[u]):
                v = neigh[u][i]
                if (R[u][v]["capacity"] - R[u][v]["flow"] > 0
                        and height[u] == height[v] + 1):
                    push(u, v)
                else:
                    i += 1
            else:        # se acabaron los vecinos ⇒ relabel y reiniciar
                relabel(u)
                i = 0

    #  bucle principal 
    p = 0
    while p < len(nodes):
        u = nodes[p]
        old_h = height[u]
        discharge(u)
        if height[u] > old_h:          # relabel-to-front
            nodes.insert(0, nodes.pop(p))
            p = 0
        else:
            p += 1

    max_flow = sum(R[s][v]["flow"] for v in R[s])
    return max_flow, R
