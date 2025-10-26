# ===============================================================
# main.py
# ---------------------------------------------------------------
# TPO - Optimización de Rutas con Hubs (UADE)
#
# Selección automática:
#   - Casos Pequeño/Mediano: EXACTO (Backtracking + DP + Poda)
#   - Caso Grande: METAHEURÍSTICA (Greedy + SA) con hubs
# ===============================================================

import sys
import time
from lector_base import leer_archivo, imprimir_resumen
from utils import escribir_solucion
from dijkstra import construir_matriz_costos
from backtracking import resolver_cvrp_sin_hubs
from heuristica import resolver_con_hubs_metaheuristica

def es_caso_grande(num_nodos: int, num_paquetes: int) -> bool:
    # Umbrales razonables (ajustables) según consigna típica:
    # grande ~ 500 nodos, 150 paquetes. Dejamos margen por si cambian.
    return (num_nodos >= 300) or (num_paquetes >= 80)

def main():
    if len(sys.argv) != 2:
        print("Uso: python main.py <caso.txt>")
        sys.exit(1)

    inicio = time.time()
    problema = leer_archivo(sys.argv[1])
    imprimir_resumen(problema)

    print("\nCalculando matriz de costos mínimos (Dijkstra para todos los nodos)...")
    matriz_costos = construir_matriz_costos(problema)
    print("✅ Matriz de costos calculada correctamente.\n")

    if es_caso_grande(problema.num_nodos, problema.num_paquetes):
        # =======================
        #   CASO GRANDE (Hubs)
        # =======================
        print("Caso DETECTADO: GRANDE → Metaheurística con Hubs (Greedy + SA)")
        hubs, ruta, costo_total, costo_dist = resolver_con_hubs_metaheuristica(
            problema, matriz_costos, seed=42
        )
        costo_hubs = sum(problema.hubs[h].costo_activacion for h in hubs)
        archivo_salida = "solucion_grande.txt"
    else:
        # ======================================
        #   CASO PEQUEÑO/MEDIANO (Exacto, sin hubs)
        # ======================================

        # Caso pequeño/mediano (exacto, sin hubs)
        print("Caso DETECTADO: PEQUEÑO/MEDIANO → Backtracking exacto (sin hubs)")
        costo_dist, ruta, hubs = resolver_cvrp_sin_hubs(problema, matriz_costos)
        costo_hubs = 0.0
        costo_total = costo_dist

        # 👉 nombrado automático de salida
        archivo_salida = "solucion_pequeno.txt" if problema.num_nodos <= 30 else "solucion_mediano.txt"

    tiempo = time.time() - inicio

    escribir_solucion(
        hubs, ruta, costo_total, costo_dist, costo_hubs, tiempo, archivo_salida
    )

    print(f"✅ Solución escrita en '{archivo_salida}'")
    print(f"   COSTO_TOTAL: {costo_total:.2f}")
    print(f"   DISTANCIA_TOTAL: {costo_dist:.2f}")
    print(f"   HUBS_ACTIVADOS: {len(hubs)} → {hubs}")
    print(f"   LONGITUD_RUTA: {len(ruta)} nodos")
    print(f"   TIEMPO_EJECUCION: {tiempo:.3f} segundos")

if __name__ == "__main__":
    main()
