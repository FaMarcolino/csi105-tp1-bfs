"""
Trabalho Prático I - CSI105 Algoritmos e Estruturas de Dados III (UFOP/DECSI)
Deslocamento de equipamentos em projetos BIM via busca em largura.

Uso:
    python main.py            -> modo texto (pede o arquivo bitmap)
    python main.py --gui      -> interface gráfica (pontos extras)
    python main.py toy.bmp    -> modo texto, já informando o arquivo
"""
import os
import sys

from busca import resumir_setas
from imagem import desenhar_caminho
from processamento import processar


def modo_texto(arquivo=None):
    if arquivo is None:
        arquivo = input("Informe o arquivo bitmap: ").strip().strip('"').strip("<>").strip()

    if not os.path.isfile(arquivo):
        print(f"Arquivo '{arquivo}' não encontrado.")
        return

    print("Processando...")
    try:
        r = processar(arquivo)
    except ValueError as erro:
        print(f"Erro: {erro}")
        return
    except OSError:
        # Pillow levanta UnidentifiedImageError (subclasse de OSError) para
        # arquivos que não são imagens válidas.
        print(f"Erro: '{arquivo}' não é uma imagem válida (use .bmp ou .png).")
        return

    g = r["grafo"]
    print(f"(grafo: {g.num_nos} nós, {g.num_arestas} arestas | "
          f"montagem {r['tempo_grafo']:.2f}s, BFS {r['tempo_busca']:.2f}s)")

    if not r["encontrou"]:
        print("Não é possível deslocar o equipamento até a área de manutenção.")
        return

    setas = r["setas"]
    print("É possível deslocar o equipamento:")
    print(" ".join(setas))
    print(f"\nTotal de passos: {len(setas)}")
    print(f"Resumo: {resumir_setas(setas)}")

    base, _ = os.path.splitext(arquivo)
    saida = base + "_caminho.png"
    desenhar_caminho(arquivo, r["coordenadas"], saida)
    print(f"Imagem com o caminho salva em: {saida}")


if __name__ == "__main__":
    args = sys.argv[1:]
    if "--gui" in args:
        from gui import iniciar_gui
        iniciar_gui()
    else:
        modo_texto(args[0] if args else None)
