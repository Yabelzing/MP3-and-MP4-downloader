"""
Gera o instalador do MP3 e MP4 Downloader para Windows.

Passos:
  1. Converte o ícone da pasta (.ico, .png ou .jpg) para app.ico
  2. Copia o ffmpeg para dentro do pacote
  3. Gera o .exe com PyInstaller (Python e dependências embutidos)
  4. Gera o instalador com Inno Setup (instalador\\MP3eMP4Downloader-Setup.exe)

Rode com:  build.bat   (ou .venv\\Scripts\\python build.py)
"""

import shutil
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
NOME = "MP3eMP4Downloader"


def passo(msg):
    print(f"\n=== {msg} ===", flush=True)


def preparar_icone():
    passo("Ícone")
    if (RAIZ / "app.ico").exists():
        print("Usando app.ico (apague-o para gerar a partir de outra imagem).")
        return RAIZ / "app.ico"
    from PIL import Image

    candidatos = [p for p in RAIZ.iterdir()
                  if p.suffix.lower() in (".ico", ".png", ".jpg", ".jpeg") and p.name != "app.ico"]
    if not candidatos:
        sys.exit("Nenhum ícone (.ico/.png/.jpg) encontrado na pasta.")
    # prefere .ico, depois .png
    candidatos.sort(key=lambda p: {".ico": 0, ".png": 1}.get(p.suffix.lower(), 2))
    origem = candidatos[0]
    print(f"Usando {origem.name}")
    img = Image.open(origem).convert("RGBA")
    # deixa quadrado, centralizado, sem distorcer
    lado = max(img.size)
    quadrado = Image.new("RGBA", (lado, lado), (0, 0, 0, 0))
    quadrado.paste(img, ((lado - img.width) // 2, (lado - img.height) // 2))
    destino = RAIZ / "app.ico"
    quadrado.save(destino, sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
    return destino


def preparar_ffmpeg():
    passo("ffmpeg")
    import imageio_ffmpeg

    pasta = RAIZ / "build_bin"
    pasta.mkdir(exist_ok=True)
    destino = pasta / "ffmpeg.exe"
    shutil.copy2(imageio_ffmpeg.get_ffmpeg_exe(), destino)
    print(f"ffmpeg copiado para {destino}")
    return destino


def gerar_exe(icone, ffmpeg):
    passo("PyInstaller (gerando o .exe)")
    sep = ";"  # separador do --add-data no Windows
    subprocess.run([
        sys.executable, "-m", "PyInstaller",
        "--noconfirm", "--clean", "--windowed",
        "--name", NOME,
        "--icon", str(icone),
        "--add-data", f"{icone}{sep}.",
        "--add-binary", f"{ffmpeg}{sep}bin",
        "--collect-submodules", "yt_dlp",
        str(RAIZ / "downloader.py"),
    ], check=True, cwd=RAIZ)
    print(f"Pronto: dist\\{NOME}\\{NOME}.exe")


def achar_iscc():
    for p in [shutil.which("ISCC"),
              r"C:\Program Files (x86)\Inno Setup 6\ISCC.exe",
              r"C:\Program Files\Inno Setup 6\ISCC.exe",
              str(Path.home() / r"AppData\Local\Programs\Inno Setup 6\ISCC.exe")]:
        if p and Path(p).exists():
            return p
    return None


def gerar_instalador():
    passo("Inno Setup (gerando o instalador)")
    iscc = achar_iscc()
    if not iscc:
        print("Inno Setup não encontrado. Tentando instalar com winget...")
        subprocess.run(["winget", "install", "-e", "--id", "JRSoftware.InnoSetup",
                        "--accept-package-agreements", "--accept-source-agreements"])
        iscc = achar_iscc()
    if not iscc:
        sys.exit("Instale o Inno Setup 6 (https://jrsoftware.org/isdl.php) e rode de novo.")
    subprocess.run([iscc, str(RAIZ / "instalador.iss")], check=True, cwd=RAIZ)
    print(f"\nINSTALADOR PRONTO: {RAIZ / 'instalador' / (NOME + '-Setup.exe')}")


if __name__ == "__main__":
    icone = preparar_icone()
    ffmpeg = preparar_ffmpeg()
    gerar_exe(icone, ffmpeg)
    gerar_instalador()
