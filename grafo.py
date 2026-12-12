"""
Grafo construído a partir do bitmap.

Modelagem (conforme o enunciado):
  * cada pixel é um nó; o nó guarda suas coordenadas (linha, coluna);
  * existe aresta entre dois pixels vizinhos (cima, baixo, esquerda, direita)
    se nenhum dos dois for preto;
  * todas as arestas têm peso 1 (por isso não armazenamos pesos).

Representação: lista de adjacência no formato compacto CSR
(Compressed Sparse Row). Em vez de uma lista Python para cada nó — o que
consumiria muita memória numa planta de 2500 x 600 = 1,5 milhão de pixels —
usamos dois vetores:

    inicio[u] .. inicio[u+1]-1  -> posições em `adj` com os vizinhos de u
    adj[k]                      -> id de um vizinho

É exatamente uma lista de adjacência, só que "achatada" num vetor único.
O id de um nó é  u = linha * largura + coluna,  então a coordenada de
qualquer nó é recuperada em O(1) por divmod.
"""
import numpy as np

from imagem import PRETO

# Deslocamentos (d_linha, d_coluna) e a seta correspondente.
# A ordem define a preferência de exploração da BFS.
DIRECOES = [(-1, 0, "↑"), (0, 1, "→"), (1, 0, "↓"), (0, -1, "←")]


class Grafo:
    def __init__(self, tipos):
        """`tipos` é a matriz de categorias produzida por imagem.classificar_pixels."""
        self.altura, self.largura = tipos.shape
        self.num_nos = self.altura * self.largura
        self.tipos = tipos.ravel()           # categoria de cada nó, indexada pelo id
        self._construir_arestas(tipos)

    # ------------------------------------------------------------------ #
    def _construir_arestas(self, tipos):
        """Cria as arestas entre vizinhos não pretos (operações vetorizadas)."""
        alt, larg = self.altura, self.largura
        livre = tipos != PRETO
        ids = np.arange(self.num_nos, dtype=np.int64).reshape(alt, larg)

        origens, destinos, ordem = [], [], []
        for k, (dl, dc, _) in enumerate(DIRECOES):
            # Recorte da matriz em que o vizinho (l+dl, c+dc) existe.
            l0, l1 = max(0, -dl), alt - max(0, dl)
            c0, c1 = max(0, -dc), larg - max(0, dc)
            aqui = livre[l0:l1, c0:c1]
            vizinho = livre[l0 + dl:l1 + dl, c0 + dc:c1 + dc]
            ok = aqui & vizinho                # nenhum dos dois é preto

            origens.append(ids[l0:l1, c0:c1][ok])
            destinos.append(ids[l0 + dl:l1 + dl, c0 + dc:c1 + dc][ok])
            ordem.append(np.full(ok.sum(), k, dtype=np.int8))

        origens = np.concatenate(origens)
        destinos = np.concatenate(destinos)
        ordem = np.concatenate(ordem)

        # Ordena por nó de origem (e, dentro dele, pela ordem das direções).
        idx = np.lexsort((ordem, origens))
        origens, destinos = origens[idx], destinos[idx]

        grau = np.bincount(origens, minlength=self.num_nos)
        self.inicio = np.zeros(self.num_nos + 1, dtype=np.int64)
        np.cumsum(grau, out=self.inicio[1:])
        self.adj = destinos
        self.num_arestas = len(destinos) // 2   # cada aresta aparece nos dois sentidos

    # ------------------------------------------------------------------ #
    def coordenada(self, u):
        """(linha, coluna) do nó u."""
        return divmod(int(u), self.largura)

    def id_no(self, linha, coluna):
        return linha * self.largura + coluna

    def vizinhos(self, u):
        return self.adj[self.inicio[u]:self.inicio[u + 1]]

    def nos_do_tipo(self, tipo):
        return np.flatnonzero(self.tipos == tipo)
