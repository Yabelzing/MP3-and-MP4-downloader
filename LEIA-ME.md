# MP3 e MP4 Downloader

Programa simples para Windows: você cola um link, escolhe **Vídeo (MP4)** ou **Só áudio (MP3)** e ele salva o arquivo no seu computador.

Por baixo ele usa o [yt-dlp](https://github.com/yt-dlp/yt-dlp), que funciona com YouTube e com mais de mil outros sites, e o ffmpeg para converter (que é instalado automaticamente).

## Instalação (uma vez só)

1. Instale o **Python 3.10 ou mais novo**: https://www.python.org/downloads/
   Na primeira tela do instalador, marque **"Add python.exe to PATH"**.
2. Nesta pasta, dê dois cliques em **`instalar.bat`**. Ele cria um ambiente próprio (`.venv`) e baixa o yt-dlp e o ffmpeg. Leva um ou dois minutos.

## Uso

1. Dê dois cliques em **`iniciar.bat`**.
2. Cole o link, escolha MP4 ou MP3 e a pasta de destino (o padrão é a sua pasta Downloads).
3. Clique em **Baixar**. Quando terminar, aparece "Pronto!".

## Se um link parar de funcionar

Os sites mudam com frequência. Dê dois cliques em **`atualizar.bat`** para pegar a versão mais nova do yt-dlp. Isso resolve a maioria dos casos.

## Arquivos

| Arquivo | Para que serve |
|---|---|
| `downloader.py` | O programa (janela + lógica de download) |
| `instalar.bat` | Instala as dependências |
| `iniciar.bat` | Abre o programa |
| `atualizar.bat` | Atualiza o yt-dlp |
| `requirements.txt` | Lista de dependências (yt-dlp, imageio-ffmpeg) |
| `bin\` | Criada sozinha; guarda o `ffmpeg.exe` |
| `app.ico` | Ícone do app |
| `build.bat` / `build.py` | Gera o `.exe` e o instalador |
| `instalador.iss` | Configuração do instalador (Inno Setup) |

## Observações

- Só o vídeo do link é baixado; playlists inteiras não (para evitar baixar centenas de arquivos por engano).
- MP3 sai em 192 kbps. MP4 sai na melhor qualidade disponível, priorizando H.264 + AAC, que abre em qualquer player do Windows.
- Sites com DRM (Netflix, Spotify, Disney+ etc.) não funcionam.

## Aviso legal

Baixar conteúdo protegido por direitos autorais sem permissão pode violar a lei e os termos de uso dos sites (o YouTube, por exemplo, proíbe downloads fora do próprio app). Use para conteúdo seu, de domínio público, com licença livre ou com autorização do dono.

## Gerar o instalador (para instalar em qualquer PC)

Depois de ter rodado o `instalar.bat` uma vez:

1. Dê dois cliques em **`build.bat`**.
2. Ele instala o PyInstaller, gera o `.exe` com o Python, o yt-dlp e o ffmpeg embutidos, e depois monta o instalador com o **Inno Setup** (se não tiver, tenta instalar sozinho pelo `winget`; se falhar, baixe em https://jrsoftware.org/isdl.php).
3. O resultado fica em **`instalador\MP3eMP4Downloader-Setup.exe`**. Esse único arquivo pode ser levado para qualquer Windows 10/11 de 64 bits. Quem instalar **não precisa de Python**.

O instalador é em português, não pede senha de administrador, cria atalho no menu Iniciar (e na área de trabalho, se marcado) e aparece em "Adicionar ou remover programas" para desinstalar.

O ícone usado é o `app.ico` (já convertido a partir do seu ICON.png). Para trocar, apague o `app.ico`, coloque outra imagem `.png` ou `.ico` na pasta e rode o `build.bat` de novo.

> O Windows SmartScreen pode avisar "o Windows protegeu o computador" na primeira vez, porque o instalador não tem assinatura digital paga. É só clicar em **Mais informações → Executar assim mesmo**.
