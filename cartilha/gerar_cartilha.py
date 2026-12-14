import math, sys
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor, white
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

FD = "/tmp/claude-0/s/360532737028/scratchpad/fonts/"
pdfmetrics.registerFont(TTFont("Andika", FD + "andika.ttf"))
pdfmetrics.registerFont(TTFont("Cursiva", FD + "playwrite.ttf"))

W, H = A4
M = 42
INK = HexColor("#222222")
TRACE = HexColor("#8a8a8a")
LINE = HexColor("#9fc3e6")
MID = HexColor("#f2a7a7")
ACC = HexColor("#2f7d5b")
SOFT = HexColor("#eaf4ee")

# font metrics (fraction of size): x-height, ascender, descender
MET = {"Andika": (0.50, 0.78, 0.24), "Cursiva": (0.52, 1.15, 0.66)}

c = canvas.Canvas(sys.argv[1], pagesize=A4)
c.setTitle("Cartilha de Caligrafia")
c.setAuthor("Cartilha de Caligrafia")
page_no = [0]


def footer():
    page_no[0] += 1
    if page_no[0] > 1:
        c.setFont("Andika", 9)
        c.setFillColor(TRACE)
        c.drawRightString(W - M, 22, f"Cartilha de Caligrafia  ·  página {page_no[0]}")
        c.drawString(M, 22, "Nome: ____________________   Data: ___/___")


def new_page():
    footer()
    c.showPage()


def header(title, sub=None):
    c.setFillColor(SOFT)
    c.roundRect(M - 6, H - 78, W - 2 * M + 12, 50, 10, fill=1, stroke=0)
    c.setFillColor(ACC)
    c.setFont("Andika", 22)
    c.drawString(M + 6, H - 54, title)
    if sub:
        c.setFillColor(INK)
        c.setFont("Andika", 10.5)
        c.drawString(M + 6, H - 70, sub)
    return H - 100


def guides(y, size, font, x0=M, x1=W - M):
    """Draw handwriting guidelines; y = baseline."""
    xh, asc, desc = MET[font]
    c.setDash()
    c.setLineWidth(0.6)
    c.setStrokeColor(LINE)
    c.line(x0, y + asc * size, x1, y + asc * size)
    c.line(x0, y - desc * size, x1, y - desc * size)
    c.setStrokeColor(HexColor("#5a8fc4"))
    c.setLineWidth(0.9)
    c.line(x0, y, x1, y)
    c.setStrokeColor(MID)
    c.setLineWidth(0.6)
    c.setDash(3, 3)
    c.line(x0, y + xh * size, x1, y + xh * size)
    c.setDash()


def text(x, y, s, font, size, mode):
    c.saveState()
    t = c.beginText(x, y)
    t.setFont(font, size)
    if mode == "solid":
        c.setFillColor(INK)
        t.setTextRenderMode(1)
        t.setTextRenderMode(0)
    else:
        c.setStrokeColor(TRACE)
        c.setLineWidth(0.9)
        c.setDash(1.6, 2.2)
        t.setTextRenderMode(1)
    t.textOut(s)
    c.drawText(t)
    c.restoreState()


def start_dot(x, y):
    c.setFillColor(ACC)
    c.circle(x, y, 3.2, fill=1, stroke=0)


def letter_row(y, s, font, size, traces, gap):
    """solid model, then `traces` dashed copies, then blank space."""
    guides(y, size, font)
    x = M + 6
    text(x, y, s, font, size, "solid")
    w = pdfmetrics.stringWidth(s, font, size)
    x += w + gap
    c.setStrokeColor(HexColor("#dddddd"))
    c.setLineWidth(0.5)
    c.line(x - gap / 2, y - MET[font][2] * size, x - gap / 2, y + MET[font][1] * size)
    for _ in range(traces):
        if x + w > W - M:
            break
        text(x, y, s, font, size, "trace")
        x += w + gap


def row_height(font, size, pad):
    _, a, d = MET[font]
    return (a + d) * size + pad


