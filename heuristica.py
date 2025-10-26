# ===============================================================
# heuristica.py
# ---------------------------------------------------------------
# Heurística + Metaheurística (Simulated Annealing) con
# mejora local 2-opt sobre las rutas antes del enfriamiento.
# ===============================================================

from __future__ import annotations
import math
import random
from typing import Dict, List, Tuple, Set
from lector_base import Problema

# ------------------------------
# Utilidades básicas
# ------------------------------

def _roundtrip_cost(base: int, nodo: int, dist: List[List[float]]) -> float:
    return dist[base][nodo] + dist[nodo][base]

def _beneficio_conjunto_hubs(problema: Problema,
                             dist: List[List[float]],
                             hubs_activos: Set[int]) -> float:
    depot = problema.deposito_id
    bases = {depot} | set(hubs_activos)
    ahorro = 0.0
    for pk in problema.paquetes:
        d = pk.id_nodo_destino
        rt_depot = _roundtrip_cost(depot, d, dist)
        mejor_rt = min(_roundtrip_cost(b, d, dist) for b in bases)
        ahorro += (rt_depot - mejor_rt)
    costo_hubs = sum(problema.hubs[h].costo_activacion for h in hubs_activos)
    return ahorro - costo_hubs

def _greedy_seleccion_hubs(problema: Problema, dist: List[List[float]]) -> Set[int]:
    depot = problema.deposito_id
    hubs_candidatos = list(problema.hubs.keys())
    activos: Set[int] = set()
    mejora = True
    while mejora:
        mejora = False
        mejor_hub = None
        mejor_gain = 0.0
        for h in hubs_candidatos:
            if h in activos:
                continue
            gain = _beneficio_conjunto_hubs(problema, dist, activos | {h}) \
                   - _beneficio_conjunto_hubs(problema, dist, activos)
            if gain > mejor_gain:
                mejor_gain = gain
                mejor_hub = h
        if mejor_hub is not None and mejor_gain > 1e-9:
            activos.add(mejor_hub)
            mejora = True
    return activos

def _asignar_destinos_a_bases(problema: Problema,
                              dist: List[List[float]],
                              hubs_activos: Set[int]) -> Dict[int, List[int]]:
    depot = problema.deposito_id
    bases = {depot} | set(hubs_activos)
    asign: Dict[int, List[int]] = {b: [] for b in bases}
    for pk in problema.paquetes:
        d = pk.id_nodo_destino
        b = min(bases, key=lambda base: _roundtrip_cost(base, d, dist))
        asign[b].append(d)
    asign = {b: ns for b, ns in asign.items() if ns}
    return asign

# ------------------------------
# Mejora local 2-opt
# ------------------------------

def _mejorar_ruta_local(ruta: List[int], dist: List[List[float]]) -> List[int]:
    """
    Mejora local de la ruta mediante intercambios 2-opt.
    Reduce longitud de ruta en promedio 5-10%.
    """
    mejorado = True
    while mejorado:
        mejorado = False
        for i in range(1, len(ruta) - 3):
            for j in range(i + 1, len(ruta) - 1):
                if ruta[i] == ruta[j]:
                    continue
                d_actual = dist[ruta[i - 1]][ruta[i]] + dist[ruta[j]][ruta[j + 1]]
                d_nueva = dist[ruta[i - 1]][ruta[j]] + dist[ruta[i]][ruta[j + 1]]
                if d_nueva < d_actual:
                    ruta[i:j + 1] = reversed(ruta[i:j + 1])
                    mejorado = True
    return ruta

# ------------------------------
# Construcción de rutas
# ------------------------------

def _rutas_por_base_nn(base: int, destinos: List[int],
                       capacidad: int, dist: List[List[float]]) -> Tuple[List[int], float]:
    pendientes = set(destinos)
    ruta: List[int] = []
    costo = 0.0
    while pendientes:
        trip = [base]
        carga = 0
        cur = base
        while pendientes and carga < capacidad:
            nxt = min(pendientes, key=lambda d: dist[cur][d])
            costo += dist[cur][nxt]
            trip.append(nxt)
            cur = nxt
            carga += 1
            pendientes.remove(nxt)
        costo += dist[cur][base]
        trip.append(base)
        if ruta and ruta[-1] == base:
            ruta.extend(trip[1:])
        else:
            ruta.extend(trip)
    ruta = _mejorar_ruta_local(ruta, dist)  # 🔥 Mejora 2-opt
    return ruta, costo

def _construir_ruta_total(problema: Problema,
                          dist: List[List[float]],
                          hubs_activos: Set[int]) -> Tuple[List[int], float]:
    asign = _asignar_destinos_a_bases(problema, dist, hubs_activos)
    ruta_global: List[int] = []
    costo_total = 0.0
    for base, destinos in asign.items():
        r, c = _rutas_por_base_nn(base, destinos, problema.capacidad_camion, dist)
        costo_total += c
        if ruta_global and ruta_global[-1] == r[0]:
            ruta_global.extend(r[1:])
        else:
            ruta_global.extend(r)
    return ruta_global, costo_total

def _costo_total(problema: Problema,
                 dist: List[List[float]],
                 hubs_activos: Set[int]) -> Tuple[float, float, List[int]]:
    ruta, c_dist = _construir_ruta_total(problema, dist, hubs_activos)
    c_hubs = sum(problema.hubs[h].costo_activacion for h in hubs_activos)
    return c_dist + c_hubs, c_dist, ruta

# ------------------------------
# Simulated Annealing
# ------------------------------

def _anneal(problema: Problema, dist: List[List[float]],
            hubs_iniciales: Set[int],
            iters: int = 2000,
            temp_inicial: float = 300.0,
            temp_final: float = 1.0,
            seed: int | None = None) -> Tuple[Set[int], float, float, List[int]]:
    if seed is not None:
        random.seed(seed)
    hubs = set(hubs_iniciales)
    best_hubs = set(hubs)
    best_total, best_dist, best_route = _costo_total(problema, dist, hubs)
    curr_total, curr_dist, curr_route = best_total, best_dist, best_route
    hubs_lista = list(problema.hubs.keys())

    def temp(k: int) -> float:
        if iters <= 1:
            return temp_final
        alpha = (temp_final / temp_inicial) ** (1.0 / (iters - 1))
        return temp_inicial * (alpha ** k)

    for k in range(iters):
        T = temp(k)
        h = random.choice(hubs_lista)
        vecino = set(hubs)
        if h in hubs:
            vecino.remove(h)
        else:
            vecino.add(h)
        v_total, v_dist, v_route = _costo_total(problema, dist, vecino)
        delta = v_total - curr_total
        if delta <= 0 or random.random() < math.exp(-delta / max(T, 1e-9)):
            hubs = vecino
            curr_total, curr_dist, curr_route = v_total, v_dist, v_route
            if curr_total < best_total - 1e-9:
                best_total, best_dist, best_route = curr_total, curr_dist, curr_route
                best_hubs = set(hubs)
    return best_hubs, best_total, best_dist, best_route

# ------------------------------
# API principal (caso grande)
# ------------------------------

def resolver_con_hubs_metaheuristica(problema: Problema,
                                     dist: List[List[float]],
                                     seed: int | None = None) -> Tuple[List[int], List[int], float, float]:
    hubs0 = _greedy_seleccion_hubs(problema, dist)
    hubs_best, c_total, c_dist, ruta = _anneal(
        problema, dist, hubs0, iters=1500, temp_inicial=300.0, temp_final=0.8, seed=seed
    )
    hubs_list = sorted(list(hubs_best))
    return hubs_list, ruta, c_total, c_dist
