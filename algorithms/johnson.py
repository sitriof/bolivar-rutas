# algorithms/johnson.py
# DE_LA_BARRERA_ORTEGA_ALDO_ENGELHS_0222010029

"""
Implementación propia del algoritmo de Johnson *para un solo par*
(source, target).

Pasos:
1. Añade un nodo ficticio q conectado a todos con peso 0.
2. Ejecuta Bellman-Ford desde q → h(v)   (potenciales).
3. Repondera cada arista :   w'(u,v) = w(u,v) + h(u) – h(v)   (≥ 0)
4. Ejecuta Dijkstra sobre el grafo reponderado.
5. Ajusta la distancia real:  d = d' + h(t) – h(s)

Retorna:
    (distancia_en_km, [ruta_de_nodos])
Lanza:
    • networkx.NetworkXUnbounded  — ciclo negativo
    • networkx.NetworkXNoPath     — si s y t no están conectados
"""

import heapq
import networkx as nx


# 1. Bellman-Ford “all-pairs” (distancias desde source)

def _bellman_ford_potentials(G: nx.DiGraph, source: str, weight_key: str):
    dist = {n: float("inf") for n in G.nodes}
    dist[source] = 0.0
    pred_dummy = {}

    edges = [(u, v, d[weight_key]) for u, v, d in G.edges(data=True)]

    for _ in range(len(G.nodes) - 1):
        updated = False
        for u, v, w in edges:
            if dist[u] + w < dist[v]:
                dist[v] = dist[u] + w
                pred_dummy[v] = u
                updated = True
        if not updated:
            break

    # detección de ciclos negativos
    for u, v, w in edges:
        if dist[u] + w < dist[v]:
            raise nx.NetworkXUnbounded("Ciclo negativo detectado")

    return dist  # = h(v)


# 2. Dijkstra reutilizable sobre peso 'rw'
def _dijkstra_reweighted(G: nx.Graph, s: str, t: str, weight_key: str):
    dist = {n: float("inf") for n in G.nodes}
    prev = {}
    dist[s] = 0.0

    pq = [(0.0, s)]
    visited = set()

    while pq:
        d, u = heapq.heappop(pq)
        if u in visited:
            continue
        visited.add(u)
        if u == t:
            break
        for v, attrs in G[u].items():
            w = attrs[weight_key]
            alt = d + w
            if alt < dist[v]:
                dist[v] = alt
                prev[v] = u
                heapq.heappush(pq, (alt, v))

    if dist[t] == float("inf"):
        raise nx.NetworkXNoPath

    # reconstruir
    ruta = [t]
    while ruta[-1] != s:
        ruta.append(prev[ruta[-1]])
    ruta.reverse()

    return dist[t], ruta


# 3. Johnson para un par (source, target)
def shortest_path_johnson(G: nx.Graph,
                          source: str,
                          target: str,
                          weight_key: str = "km"):
    # 3.1  Convertir a dirigido temporalmente
    DG = nx.DiGraph()
    for u, v, d in G.edges(data=True):
        w = d.get(weight_key, 1.0)
        DG.add_edge(u, v, km=w)
        DG.add_edge(v, u, km=w)

    # 3.2  Añadir nodo ficticio q
    q = "_johnson_super_source_"
    DG.add_node(q)
    for n in G.nodes:
        DG.add_edge(q, n, km=0.0)

    # 3.3  Bellman-Ford → potenciales h(v)
    h = _bellman_ford_potentials(DG, q, "km")

    # 3.4  Reponderar aristas   w' = w + h(u) – h(v)
    RW = nx.Graph()
    for u, v, d in G.edges(data=True):
        w = d[weight_key]
        rw = w + h[u] - h[v]
        # arista en ambos sentidos (grafo original no dirigido)
        RW.add_edge(u, v, rw=rw)
        RW.add_edge(v, u, rw=rw)

    # 3.5  Dijkstra sobre RW
    dist_rw, ruta = _dijkstra_reweighted(RW, source, target, "rw")

    # 3.6  Ajustar distancia real
    dist_real = dist_rw + h[target] - h[source]

    return round(dist_real, 2), ruta
