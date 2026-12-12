"""
Busca em largura (BFS) e conversão do caminho em setas.
"""
from collections import deque

from grafo import DIRECOES
from imagem import ORIGEM, DESTINO

_SETA = {(dl, dc): s for dl, dc, s in DIRECOES}


def busca_em_largura(grafo):
    """
    Executa a BFS a partir do(s) pixel(s) vermelho(s) até o primeiro pixel verde.

    Como todas as arestas têm peso 1, a BFS encontra o caminho com o MENOR
    número de passos. Se o "ponto vermelho" tiver mais de um pixel, todos
    entram na fila inicial (BFS com múltiplas origens) e o caminho parte
    daquele que estiver mais perto da área de manutenção.

    Retorna a lista de ids dos nós do caminho (origem ... destino),
    ou None se não houver caminho.
    Complexidade: O(V + E).
    """
    origens = grafo.nos_do_tipo(ORIGEM)
    if len(origens) == 0:
        raise ValueError("A imagem não possui pixel vermelho (posição do equipamento).")
    if len(grafo.nos_do_tipo(DESTINO)) == 0:
        raise ValueError("A imagem não possui pixel verde (área de manutenção).")

    # Listas Python são bem mais rápidas que arrays numpy no acesso item a item.
    inicio = grafo.inicio.tolist()
    adj = grafo.adj.tolist()
    tipos = grafo.tipos.tolist()

    pai = [-1] * grafo.num_nos          # pai[v] = nó de onde chegamos em v
    visitado = bytearray(grafo.num_nos)
    fila = deque()
    for s in origens.tolist():
        visitado[s] = 1
        fila.append(s)

    while fila:
        u = fila.popleft()
        if tipos[u] == DESTINO:
            return _reconstruir(pai, u)
        for k in range(inicio[u], inicio[u + 1]):
            v = adj[k]
            if not visitado[v]:
                visitado[v] = 1
                pai[v] = u
                fila.append(v)
    return None


def _reconstruir(pai, destino):
    caminho = [destino]
    while pai[caminho[-1]] != -1:
        caminho.append(pai[caminho[-1]])
    caminho.reverse()
    return caminho


def caminho_em_coordenadas(grafo, caminho):
    return [grafo.coordenada(u) for u in caminho]


def caminho_em_setas(grafo, caminho):
    """Converte a sequência de nós em uma lista de setas (↑ ↓ ← →)."""
    coords = caminho_em_coordenadas(grafo, caminho)
    return [_SETA[(l2 - l1, c2 - c1)] for (l1, c1), (l2, c2) in zip(coords, coords[1:])]


def resumir_setas(setas):
    """Versão compacta: ['↑','↑','→'] -> '↑×2 →×1'. Útil para caminhos longos."""
    if not setas:
        return ""
    partes, atual, cont = [], setas[0], 0
    for s in setas:
        if s == atual:
            cont += 1
        else:
            partes.append(f"{atual}×{cont}")
            atual, cont = s, 1
    partes.append(f"{atual}×{cont}")
    return " ".join(partes)
