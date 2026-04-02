# DE_LA_BARRERA_ORTEGA_ALDO_ENGELHS_0222010029

"""
Registro central de algoritmos.

Cada módulo nuevo debe exponer una función pública que reciba:
    (Grafo, nodo_origen, nodo_destino)
y devuelva:
    (valor_numérico, lista_de_nodos)

Luego, simplemente se importa aquí y se añade al diccionario ALGORITHMS.
"""

from .dijkstra import shortest_path_dijkstra
from .bellman_ford import shortest_path_bellman_ford   # ← nuevo
from .astar import shortest_path_astar
from .floyd_warshall import shortest_path_floyd_warshall
from .johnson import shortest_path_johnson

from .flow.ford_fulkerson import max_flow_ford_fulkerson
from .flow.edmonds_karp import max_flow_edmonds_karp
from .flow.dinic import max_flow_dinic 
from .flow.push_relabel import max_flow_push_relabel 

# Diccionario: clave = nombre que aparece en el formulario,
#               valor = función que implementa el algoritmo
ALGORITHMS = {
    "dijkstra":        shortest_path_dijkstra,
    "bellman-ford":    shortest_path_bellman_ford,     
    "a-star":          shortest_path_astar,
    "floyd-warshall":  shortest_path_floyd_warshall,
    "johnson":         shortest_path_johnson,

    "ford-fulkerson":  max_flow_ford_fulkerson,
    "edmonds-karp":    max_flow_edmonds_karp,
    "dinic":           max_flow_dinic,
    "push-relabel":    max_flow_push_relabel,  
}

__all__ = ["ALGORITHMS"]