# ---------------------------------------------------------------- CAPA
c.setFillColor(SOFT)
c.rect(0, 0, W, H, fill=1, stroke=0)
c.setFillColor(ACC)
c.setFont("Andika", 44)
c.drawCentredString(W / 2, H - 200, "Cartilha de")
c.setFont("Cursiva", 50)
c.drawCentredString(W / 2, H - 285, "Caligrafia")
c.setFillColor(INK)
c.setFont("Andika", 14)
c.drawCentredString(W / 2, H - 330, "Exercícios para treinar a letra, um pouquinho por dia")
# decorative wave
c.setStrokeColor(ACC)
c.setLineWidth(2)
c.setDash(4, 4)
p = c.beginPath()
p.moveTo(M + 40, H - 400)
for i in range(0, 401):
    xx = M + 40 + i * (W - 2 * M - 80) / 400
    p.lineTo(xx, H - 400 + 14 * math.sin(i / 400 * 8 * math.pi))
c.drawPath(p, stroke=1, fill=0)
c.setDash()
c.setFillColor(white)
c.roundRect(M + 40, 160, W - 2 * M - 80, 170, 14, fill=1, stroke=0)
c.setFillColor(INK)
c.setFont("Andika", 16)
c.drawString(M + 70, 290, "Esta cartilha é de: ______________________________")
c.drawString(M + 70, 245, "Idade: ________      Turma: ____________________")
c.drawString(M + 70, 200, "Comecei em: ___/___/______")
c.setFont("Andika", 10)
c.setFillColor(TRACE)
c.drawCentredString(W / 2, 60, "Fontes: Andika e Playwrite Brasil (Google Fonts, licença OFL)")
new_page()

# ---------------------------------------------------------------- DICAS
y = header("Antes de começar: guia para os pais", "Leia uma vez; vale para a cartilha inteira")
tips = [
    ("Pouco e todo dia", "10 a 15 minutos por dia rendem mais que 1 hora no fim de semana. Pare antes de ele cansar."),
    ("Postura", "Pés no chão, costas apoiadas, folha levemente inclinada (para a esquerda se for destro,"),
    ("", "para a direita se for canhoto). A mão que não escreve segura a folha."),
    ("Pegada do lápis", "Pinça com polegar e indicador, lápis apoiado no dedo médio, dedos a ~2 cm da ponta."),
    ("", "Lápis grosso, triangular ou com apoio (grip) ajuda muito. Use lápis 2B ou HB macio."),
    ("Ordem dos exercícios", "1) Traçados (soltar a mão)  2) Letra de forma  3) Letra cursiva"),
    ("", "4) Sílabas e palavras  5) Frases. Não pule a parte 1, mesmo se ele já escreve."),
    ("Como fazer cada linha", "Primeiro passa o dedo por cima da letra modelo, falando o nome dela. Depois cobre o"),
    ("", "pontilhado com o lápis, sem tirar o lápis do papel quando possível. Ao final, escreve sozinho."),
    ("As linhas da pauta", "Linha azul forte = onde a letra \"senta\". Linha rosa tracejada = altura das letras"),
    ("", "pequenas (a, c, e, m, o...). Linhas azuis claras = até onde sobem (b, d, l) e descem (g, j, p)."),
    ("O ponto verde", "Nos traçados, o ponto verde mostra onde começar. Sempre da esquerda para a direita"),
    ("", "e de cima para baixo."),
    ("Elogie o esforço", "Peça para ele circular a letra mais bonita de cada linha. Isso treina o olhar crítico"),
    ("", "sem desanimar. Evite apagar demais: borracha em excesso cansa e frustra."),
    ("Fora do papel", "Massinha, recorte com tesoura, pinça de roupa, lego, desenhar na areia ou na farinha"),
    ("", "fortalecem a mão e ajudam tanto quanto as folhas (coordenação motora fina)."),
    ("Imprimir", "Imprima em A4, \"tamanho real\" (100%), sem \"ajustar à página\". Reimprima as folhas"),
    ("", "que ele mais precisar; a última página é uma pauta livre para usar quantas vezes quiser."),
]
y -= 10
for k, v in tips:
    if k:
        y -= 10
        c.setFillColor(ACC)
        c.setFont("Andika", 12.5)
        c.drawString(M + 4, y, "• " + k)
        y -= 16
    c.setFillColor(INK)
    c.setFont("Andika", 11)
    c.drawString(M + 18, y, v)
    y -= 15
