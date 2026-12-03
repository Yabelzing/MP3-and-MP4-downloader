"""
MP3 e MP4 Downloader
Baixa o vídeo (MP4) ou só o áudio (MP3) de um link, usando yt-dlp + ffmpeg.
"""

import os
import queue
import shutil
import sys
import threading
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

try:
    import yt_dlp
except ImportError:
    tk.Tk().withdraw()
    messagebox.showerror(
        "Dependência faltando",
        "O pacote yt-dlp não está instalado.\nRode o arquivo instalar.bat primeiro.",
    )
    sys.exit(1)

# pythonw (sem console) deixa stdout/stderr como None; o yt-dlp precisa de algum destino
if sys.stdout is None:
    sys.stdout = open(os.devnull, "w", encoding="utf-8")
if sys.stderr is None:
    sys.stderr = open(os.devnull, "w", encoding="utf-8")

APP_DIR = Path(__file__).resolve().parent
# Quando empacotado com PyInstaller, os arquivos embutidos ficam em sys._MEIPASS
RES_DIR = Path(getattr(sys, "_MEIPASS", APP_DIR))
BIN_DIR = APP_DIR / "bin"
ICONE = RES_DIR / "app.ico"
PASTA_PADRAO = Path.home() / "Downloads"


def localizar_ffmpeg():
    """Retorna a pasta do ffmpeg, ou None se não encontrar."""
    # 0) ffmpeg embutido no .exe (versão instalada)
    embutido = RES_DIR / "bin" / "ffmpeg.exe"
    if getattr(sys, "frozen", False) and embutido.exists():
        return str(embutido.parent)
    # 1) ffmpeg na pasta bin do projeto
    local = BIN_DIR / ("ffmpeg.exe" if os.name == "nt" else "ffmpeg")
    if local.exists():
        return str(BIN_DIR)
    # 2) ffmpeg instalado no sistema (PATH)
    if shutil.which("ffmpeg"):
        return None  # yt-dlp acha sozinho
    # 3) ffmpeg que vem com o pacote imageio-ffmpeg: copia para ./bin
    try:
        import imageio_ffmpeg

        origem = Path(imageio_ffmpeg.get_ffmpeg_exe())
        BIN_DIR.mkdir(exist_ok=True)
        shutil.copy2(origem, local)
        return str(BIN_DIR)
    except Exception:
        return None


def ffmpeg_disponivel(pasta):
    return pasta is not None or shutil.which("ffmpeg") is not None


