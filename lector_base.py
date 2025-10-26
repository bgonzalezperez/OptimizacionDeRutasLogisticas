# ===============================================================
# lector_base.py
# ---------------------------------------------------------------
# Lector 100% compatible con el formato del TP y generador.c
# No cambia el formato del archivo, solo lo interpreta correctamente.
# ===============================================================

from dataclasses import dataclass
from typing import Dict, List, Tuple


# ---------------------------------------------------------------
# ESTRUCTURAS DE DATOS
# ---------------------------------------------------------------

@dataclass
class Nodo:
    id: int
    x: float
    y: float

@dataclass
class Hub:
    id: int
    costo_activacion: float

@dataclass
class Paquete:
    id: int
    id_nodo_origen: int
    id_nodo_destino: int
    peso: float = 1.0  # Peso fijo (no se especifica en el generador)

@dataclass
class Problema:
    num_nodos: int
    num_hubs: int
    num_paquetes: int
    capacidad_camion: int
    deposito_id: int
    nodos: Dict[int, Nodo]
    hubs: Dict[int, Hub]
    paquetes: List[Paquete]
    grafo: Dict[int, List[Tuple[int, float]]]


# ---------------------------------------------------------------
# FUNCIÓN PRINCIPAL DE LECTURA
# ---------------------------------------------------------------

def leer_archivo(nombre_archivo: str) -> Problema:
    """Lee el archivo de entrada siguiendo estrictamente el formato del TP."""
    with open(nombre_archivo, "r", encoding="utf-8") as f:
        lineas = [
            l.strip() for l in f.readlines()
            if l.strip() and not l.strip().startswith("//")  # Ignora comentarios vacíos o encabezados
        ]

    # -----------------------------------------------------------
    # BLOQUE DE CONFIGURACIÓN
    # -----------------------------------------------------------
    config = {}
    for i in range(5):
        clave, valor = lineas[i].split()
        config[clave] = int(float(valor))  # permite 20.0 o 20

    num_nodos = config["NODOS"]
    num_hubs = config["HUBS"]
    num_paquetes = config["PAQUETES"]
    capacidad = config["CAPACIDAD_CAMION"]
    deposito = config["DEPOSITO_ID"]

    # -----------------------------------------------------------
    # BLOQUE DE NODOS
    # -----------------------------------------------------------
    nodos: Dict[int, Nodo] = {}
    idx = 5
    for _ in range(num_nodos):
        partes = lineas[idx].split("//")[0].split()  # elimina comentarios finales
        nid, x, y = map(float, partes[:3])
        nodos[int(nid)] = Nodo(int(nid), x, y)
        idx += 1

    # -----------------------------------------------------------
    # BLOQUE DE HUBS
    # -----------------------------------------------------------
    hubs: Dict[int, Hub] = {}
    for _ in range(num_hubs):
        partes = lineas[idx].split("//")[0].split()
        hid, costo = partes[:2]
        hubs[int(hid)] = Hub(int(hid), float(costo))
        idx += 1

    # -----------------------------------------------------------
    # BLOQUE DE PAQUETES
    # -----------------------------------------------------------
    paquetes: List[Paquete] = []
    for _ in range(num_paquetes):
        partes = lineas[idx].split("//")[0].split()
        pid, o, d = map(int, partes[:3])
        paquetes.append(Paquete(pid, o, d))
        idx += 1

    # -----------------------------------------------------------
    # BLOQUE DE ARISTAS
    # -----------------------------------------------------------
    grafo: Dict[int, List[Tuple[int, float]]] = {i: [] for i in range(num_nodos)}
    while idx < len(lineas):
        partes = lineas[idx].split("//")[0].split()
        if len(partes) >= 3:
            a, b, peso = int(partes[0]), int(partes[1]), float(partes[2])
            grafo[a].append((b, peso))
            grafo[b].append((a, peso))  # grafo no dirigido
        idx += 1

    # -----------------------------------------------------------
    # DEVOLVER OBJETO PROBLEMA
    # -----------------------------------------------------------
    return Problema(
        num_nodos=num_nodos,
        num_hubs=num_hubs,
        num_paquetes=num_paquetes,
        capacidad_camion=capacidad,
        deposito_id=deposito,
        nodos=nodos,
        hubs=hubs,
        paquetes=paquetes,
        grafo=grafo
    )


# ---------------------------------------------------------------
# IMPRESIÓN DE RESUMEN
# ---------------------------------------------------------------

def imprimir_resumen(problema: Problema):
    print("==============================================================")
    print("📦 RESUMEN DEL PROBLEMA LEÍDO")
    print("--------------------------------------------------------------")
    print(f"Nodos totales        : {problema.num_nodos}")
    print(f"Hubs disponibles     : {problema.num_hubs}")
    print(f"Paquetes a entregar  : {problema.num_paquetes}")
    print(f"Capacidad del camión : {problema.capacidad_camion}")
    print(f"Nodo depósito (origen): {problema.deposito_id}")
    print("--------------------------------------------------------------")
    if problema.hubs:
        h0 = list(problema.hubs.values())[0]
        print(f"Ejemplo Hub: ID {h0.id}, costo {h0.costo_activacion:.2f}")
    if problema.paquetes:
        p0 = problema.paquetes[0]
        print(f"Ejemplo Paquete: {p0.id_nodo_origen} → {p0.id_nodo_destino}")
    print("==============================================================\n")
