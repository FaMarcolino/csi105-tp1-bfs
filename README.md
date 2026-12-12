# TP1 – Deslocamento de equipamentos em projetos BIM (BFS)

CSI105 – Algoritmos e Estruturas de Dados III – UFOP/DECSI – 2026/2

## Integrantes do grupo

| Nome | Matrícula |
|---|---|
| Luan Henrique Pais | 24.2.8118 |
| Fabian Giovanna Marcolino dos Santos | 24.2.8130 |

## Como executar (passo a passo)

Os comandos abaixo funcionam no Prompt de Comando (cmd) e no PowerShell do Windows.
No Windows use `py`; se ele não existir no seu computador (ou no Linux/macOS), troque
`py` por `python` (ou `python3`).

**Passo 1 – Ter o Python.** Precisa do Python 3.10 ou mais novo. Para conferir:

```
py --version
```

A interface gráfica usa `tkinter`, que já vem com o Python no Windows/macOS
(no Linux: `sudo apt install python3-tk`).

**Passo 2 – Entrar na pasta do trabalho.** Todos os comandos seguintes devem ser
executados dentro da pasta `csi105-tp1-bfs` (a que contém o `main.py`):

```
cd caminho\ate\a\pasta\csi105-tp1-bfs
```

Se aparecer o erro `can't open file '...main.py'`, é porque o terminal não está nessa pasta.

**Passo 3 – Instalar as dependências (só na primeira vez).**

```
pip install -r requirements.txt
```

Isso instala o `pillow` (leitura e desenho de imagens) e o `numpy` (montagem rápida do
grafo). Se elas já estiverem instaladas, o pip apenas avisa "Requirement already satisfied".

**Passo 4 – Rodar o programa.** Escolha um dos modos:

| Modo | Comando | O que acontece |
|---|---|---|
| Texto (como no enunciado) | `py main.py` | Pede o arquivo (`Informe o arquivo bitmap:`); digite, por exemplo, `exemplos/toy.bmp` |
| Texto, arquivo direto | `py main.py exemplos/toy.bmp` | Processa o arquivo informado, sem perguntar |
| Interface gráfica (pontos extras) | `py main.py --gui` | Abre uma janela para escolher a imagem e ver o caminho desenhado |

**Passo 5 – Usar a interface gráfica** (`py main.py --gui`):

1. Clique em **Abrir imagem…** e escolha um arquivo `.bmp` ou `.png`.
2. Aguarde alguns instantes. A janela mostra a imagem com o caminho em azul
   (origem em vermelho, destino em verde), o número de passos e as setas.
3. Se não houver caminho, aparece o aviso "Não é possível deslocar esse equipamento".
4. Clique em **Salvar imagem do caminho…** para gravar o resultado em PNG.

**Passo 6 – Usar uma imagem própria.** A imagem deve ser `.bmp` ou `.png`, com
obstáculos em preto, espaço livre em branco, o equipamento em **vermelho** (255,0,0) e
a área de manutenção em **verde** (0,255,0). Sem o vermelho ou o verde o programa avisa
o erro e não calcula o caminho. Evite `.jpg`, pois a compressão altera as cores.

No modo texto, a imagem com o caminho é salva ao lado do arquivo de entrada, com o
sufixo `_caminho.png`.

### Exemplo de saída do modo texto

```
Informe o arquivo bitmap: exemplos/toy.bmp
Processando...
(grafo: 108 nós, 115 arestas | montagem 0.01s, BFS 0.00s)
É possível deslocar o equipamento:
↑ ↑ ↑ ↑ ↑ ↑ → → → ↑ ↑ → → → →

Total de passos: 15
Resumo: ↑×6 →×3 ↑×2 →×4
Imagem com o caminho salva em: exemplos/toy_caminho.png
```

O caminho tem 15 passos, o mesmo comprimento do exemplo do enunciado
(`↑×4 →×7 ↑×4`). Os dois são caminhos mínimos. Quando há empate, a BFS fica
com o que encontra primeiro, e isso depende da ordem em que os vizinhos são
explorados (↑, →, ↓, ←).