new_page()


# ---------------------------------------------------------------- TRAÇADOS
def band(y0, h, title, draw):
    c.setFillColor(ACC)
    c.setFont("Andika", 11.5)
    c.drawString(M, y0 - 12, title)
    c.setStrokeColor(TRACE)
    c.setLineWidth(1.4)
    c.setDash(2, 3)
    draw(y0 - 18, h - 18)
    c.setDash()


def path_fn(f, x0, x1, n=300):
    p = c.beginPath()
    pts = [f(x0 + (x1 - x0) * i / n) for i in range(n + 1)]
    p.moveTo(*pts[0])
    for pt in pts[1:]:
        p.lineTo(*pt)
    c.drawPath(p, stroke=1, fill=0)
    start_dot(*pts[0])
    c.setStrokeColor(TRACE)
    c.setDash(2, 3)


X0, X1 = M + 10, W - M - 10


def straight_h(y, h):
    for i in range(3):
        yy = y - 14 - i * (h - 20) / 2.6
        path_fn(lambda x, yy=yy: (x, yy), X0, X1, 2)


def straight_v(y, h):
    n = 20
    for i in range(n):
        x = X0 + i * (X1 - X0) / (n - 1)
        path_fn(lambda t, x=x: (x, y - 4 - (t - X0) / (X1 - X0) * (h - 14)), X0, X1, 2)


def diagonal(y, h):
    n = 18
    for i in range(n):
        x = X0 + i * (X1 - X0 - 30) / (n - 1)
        path_fn(lambda t, x=x: (x + (t - X0) / (X1 - X0) * 30, y - 4 - (t - X0) / (X1 - X0) * (h - 14)), X0, X1, 2)


def zigzag(y, h):
    for r in range(2):
        top = y - 6 - r * h / 2
        amp = h / 2 - 16
        per = 34.0
        path_fn(lambda x, top=top: (x, top - amp * (abs(((x - X0) / per) % 2 - 1))), X0, X1, 600)


def waves(y, h):
    for r in range(2):
        mid = y - h / 4 - r * h / 2
        amp = h / 4 - 8
        path_fn(lambda x, mid=mid: (x, mid + amp * math.sin((x - X0) / 40 * 2 * math.pi)), X0, X1, 600)


def arches(y, h):  # pontes (como m, n)
    for r in range(2):
        base = y - h / 2 + 6 - r * h / 2
        amp = h / 2 - 18
        per = 36.0
        path_fn(lambda x, base=base: (x, base + amp * abs(math.sin((x - X0) / per * math.pi))), X0, X1, 600)


def cups(y, h):  # taças (como u, w)
    for r in range(2):
        top = y - 6 - r * h / 2
        amp = h / 2 - 18
        per = 36.0
        path_fn(lambda x, top=top: (x, top - amp * abs(math.sin((x - X0) / per * math.pi))), X0, X1, 600)


def loops(y, h, big=False):  # laçadas (como e, l)
    for r in range(2):
        base = y - h / 2 + 4 - r * h / 2
        ry = (h / 2 - 22) / (1.0 if big else 1.5)
        rx = 10 if big else 9
        step = 36.0

        def f(t, base=base, ry=ry, rx=rx, step=step):
            u = (t - X0) / step * 2 * math.pi
            return (t - rx * 1.6 * math.sin(u), base + ry * (1 - math.cos(u)) / 2)

        path_fn(f, X0 + 4, X1 - 4, 1400)


