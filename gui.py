"""
Interface gráfica (pontos extras): o usuário escolhe a imagem, o programa
processa e mostra a planta com o caminho desenhado, além das setas.
"""
import os
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from PIL import Image, ImageTk

from busca import resumir_setas
from imagem import desenhar_caminho
from processamento import processar


class Aplicacao(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("TP1 - Deslocamento de equipamentos (BFS)")
        self.geometry("1100x700")
        self.minsize(600, 400)

        self.arquivo = None            # caminho da imagem atualmente aberta
        self.imagem_resultado = None   # PIL.Image com o caminho desenhado
        self._foto = None              # referência do PhotoImage (evita o GC)

        # --- barra superior ---
        barra = ttk.Frame(self, padding=8)
        barra.pack(fill="x")
        self.botao_abrir = ttk.Button(barra, text="Abrir imagem…", command=self.abrir)
        self.botao_abrir.pack(side="left")
        self.botao_salvar = ttk.Button(barra, text="Salvar imagem do caminho…",
                                       command=self.salvar, state="disabled")
        self.botao_salvar.pack(side="left", padx=6)
        self.status = ttk.Label(barra, text="Escolha um bitmap para começar.")
        self.status.pack(side="left", padx=12)

        # --- área da imagem ---
        self.canvas = tk.Canvas(self, bg="#2b2b2b", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True, padx=8)
        self.canvas.bind("<Configure>", lambda e: self._mostrar_imagem())

        # --- legenda ---
        legenda = ttk.Frame(self, padding=(8, 4))
        legenda.pack(fill="x")
        for cor, texto in (("#ff0000", "Equipamento (origem)"),
                           ("#00c800", "Área de manutenção"),
                           ("#005aff", "Caminho encontrado (BFS)")):
            tk.Label(legenda, bg=cor, width=2).pack(side="left")
            ttk.Label(legenda, text=texto).pack(side="left", padx=(4, 14))

        # --- setas ---
        quadro = ttk.LabelFrame(self, text="Passos de deslocamento", padding=4)
        quadro.pack(fill="x", padx=8, pady=(0, 8))
        self.texto = tk.Text(quadro, height=5, wrap="word", font=("DejaVu Sans", 12))
        rolagem = ttk.Scrollbar(quadro, command=self.texto.yview)
        self.texto.configure(yscrollcommand=rolagem.set)
        rolagem.pack(side="right", fill="y")
        self.texto.pack(fill="x")

    # ------------------------------------------------------------------ #
    def abrir(self):
        arquivo = filedialog.askopenfilename(
            title="Selecione o bitmap",
            filetypes=[("Imagens", "*.bmp *.png *.jpg *.jpeg"), ("Todos", "*.*")])
        if not arquivo:
            return
        # Valida o arquivo ANTES de travar os botões: se não for uma imagem
        # válida, o usuário vê o erro e pode escolher outro arquivo.
        try:
            previa = desenhar_caminho(arquivo, [])
        except Exception:
            messagebox.showerror(
                "Erro", f"'{os.path.basename(arquivo)}' não é uma imagem válida (use .bmp ou .png).")
            return
        self.arquivo = arquivo
        self.botao_abrir.configure(state="disabled")
        self.botao_salvar.configure(state="disabled")
        self.status.configure(text=f"Processando {os.path.basename(arquivo)}…")
        self._definir_texto("")
        # Exibe a imagem original enquanto processa.
        self.imagem_resultado = previa
        self._mostrar_imagem()
        # Imagens grandes levam alguns segundos: processa fora da thread da GUI.
        threading.Thread(target=self._processar, args=(arquivo,), daemon=True).start()

    def _processar(self, arquivo):
        try:
            r = processar(arquivo)
            img = desenhar_caminho(arquivo, r["coordenadas"]) if r["encontrou"] else None
            self.after(0, self._exibir_resultado, r, img)
        except Exception as erro:  # mostra qualquer falha ao usuário
            self.after(0, self._exibir_erro, erro)

    def _exibir_resultado(self, r, img):
        self.botao_abrir.configure(state="normal")
        g = r["grafo"]
        info = f"{g.largura}×{g.altura} px | {g.num_nos} nós, {g.num_arestas} arestas"
        if not r["encontrou"]:
            self.status.configure(text=f"Sem caminho. ({info})")
            self._definir_texto("Não é possível deslocar o equipamento até a área de manutenção.")
            messagebox.showwarning("Resultado", "Não é possível deslocar esse equipamento.")
            return
        setas = r["setas"]
        self.imagem_resultado = img
        self._mostrar_imagem()
        self.botao_salvar.configure(state="normal")
        self.status.configure(text=f"É possível deslocar o equipamento: {len(setas)} passos. ({info})")
        self._definir_texto(f"Resumo: {resumir_setas(setas)}\n\n" + " ".join(setas))

    def _exibir_erro(self, erro):
        self.botao_abrir.configure(state="normal")
        self.status.configure(text="Erro ao processar.")
        messagebox.showerror("Erro", str(erro))

    def salvar(self):
        if self.imagem_resultado is None:
            return
        base = os.path.splitext(os.path.basename(self.arquivo))[0]
        destino = filedialog.asksaveasfilename(
            defaultextension=".png", initialfile=f"{base}_caminho.png",
            filetypes=[("PNG", "*.png"), ("BMP", "*.bmp")])
        if destino:
            self.imagem_resultado.save(destino)
            self.status.configure(text=f"Imagem salva em {destino}")

    # ------------------------------------------------------------------ #
    def _definir_texto(self, conteudo):
        self.texto.configure(state="normal")
        self.texto.delete("1.0", "end")
        self.texto.insert("1.0", conteudo)
        self.texto.configure(state="disabled")

    def _mostrar_imagem(self):
        """Ajusta a imagem ao tamanho do canvas mantendo a proporção."""
        if self.imagem_resultado is None:
            return
        cw, ch = max(self.canvas.winfo_width(), 1), max(self.canvas.winfo_height(), 1)
        iw, ih = self.imagem_resultado.size
        fator = min(cw / iw, ch / ih)
        novo = (max(1, int(iw * fator)), max(1, int(ih * fator)))
        filtro = Image.NEAREST if fator >= 1 else Image.LANCZOS
        self._foto = ImageTk.PhotoImage(self.imagem_resultado.resize(novo, filtro))
        self.canvas.delete("all")
        self.canvas.create_image(cw // 2, ch // 2, image=self._foto)


def iniciar_gui():
    Aplicacao().mainloop()


if __name__ == "__main__":
    iniciar_gui()
