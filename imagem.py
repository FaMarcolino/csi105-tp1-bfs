"""
Leitura do bitmap e classificação de cada pixel.

Cada pixel recebe uma das categorias abaixo:
    PRETO   -> obstáculo (não gera arestas)
    LIVRE   -> área por onde o equipamento pode passar (branco)
    ORIGEM  -> pixel vermelho (posição atual do equipamento)
    DESTINO -> pixel verde (área de manutenção)

ORIGEM e DESTINO também são "não pretos", portanto também são nós transitáveis.
"""
import numpy as np
from PIL import Image

PRETO, LIVRE, ORIGEM, DESTINO = 0, 1, 2, 3

# Diferença mínima entre o canal dominante e os outros dois para considerar
# o pixel vermelho/verde. Num .bmp o vermelho é (255,0,0) e o verde (0,255,0),
# então qualquer valor razoável funciona; a folga existe para tolerar imagens
# levemente alteradas (antialiasing, conversões, etc.).
LIMIAR_COR = 60
# Brilho médio abaixo do qual o pixel é considerado preto.
LIMIAR_PRETO = 128


def carregar_imagem(caminho):
    """Abre a imagem e devolve um array numpy (altura x largura x 3) em RGB."""
    img = Image.open(caminho).convert("RGB")
    return np.asarray(img, dtype=np.int16)


def classificar_pixels(rgb):
    """Devolve uma matriz (altura x largura) com a categoria de cada pixel."""
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]

    vermelho = (r - np.maximum(g, b)) >= LIMIAR_COR
    verde = (g - np.maximum(r, b)) >= LIMIAR_COR
    preto = (rgb.mean(axis=2) < LIMIAR_PRETO) & ~vermelho & ~verde

    tipos = np.full(r.shape, LIVRE, dtype=np.uint8)
    tipos[preto] = PRETO
    tipos[vermelho] = ORIGEM
    tipos[verde] = DESTINO
    return tipos


def desenhar_caminho(caminho_imagem, caminho, saida=None, escala=None):
    """
    Gera uma cópia da imagem com o caminho desenhado em azul.

    - caminho: lista de coordenadas (linha, coluna) do início ao fim.
    - escala: fator de ampliação (útil para imagens minúsculas como a toy.bmp).
      Se None, é escolhido automaticamente.
    Retorna o objeto PIL.Image (e salva em `saida`, se informado).
    """
    img = Image.open(caminho_imagem).convert("RGB")
    larg, alt = img.size

    if escala is None:
        escala = max(1, 400 // max(larg, alt))  # imagens pequenas ficam visíveis
    if escala > 1:
        img = img.resize((larg * escala, alt * escala), Image.NEAREST)

    from PIL import ImageDraw
    desenho = ImageDraw.Draw(img)

    if caminho:
        # Em imagens grandes uma linha de 1 px some; engrossamos proporcionalmente.
        espessura = max(1, escala // 3, max(larg, alt) // 500)
        pontos = [(c * escala + escala // 2, l * escala + escala // 2) for l, c in caminho]
        if len(pontos) > 1:
            desenho.line(pontos, fill=(0, 90, 255), width=espessura, joint="curve")

        raio = max(2, espessura * 2, escala // 3)
        for (x, y), cor in ((pontos[0], (255, 0, 0)), (pontos[-1], (0, 200, 0))):
            desenho.ellipse([x - raio, y - raio, x + raio, y + raio],
                            fill=cor, outline=(0, 0, 0))

    if saida:
        img.save(saida)
    return img