def circles(y, h):
    r = (h - 20) / 2
    n = int((X1 - X0) // (2 * r + 10))
    for i in range(n):
        cx = X0 + r + i * (2 * r + 10)
        cy = y - 6 - r
        path_fn(lambda t, cx=cx, cy=cy: (cx + r * math.cos(math.pi / 2 + (t - X0) / (X1 - X0) * 2 * math.pi),
                                         cy + r * math.sin(math.pi / 2 + (t - X0) / (X1 - X0) * 2 * math.pi)), X0, X1, 120)


def spirals(y, h):
    R = (h - 16) / 2
    n = 4
    for i in range(n):
        cx = X0 + R + 10 + i * (X1 - X0 - 2 * R - 20) / (n - 1)
        cy = y - 4 - R
        path_fn(lambda t, cx=cx, cy=cy: (cx + R * (1 - (t - X0) / (X1 - X0)) * math.cos((t - X0) / (X1 - X0) * 6 * math.pi),
                                         cy + R * (1 - (t - X0) / (X1 - X0)) * math.sin((t - X0) / (X1 - X0) * 6 * math.pi)), X0, X1, 500)


pages = [
    ("Parte 1 · Traçados (1/3)", "Comece no ponto verde e cubra o pontilhado sem pressa",
     [("Linhas deitadas", 110, straight_h), ("Linhas em pé (de cima para baixo)", 110, straight_v),
      ("Linhas inclinadas", 110, diagonal), ("Zigue-zague", 160, zigzag), ]),
    ("Parte 1 · Traçados (2/3)", "Movimentos que preparam a letra cursiva",
     [("Ondas", 150, waves), ("Pontes (preparam m, n)", 150, arches),
      ("Taças (preparam u, w)", 150, cups), ("Bolinhas (preparam a, o, d, g)", 90, circles)]),
    ("Parte 1 · Traçados (3/3)", "Laçadas são a base da letra cursiva: e, l, b, h, k, f",
     [("Laçadas pequenas (como a letra e)", 160, lambda y, h: loops(y, h, False)),
      ("Laçadas grandes (como a letra l)", 200, lambda y, h: loops(y, h, True)),
      ("Caracóis (espirais)", 150, spirals)]),
]
for title, sub, bands in pages:
    y = header(title, sub)
    for name, h, fn in bands:
        band(y, h, name, fn)
        y -= h + 10
    new_page()


# ---------------------------------------------------------------- ALFABETOS
def alphabet(font, size, title, sub, pairs, gap, pad):
    rh = row_height(font, size, pad)
    per_page = 4
    for i in range(0, len(pairs), per_page):
        chunk = pairs[i:i + per_page]
        y = header(f"{title} ({i // per_page + 1}/{math.ceil(len(pairs) / per_page)})", sub)
        y -= MET[font][1] * size + 4
        for up, lo in chunk:
            letter_row(y, up, font, size, 12, gap)
            y -= rh
            letter_row(y, lo, font, size, 12, gap)
            y -= rh + 4
        new_page()


ALPHA = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
pairs = [(L, L.lower()) for L in ALPHA]
alphabet("Andika", 56, "Parte 2 · Letra de forma", "1º a letra preta (modelo) · cubra o pontilhado · ao fim da linha, escreva sozinho",
         pairs, 20, 16)
alphabet("Cursiva", 38, "Parte 3 · Letra cursiva", "Observe onde a letra começa e termina; cubra sem tirar o lápis do papel",
         pairs, 22, 14)


# ---------------------------------------------------------------- PALAVRAS / FRASES
def word_pages(font, size, title, sub, items, traces, pad, per_page):
    rh = row_height(font, size, pad)
    n = math.ceil(len(items) / per_page)
    for i in range(0, len(items), per_page):
        y = header(f"{title} ({i // per_page + 1}/{n})" if n > 1 else title, sub)
        y -= MET[font][1] * size + 4
        for s in items[i:i + per_page]:
            letter_row(y, s, font, size, traces, 26)
            y -= rh
        new_page()


silabas = ["ba be bi bo bu", "ca co cu", "da de di do du", "fa fe fi fo fu", "ga go gu",
           "la le li lo lu", "ma me mi mo mu", "na ne ni no nu", "pa pe pi po pu",
           "ra re ri ro ru", "sa se si so su", "ta te ti to tu", "va ve vi vo vu", "ja je ji jo ju"]
word_pages("Cursiva", 34, "Parte 4 · Sílabas", "Leia em voz alta enquanto escreve", silabas, 1, 18, 7)

palavras = ["bola", "casa", "dado", "gato", "pato", "mala", "uva", "sapo",
            "lua", "sol", "mesa", "bebê", "vovó", "papai", "mamãe", "escola",
            "janela", "boneca", "macaco", "girafa", "tomate", "pipoca", "sapato", "família"]
word_pages("Andika", 40, "Parte 4 · Palavras em letra de forma", "Modelo, pontilhado e depois sozinho",
           palavras[:16], 3, 16, 8)
word_pages("Cursiva", 34, "Parte 4 · Palavras em letra cursiva", "As letras ficam de mãos dadas: tente não levantar o lápis dentro da palavra",
           palavras, 3, 18, 8)

frases = ["O gato bebe leite.", "A bola é azul.", "Eu amo a minha família.", "O sapo pula na lagoa.",
          "Hoje o dia está lindo.", "Eu gosto de ler.", "A vovó fez um bolo.", "O sol brilha no céu.",
          "Meu nome é ____________.", "Eu sei escrever bem!"]


def sentence_pages():
    font, size = "Cursiva", 30
    rh = row_height(font, size, 16)
    for i in range(0, len(frases), 4):
        y = header(f"Parte 5 · Frases ({i // 4 + 1}/{math.ceil(len(frases) / 4)})",
                   "Comece com letra maiúscula e termine com ponto final")
        y -= MET[font][1] * size + 4
        for s in frases[i:i + 4]:
            guides(y, size, font)
            text(M + 6, y, s, font, size, "solid")
            y -= rh
            guides(y, size, font)
            text(M + 6, y, s, font, size, "trace")
            y -= rh
        new_page()


sentence_pages()

# ---------------------------------------------------------------- ACOMPANHAMENTO
y = header("Meu progresso", "Pinte uma estrela a cada dia de treino. Ao completar uma semana, ganhe um prêmio combinado!")
y -= 20


def star(cx, cy, r):
    p = c.beginPath()
    for k in range(10):
        rr = r if k % 2 == 0 else r * 0.45
        a = math.pi / 2 + k * math.pi / 5
        (p.moveTo if k == 0 else p.lineTo)(cx + rr * math.cos(a), cy + rr * math.sin(a))
    p.close()
    c.drawPath(p, stroke=1, fill=0)


dias = ["Seg", "Ter", "Qua", "Qui", "Sex", "Sáb", "Dom"]
colw = (W - 2 * M - 80) / 7
for s in range(8):
    yy = y - s * 72
    c.setFillColor(ACC)
    c.setFont("Andika", 12)
    c.drawString(M, yy - 30, f"Semana {s + 1}")
    for d in range(7):
        cx = M + 80 + colw * d + colw / 2
        if s == 0:
            c.setFillColor(INK)
            c.setFont("Andika", 10)
            c.drawCentredString(cx, y + 12, dias[d])
        c.setStrokeColor(HexColor("#e0b100"))
        c.setDash()
        c.setLineWidth(1.3)
        star(cx, yy - 26, 22)
y -= 8 * 72 + 10
c.setFillColor(INK)
c.setFont("Andika", 12)
c.drawString(M, y, "Letras que já faço bem: ________________________________________________")
c.drawString(M, y - 26, "Letras que ainda vou treinar: ___________________________________________")
new_page()

# ---------------------------------------------------------------- PAUTA LIVRE
for font, size, title in [("Andika", 48, "Pauta livre · letra de forma"), ("Cursiva", 30, "Pauta livre · letra cursiva")]:
    y = header(title, "Reimprima esta folha quantas vezes quiser para ditados e cópias")
    rh = row_height(font, size, 14)
    y -= MET[font][1] * size + 4
    while y - MET[font][2] * size > 40:
        guides(y, size, font)
        y -= rh
    new_page()

c.save()
print("pages", page_no[0])
