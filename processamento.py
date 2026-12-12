"""Junta as etapas: imagem -> grafo -> BFS -> setas. Usado pelo main e pela GUI."""
import time

from imagem import carregar_imagem, classificar_pixels
from grafo import Grafo
from busca import busca_em_largura, caminho_em_setas, caminho_em_coordenadas


def processar(caminho_arquivo):
    t0 = time.perf_counter()
    tipos = classificar_pixels(carregar_imagem(caminho_arquivo))
    grafo = Grafo(tipos)
    t1 = time.perf_counter()
    caminho = busca_em_largura(grafo)
    t2 = time.perf_counter()

    resultado = {
        "grafo": grafo,
        "encontrou": caminho is not None,
        "setas": [],
        "coordenadas": [],
        "tempo_grafo": t1 - t0,
        "tempo_busca": t2 - t1,
    }
    if caminho is not None:
        resultado["setas"] = caminho_em_setas(grafo, caminho)
        resultado["coordenadas"] = caminho_em_coordenadas(grafo, caminho)
    return resultado
