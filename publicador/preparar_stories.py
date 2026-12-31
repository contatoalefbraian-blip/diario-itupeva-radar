"""Gera a versao Story (9:16) dos posts da fila que ja chegaram no horario, antes da publicacao.
A arte do feed (4:5) vai inteira no centro, sobre um fundo escuro feito da propria arte desfocada.
Desligar: criar o arquivo SEM_STORIES na raiz do repositorio (todos os posts). Reels nao ganham story.
Para pular o story de UM post so: "sem_story": true no .json da fila.
Regra do Alef (31/12/2026): post que tem materia no site ganha no Story "MATERIA NO SITE - LINK NA BIO"
(a API da Meta nao publica a figurinha de link)."""
import datetime as dt, glob, json, os
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance, ImageFont

W, H = 1080, 1920
if os.path.exists("SEM_STORIES"):
    print("stories desligados (SEM_STORIES)"); raise SystemExit
agora = dt.datetime.now(dt.timezone.utc)


def tem_materia(arq, post):
    """Materia do site com o mesmo nome do post ou com a mesma data e hora."""
    if os.path.exists("registro/site/materias/" + os.path.basename(arq)[:-5] + ".md"):
        return True
    marca = "data: " + post["horario"][:16]
    for md in glob.glob("registro/site/materias/" + post["horario"][:10] + "*.md"):
        with open(md, encoding="utf-8") as f:
            if marca in f.read():
                return True
    return False


def aviso_link(img):
    try:
        fonte = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 40)
    except OSError:
        fonte = ImageFont.load_default(40)
    texto = "MATÉRIA NO SITE • LINK NA BIO"
    d = ImageDraw.Draw(img)
    meio = d.textlength(texto, font=fonte) / 2 + 36
    d.rounded_rectangle([W / 2 - meio, 1660, W / 2 + meio, 1748], radius=44, fill="#0893FE")
    d.text((W / 2, 1704), texto, font=fonte, fill="white", anchor="mm")


for arq in sorted(glob.glob("fila/*.json")):
    post = json.load(open(arq))
    if post.get("sem_story") or post.get("tipo", "feed") in ("reels", "so_story") or dt.datetime.fromisoformat(post["horario"]) - dt.timedelta(minutes=20) > agora:
        continue
    destino = arq[:-5] + "-story.jpg"
    if os.path.exists(destino) or not post.get("midia") or not os.path.exists(post["midia"][0]):
        continue
    arte = Image.open(post["midia"][0]).convert("RGB")
    fundo = arte.resize((W, round(arte.height * W / arte.width))).resize((W, H)).filter(ImageFilter.GaussianBlur(40))
    fundo = ImageEnhance.Brightness(fundo).enhance(0.45)
    a = arte.resize((W, round(arte.height * W / arte.width)), Image.LANCZOS)
    fundo.paste(a, (0, (H - a.height) // 2))
    if tem_materia(arq, post):
        aviso_link(fundo)
    fundo.save(destino, "JPEG", quality=92)
    print("story pronto:", destino)
