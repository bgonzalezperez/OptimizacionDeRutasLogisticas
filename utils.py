from typing import List

def escribir_solucion(hubs_activados: List[int],
                      ruta: List[int],
                      costo_total: float,
                      distancia: float,
                      costo_hubs: float,
                      tiempo_seg: float,
                      ruta_archivo: str = "solucion.txt") -> None:
    with open(ruta_archivo, "w", encoding="utf-8") as f:
        f.write("// --- HUBS ACTIVADOS ---\n")
        for h in hubs_activados:
            f.write(f"{h}\n")
        f.write("\n// --- RUTA OPTIMA ---\n")
        f.write(" -> ".join(map(str, ruta)) + "\n\n")
        f.write("// --- METRICAS ---\n")
        f.write(f"COSTO_TOTAL: {costo_total:.2f}\n")
        f.write(f"DISTANCIA_RECORRIDA: {distancia:.2f}\n")
        f.write(f"COSTO_HUBS: {costo_hubs:.2f}\n")
        f.write(f"TIEMPO_EJECUCION: {tiempo_seg:.6f} segundos\n")
