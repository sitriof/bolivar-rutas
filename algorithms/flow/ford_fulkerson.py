# algorithms/flow/ford_fulkerson.py
# DE_LA_BARRERA_ORTEGA_ALDO_ENGELHS_0222010029

"""
Ford–Fulkerson clásico (DFS en el grafo residual).

Parámetros de entrada

G : networkx.DiGraph
    Grafo dirigido con atributo 'capacity' en cada arco.
s, t : str
    Nodos fuente y sumidero.
cap_key : str
    Nombre del atributo de capacidad (por defecto 'capacity').

Devuelve

tuple[int, networkx.DiGraph]
    • valor entero de flujo máximo
    • grafo residual con atributos:
        - capacity : capacidad original del arco
        - flow     : flujo final asignado

Notas
-----
– Requiere que las capacidades sean **enteras** para garantizar
  terminación (propiedad de Ford–Fulkerson).
– Crea su propio grafo residual (independiente de G).
"""

import networkx as nx


def _dfs_augmenting_path(R, s, t):
    """Devuelve (camino, bottle_neck) o (None, 0)."""
    stack = [s]
    parent = {s: None}

    while stack and t not in parent:
        u = stack.pop()
        for v, data in R[u].items():
            res_cap = data["capacity"] - data["flow"]
            if res_cap > 0 and v not in parent:
                parent[v] = u
                stack.append(v)
                if v == t:
                    break

    if t not in parent:
        return None, 0

    # reconstruir camino y bottleneck
    path = []
    bottle = float("inf")
    v = t
    while v != s:
        u = parent[v]
        path.append((u, v))
        res_cap = R[u][v]["capacity"] - R[u][v]["flow"]
        bottle = min(bottle, res_cap)
        v = u
    path.reverse()
    return path, bottle


def max_flow_ford_fulkerson(G: nx.DiGraph,
                            s: str,
                            t: str,
                            cap_key: str = "capacity"):
    #  Construir grafo residual 
    R = nx.DiGraph()
    for u, v, d in G.edges(data=True):
        c = d.get(cap_key, 0)
        R.add_edge(u, v, capacity=c, flow=0)
        if not R.has_edge(v, u):                # arco inverso
            R.add_edge(v, u, capacity=0, flow=0)

    max_flow = 0

    #  Bucle principal 
    while True:
        path, aug = _dfs_augmenting_path(R, s, t)
        if not path:                            # sin camino aumentante
            break

        # actualizar flujo en el residual
        for u, v in path:
            R[u][v]["flow"] += aug
            R[v][u]["flow"] -= aug

        max_flow += aug

    return max_flow, R
