from typing import List, Tuple, Dict
from functools import lru_cache
from itertools import combinations

# Importar estructura de datos del problema
from lector_base import Problema

# ===============================================================
# MODO HEURÍSTICO (para instancias medianas/grandes)
# ===============================================================
def _resolver_heuristico(problema: Problema, dist: List[List[float]]) -> Tuple[float, List[int], List[int]]:
    """
    Estrategia heurística de vecino más cercano:
    - parte del depósito
    - elige siempre el destino más cercano no visitado
    - retorna la ruta cerrada (depósito → ... → depósito)
    """
    print("Modo heurístico activado (instancia mediana/grande).")

    depot = problema.deposito_id
    destinos = [p.id_nodo_destino for p in problema.paquetes]
    restantes = set(destinos)
    ruta = [depot]
    actual = depot

    # construir recorrido
    while restantes:
        prox = min(restantes, key=lambda d: dist[actual][d])
        ruta.append(prox)
        restantes.remove(prox)
        actual = prox

    # retornar al depósito
    ruta.append(depot)

    # calcular costo total
    costo_total = sum(dist[ruta[i]][ruta[i + 1]] for i in range(len(ruta) - 1))
    return costo_total, ruta, []

# ===============================================================
#  MODO EXACTO (DP + Poda) para pocos paquetes
# ===============================================================
def tsp_held_karp_subset(depot: int, subset_nodes: List[int], dist: List[List[float]]) -> Tuple[float, List[int]]:
    """Algoritmo Held–Karp para TSP exacto sobre un subconjunto."""
    k = len(subset_nodes)
    if k == 0:
        return 0.0, []

    idx2node = subset_nodes
    node2idx = {node: i for i, node in enumerate(idx2node)}

    INF = float('inf')
    DP = [[INF] * k for _ in range(1 << k)]
    parent = [[-1] * k for _ in range(1 << k)]

    # inicialización
    for j in range(k):
        jnode = idx2node[j]
        DP[1 << j][j] = dist[depot][jnode]

    # transición DP
    for mask in range(1 << k):
        for j in range(k):
            if not (mask & (1 << j)):
                continue
            cost_j = DP[mask][j]
            if cost_j == INF:
                continue
            for nxt in range(k):
                if mask & (1 << nxt):
                    continue
                nxt_node = idx2node[nxt]
                j_node = idx2node[j]
                cand = cost_j + dist[j_node][nxt_node]
                nxt_mask = mask | (1 << nxt)
                if cand < DP[nxt_mask][nxt]:
                    DP[nxt_mask][nxt] = cand
                    parent[nxt_mask][nxt] = j

    # cerrar ciclo
    full = (1 << k) - 1
    best_cost = INF
    last_best = -1
    for j in range(k):
        jnode = idx2node[j]
        cand = DP[full][j] + dist[jnode][depot]
        if cand < best_cost:
            best_cost = cand
            last_best = j

    # reconstrucción
    path_rev = []
    mask = full
    cur = last_best
    while cur != -1:
        path_rev.append(idx2node[cur])
        prev = parent[mask][cur]
        if prev == -1:
            break
        mask ^= (1 << cur)
        cur = prev
    path = list(reversed(path_rev))
    return best_cost, path

# ===============================================================
# BACKTRACKING + DP PRINCIPAL
# ===============================================================
def resolver_cvrp_sin_hubs(problema: Problema, dist: List[List[float]]) -> Tuple[float, List[int], List[int]]:
    """
    Si el número de paquetes <= 25 → exacto (Backtracking + DP)
    Si el número de paquetes > 25 → heurístico (Nearest Neighbor)
    """
    # si hay muchos paquetes, pasar a heurístico
    if problema.num_paquetes > 25:
        return _resolver_heuristico(problema, dist)

    depot = problema.deposito_id
    capacidad = problema.capacidad_camion
    destinos = sorted({pk.id_nodo_destino for pk in problema.paquetes})
    dest_idx = {node: i for i, node in enumerate(destinos)}
    m = len(destinos)

    tsp_cost: Dict[int, float] = {}
    tsp_order: Dict[int, List[int]] = {}

    # precomputar TSP por subconjuntos pequeños (<= capacidad)
    for r in range(1, min(capacidad, m) + 1):
        for combo in combinations(destinos, r):
            mask = 0
            for nd in combo:
                mask |= (1 << dest_idx[nd])
            cst, order = tsp_held_karp_subset(depot, list(combo), dist)
            tsp_cost[mask] = cst
            tsp_order[mask] = order

    # función recursiva con memoización
    @lru_cache(maxsize=None)
    def f(mask: int) -> float:
        if mask == 0:
            return 0.0
        best = float('inf')
        first = (mask & -mask)
        sub = mask
        while sub:
            if (sub & first) and (sub in tsp_cost):
                cand = tsp_cost[sub] + f(mask ^ sub)
                if cand < best:
                    best = cand
            sub = (sub - 1) & mask
        return best

    def reconstruir(mask: int) -> List[List[int]]:
        if mask == 0:
            return []
        first = (mask & -mask)
        best = float('inf')
        best_sub = None
        sub = mask
        while sub:
            if (sub & first) and (sub in tsp_cost):
                cand = tsp_cost[sub] + f(mask ^ sub)
                if cand < best:
                    best = cand
                    best_sub = sub
            sub = (sub - 1) & mask
        orden = tsp_order[best_sub]
        viaje = [depot] + orden + [depot]
        resto = reconstruir(mask ^ best_sub)
        return [viaje] + resto

    full_mask = (1 << m) - 1
    costo_opt = f(full_mask)
    viajes = reconstruir(full_mask)

    ruta_concatenada: List[int] = []
    for v in viajes:
        if ruta_concatenada and ruta_concatenada[-1] == v[0]:
            ruta_concatenada.extend(v[1:])
        else:
            ruta_concatenada.extend(v)

    hubs_activos: List[int] = []
    return costo_opt, ruta_concatenada, hubs_activos