class App:
    def __init__(self, root):
        self.root = root
        self.root.title("MP3 e MP4 Downloader")
        self.root.geometry("620x420")
        self.root.minsize(520, 380)
        if ICONE.exists():
            try:
                self.root.iconbitmap(default=str(ICONE))
            except tk.TclError:
                pass

        self.fila = queue.Queue()
        self.baixando = False
        self.ffmpeg_dir = localizar_ffmpeg()

        frm = ttk.Frame(root, padding=14)
        frm.pack(fill="both", expand=True)
        frm.columnconfigure(1, weight=1)

        ttk.Label(frm, text="Link:").grid(row=0, column=0, sticky="w")
        self.url = tk.StringVar()
        ent = ttk.Entry(frm, textvariable=self.url)
        ent.grid(row=0, column=1, columnspan=2, sticky="ew", pady=4)
        ent.focus()
        ent.bind("<Return>", lambda e: self.iniciar())

        ttk.Label(frm, text="Formato:").grid(row=1, column=0, sticky="w")
        self.formato = tk.StringVar(value="mp4")
        box = ttk.Frame(frm)
        box.grid(row=1, column=1, sticky="w", pady=4)
        ttk.Radiobutton(box, text="Vídeo (MP4)", value="mp4", variable=self.formato).pack(side="left")
        ttk.Radiobutton(box, text="Só áudio (MP3)", value="mp3", variable=self.formato).pack(side="left", padx=12)

        ttk.Label(frm, text="Salvar em:").grid(row=2, column=0, sticky="w")
        self.pasta = tk.StringVar(value=str(PASTA_PADRAO))
        ttk.Entry(frm, textvariable=self.pasta).grid(row=2, column=1, sticky="ew", pady=4)
        ttk.Button(frm, text="Escolher...", command=self.escolher_pasta).grid(row=2, column=2, padx=(6, 0))

        self.botao = ttk.Button(frm, text="Baixar", command=self.iniciar)
        self.botao.grid(row=3, column=0, columnspan=3, pady=10, sticky="ew")

        self.progresso = ttk.Progressbar(frm, mode="determinate", maximum=100)
        self.progresso.grid(row=4, column=0, columnspan=3, sticky="ew")
        self.status = tk.StringVar(value="Cole um link e clique em Baixar.")
        ttk.Label(frm, textvariable=self.status).grid(row=5, column=0, columnspan=3, sticky="w", pady=4)

        self.log = tk.Text(frm, height=10, state="disabled", wrap="word")
        self.log.grid(row=6, column=0, columnspan=3, sticky="nsew")
        frm.rowconfigure(6, weight=1)

        if not ffmpeg_disponivel(self.ffmpeg_dir):
            self.escrever(
                "AVISO: ffmpeg não encontrado. MP3 e vídeos em alta qualidade precisam dele.\n"
                "Rode instalar.bat de novo ou instale o ffmpeg (veja o LEIA-ME)."
            )

        self.root.after(100, self.processar_fila)

    # ---------- interface ----------
    def escolher_pasta(self):
        p = filedialog.askdirectory(initialdir=self.pasta.get() or str(PASTA_PADRAO))
        if p:
            self.pasta.set(p)

    def escrever(self, texto):
        self.log.configure(state="normal")
        self.log.insert("end", texto + "\n")
        self.log.see("end")
        self.log.configure(state="disabled")

    def processar_fila(self):
        try:
            while True:
                tipo, valor = self.fila.get_nowait()
                if tipo == "progresso":
                    self.progresso["value"] = valor
                elif tipo == "status":
                    self.status.set(valor)
                elif tipo == "log":
                    self.escrever(valor)
                elif tipo == "fim":
                    self.baixando = False
                    self.botao.configure(state="normal")
                    ok, msg = valor
                    self.status.set(msg)
                    if ok:
                        self.progresso["value"] = 100
                    else:
                        messagebox.showerror("Erro", msg)
        except queue.Empty:
            pass
        self.root.after(100, self.processar_fila)

    def iniciar(self):
        if self.baixando:
            return
        url = self.url.get().strip()
        if not url:
            messagebox.showwarning("Falta o link", "Cole um link primeiro.")
            return
        pasta = Path(self.pasta.get().strip() or PASTA_PADRAO)
        try:
            pasta.mkdir(parents=True, exist_ok=True)
        except OSError as e:
            messagebox.showerror("Pasta inválida", str(e))
            return
        if self.formato.get() == "mp3" and not ffmpeg_disponivel(self.ffmpeg_dir):
            messagebox.showerror("ffmpeg necessário", "Para gerar MP3 é preciso o ffmpeg. Veja o LEIA-ME.")
            return

        self.baixando = True
        self.botao.configure(state="disabled")
        self.progresso["value"] = 0
        self.escrever(f"> {url}")
        threading.Thread(
            target=self.baixar, args=(url, self.formato.get(), pasta), daemon=True
        ).start()

    # ---------- download ----------
    def gancho_progresso(self, d):
        if d["status"] == "downloading":
            total = d.get("total_bytes") or d.get("total_bytes_estimate")
            if total:
                self.fila.put(("progresso", d.get("downloaded_bytes", 0) * 100 / total))
            vel = (d.get("_speed_str") or "").strip()
            eta = (d.get("_eta_str") or "").strip()
            self.fila.put(("status", f"Baixando... {vel}  restante: {eta}"))
        elif d["status"] == "finished":
            self.fila.put(("status", "Processando o arquivo (ffmpeg)..."))

    def baixar(self, url, formato, pasta):
        opcoes = {
            "outtmpl": str(pasta / "%(title)s.%(ext)s"),
            "noplaylist": True,
            "progress_hooks": [self.gancho_progresso],
            "quiet": True,
            "noprogress": True,
            "no_warnings": True,
            "windowsfilenames": True,
        }
        if self.ffmpeg_dir:
            opcoes["ffmpeg_location"] = self.ffmpeg_dir

        if formato == "mp3":
            opcoes["format"] = "bestaudio/best"
            opcoes["postprocessors"] = [
                {"key": "FFmpegExtractAudio", "preferredcodec": "mp3", "preferredquality": "192"}
            ]
        else:
            if ffmpeg_disponivel(self.ffmpeg_dir):
                # melhor vídeo + melhor áudio, juntados num MP4
                # prefere H.264 + AAC, que abre em qualquer player do Windows
                opcoes["format"] = (
                    "bv*[vcodec^=avc]+ba[ext=m4a]/bv*[ext=mp4]+ba[ext=m4a]/bv*+ba/b[ext=mp4]/b"
                )
                opcoes["merge_output_format"] = "mp4"
                opcoes["postprocessors"] = [{"key": "FFmpegVideoRemuxer", "preferedformat": "mp4"}]
            else:
                # sem ffmpeg: só arquivos que já vêm com áudio e vídeo juntos
                opcoes["format"] = "b[ext=mp4]/b"

        try:
            with yt_dlp.YoutubeDL(opcoes) as ydl:
                info = ydl.extract_info(url, download=True)
                titulo = info.get("title", "arquivo") if info else "arquivo"
            self.fila.put(("log", f"OK: {titulo} ({formato.upper()}) salvo em {pasta}"))
            self.fila.put(("fim", (True, "Pronto!")))
        except yt_dlp.utils.DownloadError as e:
            msg = str(e).replace("ERROR: ", "")
            self.fila.put(("log", f"Falhou: {msg}"))
            self.fila.put(("fim", (False, "Não foi possível baixar esse link.\n\n" + msg)))
        except Exception as e:
            self.fila.put(("log", f"Erro inesperado: {e}"))
            self.fila.put(("fim", (False, f"Erro inesperado: {e}")))


def main():
    # Sem isso, o Windows agrupa a janela com o pythonw.exe e mostra o ícone do Python na barra de tarefas
    if os.name == "nt":
        try:
            import ctypes
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("Jose.MP3eMP4Downloader")
        except Exception:
            pass
    root = tk.Tk()
    try:
        ttk.Style().theme_use("vista" if os.name == "nt" else "clam")
    except tk.TclError:
        pass
    App(root)
    root.mainloop()


if __name__ == "__main__":
    main()