## Roteiro de testes

A pasta `exemplos/` tem três imagens de teste: `toy.bmp` (exemplo do enunciado, 12×9),
`toy_sem_caminho.bmp` (equipamento cercado por obstáculos) e `planta.bmp` (planta
2500×600 com origem e destino marcados).

Rodando a partir da pasta `csi105-tp1-bfs`, estes são os resultados esperados:

| Comando | Resultado esperado |
|---|---|
| `py main.py exemplos/toy.bmp` | `É possível deslocar o equipamento:` e **15 passos** |
| `py main.py exemplos/toy_sem_caminho.bmp` | `Não é possível deslocar o equipamento até a área de manutenção.` |
| `py main.py exemplos/planta.bmp` | **1481 passos** (1.500.000 nós; menos de 1 segundo) |
| `py main.py nada.bmp` | `Arquivo 'nada.bmp' não encontrado.` |

Teste de arquivo que não é imagem (funciona no cmd e no PowerShell):

```
echo isto nao e imagem > falso.bmp
py main.py falso.bmp
del falso.bmp
```

Resultado esperado do segundo comando: `Erro: 'falso.bmp' não é uma imagem válida (use .bmp ou .png).`

Na interface gráfica (`py main.py --gui`) abra os mesmos arquivos de `exemplos/` e
confira os mesmos resultados. Se escolher um arquivo que não é imagem (selecionando
"Todos" na caixa de tipos), aparece uma mensagem de erro e o botão **Abrir imagem…**
continua funcionando.

## Estrutura

| Arquivo | Responsabilidade |
|---|---|
| `main.py` | Interação com o usuário (modo texto) e ponto de entrada da GUI |
| `imagem.py` | Leitura do bitmap, classificação dos pixels (preto/livre/vermelho/verde) e desenho do caminho |
| `grafo.py` | Classe `Grafo`: um nó por pixel, arestas entre vizinhos não pretos |
| `busca.py` | Busca em largura, reconstrução do caminho e conversão para setas |
| `processamento.py` | Junta as etapas (usado pelo modo texto e pela GUI) |
| `gui.py` | Interface gráfica em Tkinter |
| `exemplos/` | Imagens de teste e resultados |

## Modelagem

* **Nós:** cada pixel é um nó. O id é `linha * largura + coluna`, e a coordenada
  volta por `divmod(id, largura)`.
* **Arestas:** entre pixels vizinhos na vizinhança 4 (cima, baixo, esquerda,
  direita) quando nenhum dos dois é preto. O peso é sempre 1, então não é armazenado.
  Os pixels vermelho e verde também contam como transitáveis.
* **Representação:** lista de adjacência no formato compacto **CSR**, com dois
  vetores (`inicio` e `adj`). Os vizinhos de `u` ficam em
  `adj[inicio[u] : inicio[u+1]]`. É uma lista de adjacência "achatada", que cabe
  na memória mesmo para a planta de 2500×600 (1,5 milhão de nós).
* **Busca:** BFS a partir do pixel vermelho, que para no primeiro pixel verde
  retirado da fila. Como todos os pesos são 1, o caminho encontrado tem o
  **menor número de passos**. Se o "ponto" vermelho tiver vários pixels, todos
  entram na fila inicial (BFS multi-origem). Complexidade: **O(V + E)**.
* **Saída:** o vetor `pai[]` é percorrido do destino até a origem e cada par de
  nós consecutivos vira uma seta, conforme a diferença de coordenadas.

## Observações

* Use arquivos **.bmp/.png**. Em JPG a compressão altera as cores, e os pixels
  vermelho/verde podem deixar de ser reconhecidos.
* A classificação aceita uma pequena tolerância de cor (`LIMIAR_COR` e
  `LIMIAR_PRETO` em `imagem.py`).
