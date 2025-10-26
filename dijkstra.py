# ===============================================================
# dijkstra.py
# ---------------------------------------------------------------
# Cálculo de caminos mínimos entre nodos con cache global.
# ---------------------------------------------------------------
# Optimizaciones:
#  - Se guarda en memoria cada resultado de Dijkstra (cache_dijkstra)
#  - Si se vuelve a solicitar la misma pareja (origen,destino),
#    se devuelve directamente sin recalcular.
# ===============================================================

import heapq
from lector_base import Problema

# Cache global de distancias mínimas (origen, destino) -> distancia
cache_dijkstra = {}

def dijkstra(origen: int, grafo: dict) -> dict:
    """Dijkstra clásico desde un nodo origen."""
    dist = {nodo: float('inf') for nodo in grafo}
    dist[origen] = 0
    pq = [(0, origen)]

    while pq:
        d, nodo = heapq.heappop(pq)
        if d > dist[nodo]:
            continue
        for vecino, peso in grafo[nodo]:
            nd = d + peso
            if nd < dist[vecino]:
                dist[vecino] = nd
                heapq.heappush(pq, (nd, vecino))
    return dist


def construir_matriz_costos(problema: Problema):
    """
    Devuelve una matriz de costos mínimos entre todos los nodos.
    Usa cache global para evitar recalcular Dijkstra repetidamente.
    """
    n = problema.num_nodos
    grafo = problema.grafo
    matriz = [[float('inf')] * n for _ in range(n)]

    for i in range(n):
        if i in cache_dijkstra:
            distancias = cache_dijkstra[i]
        else:
            distancias = dijkstra(i, grafo)
            cache_dijkstra[i] = distancias
        for j in range(n):
            matriz[i][j] = distancias[j]
    return matriz
