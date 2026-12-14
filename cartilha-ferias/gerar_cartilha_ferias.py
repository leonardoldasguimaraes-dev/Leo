import sys, math, random, unicodedata, datetime as dt
from fractions import Fraction as F
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor, white
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

FD = "/tmp/claude-0/s/360532737028/scratchpad/fonts/"
pdfmetrics.registerFont(TTFont("A", FD + "andika.ttf"))
pdfmetrics.registerFont(TTFont("C", FD + "playwrite.ttf"))
W, H = A4
M = 40
BOTTOM = 52
INK = HexColor("#222222"); GREY = HexColor("#777777"); ACC = HexColor("#2f6db0")
SOFT = HexColor("#eaf1fa"); WARM = HexColor("#fff4e0"); LINEC = HexColor("#b9cbe0")
COL = {"Leitura": HexColor("#6a4fb3"), "Escrita": HexColor("#2f7d5b"), "Matemática": HexColor("#c0392b"),
       "Português": HexColor("#d68910"), "Ciências": HexColor("#1e8449"), "História": HexColor("#8e44ad"),
       "Geografia": HexColor("#117a8b"), "Inglês": HexColor("#2e4053"), "Desafio": HexColor("#c0392b"),
       "Revisão": HexColor("#b9770e"), "Passatempo": HexColor("#117a8b")}

c = canvas.Canvas(sys.argv[1], pagesize=A4)
c.setTitle("Cartilha de Férias"); c.setAuthor("Cartilha de Férias")
pg = [0]
EVAL = [False]
GAB = []  # (day label, [answers])
y = 0
cur_title = [""]


def foot():
    pg[0] += 1
    c.setFont("A", 8.5); c.setFillColor(GREY)
    c.drawRightString(W - M, 20, f"Cartilha de Férias · página {pg[0]}")
    if EVAL[0]: c.drawString(M, 20, "Hoje foi:  ( ) fácil  ( ) médio  ( ) difícil      Visto do adulto: ______________")
    c.showPage()


def header(t, sub=None, col=ACC):
    global y
    c.setFillColor(SOFT); c.roundRect(M - 6, H - 76, W - 2 * M + 12, 48, 10, fill=1, stroke=0)
    c.setFillColor(col); c.setFont("A", 19); c.drawString(M + 6, H - 53, t)
    if sub:
        c.setFillColor(INK); c.setFont("A", 10); c.drawString(M + 6, H - 68, sub)
    y = H - 94


def ensure(h):
    global y
    if y - h < BOTTOM:
        foot(); header(cur_title[0] + " (continuação)")


def wrap(s, size, width, font="A"):
    out, cur = [], ""
    for w in s.split(" "):
        t = (cur + " " + w) if cur else w
        if pdfmetrics.stringWidth(t, font, size) > width and cur:
            out.append(cur); cur = w
        else:
            cur = t
    if cur: out.append(cur)
    return out


def section(name, label=None, minh=60):
    global y
    ensure(minh)
    y -= 6
    col = COL.get(name, ACC)
    c.setFillColor(col); c.roundRect(M, y - 17, 6, 17, 2, fill=1, stroke=0)
    lab = label or name; fs = 13.5
    while pdfmetrics.stringWidth(lab, "A", fs) > W - 2 * M - 14: fs -= 0.5
    c.setFont("A", fs); c.drawString(M + 12, y - 13, lab)
    y -= 24


def text(s, size=10.5, indent=0, col=INK, lead=None):
    global y
    lead = lead or size * 1.35
    for ln in wrap(s, size, W - 2 * M - indent - 4):
        ensure(lead)
        c.setFillColor(col); c.setFont("A", size); c.drawString(M + indent, y - size, ln); y -= lead


def lines(n, indent=12, gap=20):
    global y
    for _ in range(n):
        ensure(gap)
        y -= gap
        c.setStrokeColor(LINEC); c.setLineWidth(0.6); c.line(M + indent, y + 3, W - M, y + 3)
    y -= 4


def q(num, s, nlines=1, gap=20):
    text(f"{num}) {s}", 10.5, 4)
    if nlines: lines(nlines, 16, gap)


def grid_items(items, cols=3, rowh=24, size=11.5):
    """items: list of strings shown as 'expr = ____'."""
    global y
    colw = (W - 2 * M - 8) / cols
    for i in range(0, len(items), cols):
        ensure(rowh)
        for j, it in enumerate(items[i:i + cols]):
            x = M + 8 + j * colw
            c.setFillColor(GREY); c.setFont("A", 8.5); c.drawString(x, y - size, f"{chr(97 + i + j)})")
            c.setFillColor(INK); c.setFont("A", size); c.drawString(x + 14, y - size, it)
        y -= rowh
    y -= 2


def cursive_guides(yb, size=22):
    c.setStrokeColor(LINEC); c.setLineWidth(0.5)
    c.line(M, yb + 1.15 * size, W - M, yb + 1.15 * size); c.line(M, yb - 0.66 * size, W - M, yb - 0.66 * size)
    c.setStrokeColor(HexColor("#5a8fc4")); c.setLineWidth(0.8); c.line(M, yb, W - M, yb)
    c.setStrokeColor(HexColor("#f2a7a7")); c.setDash(3, 3); c.setLineWidth(0.5)
    c.line(M, yb + 0.52 * size, W - M, yb + 0.52 * size); c.setDash()


def cursive_copy(sentence, extra=2):
    global y
    size = 22
    while pdfmetrics.stringWidth(sentence, "C", size) > W - 2 * M - 10: size -= 1
    rh = 1.81 * size + 8
    ensure(rh * 2)
    extra = max(1, min(8, int((y - BOTTOM - rh) / rh)))
    y -= 1.15 * size + 2
    cursive_guides(y, size)
    c.setFillColor(INK); c.setFont("C", size); c.drawString(M + 4, y, sentence)
    for _ in range(extra):
        y -= rh; cursive_guides(y, size)
    y -= 0.66 * size + 8


def reading_block(day_short=False):
    global y
    section("Leitura", "Leitura (20 min)", 70)
    c.setFillColor(INK); c.setFont("A", 10.5)
    c.drawString(M + 12, y - 10, "Livro: ______________________________   Li da página ______ até a página ______")
    y -= 24
    c.drawString(M + 12, y - 10, "Hoje no livro aconteceu: ")
    c.setStrokeColor(LINEC); c.line(M + 140, y - 10, W - M, y - 10)
    y -= 18
    lines(1, 12, 14)


def closing():
    return
    global y
    ensure(26)
    y -= 6
    c.setFillColor(INK); c.setFont("A", 10.5)
    c.drawString(M, y - 12, "Hoje foi:   ( ) fácil    ( ) médio    ( ) difícil        Tempo de estudo: ______ min")
    y -= 20


def box_draw(h, label):
    global y
    ensure(h + 6)
    c.setStrokeColor(LINEC); c.setLineWidth(0.8); c.roundRect(M + 8, y - h, W - 2 * M - 8, h, 8, fill=0, stroke=1)
    c.setFillColor(GREY); c.setFont("A", 9); c.drawString(M + 16, y - 14, label)
    y -= h + 8


def match_table(pairs, rnd, left="Inglês", right="Português"):
    """Two columns: numbered left, shuffled right with ( )."""
    global y
    rights = [p[1] for p in pairs]; rnd.shuffle(rights)
    ensure(18 * len(pairs) + 20)
    c.setFillColor(GREY); c.setFont("A", 9.5)
    c.drawString(M + 16, y - 10, left.upper()); c.drawString(M + 260, y - 10, right.upper()); y -= 18
    ans = []
    for i, (a, b) in enumerate(pairs):
        c.setFillColor(INK); c.setFont("A", 11)
        c.drawString(M + 16, y - 11, f"{i + 1}. {a}")
        c.drawString(M + 260, y - 11, f"(    ) {rights[i]}")
        y -= 18
    for r in rights:
        ans.append(f"{r}={[p[1] for p in pairs].index(r) + 1}")
    return "; ".join(ans)


# ------------------------------------------------------------- MATH GENERATORS
def fr(x):
    x = F(x)
    return str(x.numerator) if x.denominator == 1 else f"{x.numerator}/{x.denominator}"


def dec(x):
    s = f"{x:.3f}".rstrip("0").rstrip(".")
    return s.replace(".", ",")


def m_tabuada(r, n=15):
    it, an = [], []
    for _ in range(n):
        a, b = r.randint(6, 9), r.randint(2, 10)
        it.append(f"{a} × {b} = ____"); an.append(str(a * b))
    return it, an


def m_tabuada_full(r):
    it, an = [], []
    for _ in range(12):
        a, b = r.randint(2, 9), r.randint(2, 10)
        it.append(f"{a} × {b} = ____"); an.append(str(a * b))
    for _ in range(6):
        a, b = r.randint(2, 9), r.randint(2, 10)
        it.append(f"{a * b} ÷ {a} = ____"); an.append(str(b))
    return it, an


def m_mental(r):
    it, an = [], []
    for _ in range(9):
        a, b = r.randint(15, 99), r.randint(11, 59)
        it.append(f"{a} + {b} = ____"); an.append(str(a + b))
    for _ in range(9):
        a = r.randint(40, 150); b = r.randint(11, a - 5)
        it.append(f"{a} − {b} = ____"); an.append(str(a - b))
    return it, an


def m_ops(r):
    it, an = [], []
    for _ in range(3):
        a, b = r.randint(1000, 9999), r.randint(1000, 9999)
        it.append(f"{a} + {b}"); an.append(str(a + b))
    for _ in range(3):
        a = r.randint(3000, 9999); b = r.randint(1000, a - 1)
        it.append(f"{a} − {b}"); an.append(str(a - b))
    for _ in range(3):
        a, b = r.randint(120, 999), r.randint(12, 48)
        it.append(f"{a} × {b}"); an.append(str(a * b))
    for _ in range(3):
        b = r.randint(3, 9); q_ = r.randint(105, 999)
        it.append(f"{b * q_} ÷ {b}"); an.append(str(q_))
    return it, an


def m_expr(r):
    tpl = [lambda a, b, c_: (f"{a} + {b} × {c_}", a + b * c_), lambda a, b, c_: (f"({a} + {b}) × {c_}", (a + b) * c_),
           lambda a, b, c_: (f"{a * c_} ÷ {c_} + {b}", a + b), lambda a, b, c_: (f"{a} × {c_} − {b}", a * c_ - b),
           lambda a, b, c_: (f"{a} + ({b} − {c_}) × 2", a + (b - c_) * 2), lambda a, b, c_: (f"{c_} × ({a} + {b}) − {a}", c_ * (a + b) - a)]
    it, an = [], []
    for i in range(12):
        a, b, c_ = r.randint(5, 30), r.randint(10, 40), r.randint(2, 9)
        if i % 6 == 4 and b <= c_: b = c_ + 5
        e, v = tpl[i % 6](a, b, c_)
        it.append(e + " = ____"); an.append(str(v))
    return it, an


def m_pot(r):
    it, an = [], []
    for b, e in [(2, 3), (3, 2), (5, 2), (10, 3), (2, 5), (4, 3), (7, 2), (1, 9), (9, 0)]:
        it.append(f"{b}^{e} = ____".replace("^", "^")); an.append(str(b ** e))
    for n in [16, 49, 81, 100, 144, 36]:
        it.append(f"√{n} = ____"); an.append(str(int(math.isqrt(n))))
    return it, an


def m_multiplos(r):
    it, an = [], []
    for n in [3, 4, 6, 7, 8, 9]:
        it.append(f"Múltiplos de {n}: ___, ___, ___, ___, ___, ___")
        an.append(f"M({n}): " + ", ".join(str(n * k) for k in range(1, 7)) + " (vale também começar pelo 0)")
    return it, an


def m_divisores(r):
    it, an = [], []
    for n in [12, 18, 20, 24, 30, 36]:
        d = [k for k in range(1, n + 1) if n % k == 0]
        it.append(f"Divisores de {n}: ______________________"); an.append(f"D({n}) = " + ", ".join(map(str, d)))
    return it, an


def m_frac_equiv(r):
    it, an = [], []
    for _ in range(6):
        a, b = r.choice([(1, 2), (2, 3), (3, 4), (2, 5), (3, 5), (5, 6), (4, 7)]); k = r.randint(2, 5)
        it.append(f"{a}/{b} = ____/{b * k}"); an.append(str(a * k))
    for _ in range(6):
        a, b = r.choice([(1, 2), (2, 3), (3, 4), (2, 5), (3, 5), (5, 6), (3, 7)]); k = r.randint(2, 6)
        it.append(f"Simplifique {a * k}/{b * k} = ____"); an.append(f"{a}/{b}")
    return it, an


def m_frac_cmp(r):
    it, an = [], []
    pool = [F(1, 2), F(1, 3), F(2, 3), F(3, 4), F(1, 4), F(2, 5), F(3, 5), F(5, 6), F(3, 8), F(5, 8), F(7, 10)]
    for _ in range(9):
        a, b = r.sample(pool, 2)
        it.append(f"{fr(a)}  ___  {fr(b)}"); an.append(">" if a > b else "<")
    return it, an


def m_frac_ops(r):
    it, an = [], []
    for _ in range(4):
        d = r.randint(5, 12); a, b = r.randint(1, d - 2), r.randint(1, d - 1)
        if a + b > d: b = d - a
        it.append(f"{a}/{d} + {b}/{d} = ____"); an.append(fr(F(a, d) + F(b, d)))
    for _ in range(2):
        d = r.randint(5, 12); a, b = r.randint(3, d - 1), r.randint(1, 2)
        it.append(f"{a}/{d} − {b}/{d} = ____"); an.append(fr(F(a, d) - F(b, d)))
    for a, b in [(F(1, 2), F(1, 4)), (F(1, 3), F(1, 6)), (F(2, 3), F(1, 4)), (F(3, 4), F(1, 2))]:
        it.append(f"{fr(a)} + {fr(b)} = ____"); an.append(fr(a + b))
    for a, b in [(F(5, 6), F(1, 3)), (F(3, 4), F(2, 3))]:
        it.append(f"{fr(a)} − {fr(b)} = ____"); an.append(fr(a - b))
    return it, an


def m_frac_qty(r):
    it, an = [], []
    for a, b, n in [(1, 2, 40), (1, 4, 60), (3, 4, 20), (2, 5, 30), (2, 3, 36), (5, 6, 42), (3, 10, 90), (7, 8, 64), (1, 5, 75)]:
        it.append(f"{a}/{b} de {n} = ____"); an.append(str(n * a // b))
    return it, an


def m_dec_write(r):
    it, an = [], []
    for a, b in [(3, 10), (25, 100), (7, 100), (125, 1000), (45, 10), (8, 1000)]:
        it.append(f"{a}/{b} = ______"); an.append(dec(a / b))
    for s, v in [("dois inteiros e cinco décimos", "2,5"), ("trinta e sete centésimos", "0,37"),
                 ("um inteiro e oito centésimos", "1,08"), ("doze milésimos", "0,012")]:
        it.append(f"{s}: ______"); an.append(v)
    return it, an


def m_dec_addsub(r):
    it, an = [], []
    for _ in range(5):
        a, b = round(r.uniform(1, 50), 2), round(r.uniform(1, 30), 2)
        it.append(f"{dec(a)} + {dec(b)}"); an.append(dec(round(a + b, 2)))
    for _ in range(4):
        a = round(r.uniform(20, 80), 2); b = round(r.uniform(1, 19), 2)
        it.append(f"{dec(a)} − {dec(b)}"); an.append(dec(round(a - b, 2)))
    return it, an


def m_dec_pow10(r):
    it, an = [], []
    for v, op, k in [(3.45, "×", 10), (0.7, "×", 100), (12.5, "×", 1000), (2.36, "×", 100), (45, "÷", 10), (3.2, "÷", 100),
                     (125, "÷", 1000), (0.8, "÷", 10), (6.07, "×", 10)]:
        res = v * k if op == "×" else v / k
        it.append(f"{dec(v)} {op} {k} = ______"); an.append(dec(round(res, 4)))
    return it, an


def m_pct(r):
    it, an = [], []
    for p, n in [(10, 80), (10, 250), (50, 64), (25, 120), (25, 36), (20, 150), (5, 200), (75, 40), (1, 300)]:
        it.append(f"{p}% de {n} = ____"); an.append(dec(p * n / 100))
    return it, an


def m_negcmp(r):
    it, an = [], []
    for a, b in [(-3, 2), (-5, -1), (0, -4), (-10, -12), (7, -7), (-2, 0)]:
        it.append(f"{a}  ___  {b}"); an.append(">" if a > b else "<")
    return it, an


def m_intops(r):
    it, an = [], []
    for _ in range(12):
        a, b = r.randint(-12, 12), r.randint(-12, 12)
        op = r.choice(["+", "−"])
        bs = f"({b})" if b < 0 else str(b)
        it.append(f"{a} {op} {bs} = ____"); an.append(str(a + b if op == "+" else a - b))
    return it, an


def m_mix(r, kinds):
    it, an = [], []
    for k in kinds:
        a, b = k(r)
        it += a[:3]; an += b[:3]
    return it, an


def math_grid(gen, r, cols=3, title=None, rowh=24, size=11.5):
    it, an = gen(r)
    if title: text(title, 10.5, 4)
    grid_items(it, cols, rowh, size)
    return an


def armed(gen, r):
    """contas armadas: draw boxes to compute."""
    global y
    it, an = gen(r)
    text("Arme e efetue no espaço de cada conta:", 10.5, 4)
    cols = 4; colw = (W - 2 * M - 8) / cols; bh = 62
    for i in range(0, len(it), cols):
        ensure(bh + 4)
        for j, e in enumerate(it[i:i + cols]):
            x = M + 8 + j * colw
            c.setStrokeColor(LINEC); c.roundRect(x, y - bh, colw - 8, bh, 6, fill=0, stroke=1)
            c.setFillColor(INK); c.setFont("A", 11); c.drawString(x + 6, y - 14, f"{chr(97 + i + j)}) {e}")
        y -= bh + 6
    return an


# fraction pictures
def frac_bars(r):
    global y
    an = []
    text("Que fração de cada barra está pintada?", 10.5, 4)
    items = [(1, 4), (3, 5), (2, 3), (5, 8), (3, 6), (7, 10)]
    cols = 3; colw = (W - 2 * M - 8) / cols
    for i in range(0, 6, cols):
        ensure(44)
        for j, (k, n) in enumerate(items[i:i + cols]):
            x = M + 10 + j * colw; bw = colw - 70; cw_ = bw / n
            for p in range(n):
                c.setFillColor(HexColor("#f5b7b1") if p < k else white)
                c.setStrokeColor(INK); c.setLineWidth(0.8)
                c.rect(x + p * cw_, y - 26, cw_, 18, fill=1, stroke=1)
            c.setFillColor(INK); c.setFont("A", 11); c.drawString(x + bw + 8, y - 21, "= ____")
            an.append(f"{k}/{n}")
        y -= 38
    text("Agora pinte a fração pedida:", 10.5, 4)
    items2 = [(2, 5), (3, 4), (5, 6)]
    ensure(40)
    for j, (k, n) in enumerate(items2):
        x = M + 10 + j * colw; bw = colw - 70; cw_ = bw / n
        for p in range(n):
            c.setFillColor(white); c.setStrokeColor(INK); c.rect(x + p * cw_, y - 26, cw_, 18, fill=1, stroke=1)
        c.setFillColor(INK); c.setFont("A", 11); c.drawString(x + bw + 8, y - 21, f"{k}/{n}")
    y -= 38
    return an


def angles(r):
    global y
    an = []
    text("Classifique cada ângulo em AGUDO (menor que 90°), RETO (90°) ou OBTUSO (maior que 90°):", 10.5, 4)
    degs = [45, 90, 130, 30, 150, 90, 60, 110]
    cols = 4; colw = (W - 2 * M - 8) / cols
    for i in range(0, 8, cols):
        ensure(86)
        for j, d in enumerate(degs[i:i + cols]):
            x = M + 30 + j * colw; yy = y - 58
            L = 50; a = math.radians(d)
            c.setStrokeColor(INK); c.setLineWidth(1.4)
            c.line(x, yy, x + L, yy); c.line(x, yy, x + L * math.cos(a), yy + L * math.sin(a))
            c.setLineWidth(0.8); c.setStrokeColor(HexColor("#c0392b"))
            if d == 90:
                c.rect(x, yy, 9, 9, fill=0, stroke=1)
            else:
                c.arc(x - 12, yy - 12, x + 12, yy + 12, 0, d)
            c.setFillColor(INK); c.setFont("A", 10)
            c.drawString(x - 20, y - 76, f"{chr(97 + i + j)}) ____________")
            an.append("agudo" if d < 90 else ("reto" if d == 90 else "obtuso"))
        y -= 88
    return an


def polygons(r):
    global y
    an = []
    text("Escreva o nome de cada polígono e quantos lados ele tem:", 10.5, 4)
    names = {3: "triângulo", 4: "quadrilátero", 5: "pentágono", 6: "hexágono", 7: "heptágono", 8: "octógono"}
    cols = 3; colw = (W - 2 * M - 8) / cols
    ns = [5, 3, 8, 4, 6, 7]
    for i in range(0, 6, cols):
        ensure(100)
        for j, n in enumerate(ns[i:i + cols]):
            cx = M + 10 + j * colw + colw / 2; cy = y - 42; R = 32
            p = c.beginPath()
            for k in range(n):
                a = math.pi / 2 + 2 * math.pi * k / n
                (p.moveTo if k == 0 else p.lineTo)(cx + R * math.cos(a), cy + R * math.sin(a))
            p.close(); c.setStrokeColor(INK); c.setLineWidth(1.3); c.setFillColor(HexColor("#d6eaf8"))
            c.drawPath(p, fill=1, stroke=1)
            c.setFillColor(INK); c.setFont("A", 10)
            c.drawCentredString(cx, y - 90, f"{chr(97 + i + j)}) nome: __________  lados: ___")
            an.append(f"{names[n]}, {n}")
        y -= 102
    return an


def rects(r, mode):
    global y
    an = []
    text("Calcule o " + ("PERÍMETRO (soma de todos os lados)" if mode == "p" else "a ÁREA (base × altura)") + " de cada figura:", 10.5, 4)
    dims = [(6, 3), (5, 5), (8, 2), (7, 4), (10, 6), (9, 9)] if mode == "p" else [(4, 3), (6, 6), (8, 5), (12, 2), (7, 7), (9, 4)]
    cols = 3; colw = (W - 2 * M - 8) / cols; s = 9
    for i in range(0, 6, cols):
        ensure(118)
        for j, (a, b) in enumerate(dims[i:i + cols]):
            x = M + 24 + j * colw; yy = y - 20
            c.setStrokeColor(INK); c.setFillColor(HexColor("#fdebd0")); c.setLineWidth(1.2)
            c.rect(x, yy - b * s, a * s, b * s, fill=1, stroke=1)
            c.setFillColor(INK); c.setFont("A", 9.5)
            c.drawCentredString(x + a * s / 2, yy + 3, f"{a} cm"); c.drawString(x + a * s + 4, yy - b * s / 2 - 3, f"{b} cm")
            c.setFont("A", 10.5)
            c.drawString(x - 14, y - 110, f"{chr(97 + i + j)}) " + ("P" if mode == "p" else "A") + " = ________")
            an.append(f"{2 * (a + b)} cm" if mode == "p" else f"{a * b} cm²")
        y -= 120
    return an


def crivo():
    global y
    text("Crivo de Eratóstenes: risque o 1. Depois, circule o 2 e risque todos os múltiplos de 2. Circule o 3 e risque "
         "seus múltiplos. Faça o mesmo com 5 e 7. Os números que sobrarem são os PRIMOS.", 10.5, 4)
    s = 30; x0 = M + (W - 2 * M - 10 * s) / 2
    ensure(10 * s + 10)
    for i in range(10):
        for j in range(10):
            n = i * 10 + j + 1
            c.setStrokeColor(LINEC); c.rect(x0 + j * s, y - (i + 1) * s, s, s, fill=0, stroke=1)
            c.setFillColor(INK); c.setFont("A", 11); c.drawCentredString(x0 + j * s + s / 2, y - (i + 1) * s + 10, str(n))
    y -= 10 * s + 10
    pr = [n for n in range(2, 101) if all(n % d for d in range(2, int(n ** 0.5) + 1))]
    return ["Primos até 100: " + ", ".join(map(str, pr))]


# ------------------------------------------------------------- WORD SEARCH
def strip(s):
    return "".join(ch for ch in unicodedata.normalize("NFD", s.upper()) if unicodedata.category(ch) != "Mn").replace(" ", "")


def wordsearch(words, seed, n=13):
    global y
    r = random.Random(seed)
    g = [[None] * n for _ in range(n)]
    dirs = [(0, 1), (1, 0), (1, 1), (-1, 1)]
    placed = []
    for w in sorted(words, key=len, reverse=True):
        s = strip(w)
        for _ in range(500):
            dr, dc = r.choice(dirs)
            r0, c0 = r.randrange(n), r.randrange(n)
            r1, c1 = r0 + dr * (len(s) - 1), c0 + dc * (len(s) - 1)
            if not (0 <= r1 < n and 0 <= c1 < n): continue
            if all(g[r0 + dr * k][c0 + dc * k] in (None, s[k]) for k in range(len(s))):
                for k in range(len(s)): g[r0 + dr * k][c0 + dc * k] = s[k]
                placed.append(w); break
    for i in range(n):
        for j in range(n):
            if g[i][j] is None: g[i][j] = chr(65 + r.randrange(26))
    s = 24; x0 = M + 10
    ensure(n * s + 10)
    for i in range(n):
        for j in range(n):
            c.setFillColor(INK); c.setFont("A", 14)
            c.drawCentredString(x0 + j * s + s / 2, y - (i + 1) * s + 7, g[i][j])
    c.setStrokeColor(LINEC); c.roundRect(x0 - 4, y - n * s - 6, n * s + 8, n * s + 10, 6, fill=0, stroke=1)
    xl = x0 + n * s + 24
    c.setFillColor(GREY); c.setFont("A", 10); c.drawString(xl, y - 12, "Encontre as palavras:")
    for k, w in enumerate(placed):
        c.setFillColor(INK); c.setFont("A", 11.5); c.drawString(xl, y - 32 - k * 19, "□ " + w.upper())
    c.setFillColor(GREY); c.setFont("A", 9)
    c.drawString(xl, y - 40 - len(placed) * 19, "(na horizontal, vertical")
    c.drawString(xl, y - 52 - len(placed) * 19, "e diagonal)")
    y -= n * s + 16


# ------------------------------------------------------------- CONTENT
FRASES = ["Quem lê viaja sem sair do lugar.", "Devagar se vai ao longe.", "Grão a grão, a galinha enche o papo.",
          "A prática leva à perfeição.", "Cada dia é uma nova chance de aprender.", "Quem planta colhe.",
          "A união faz a força.", "Gentileza gera gentileza.", "O esforço de hoje é a vitória de amanhã.",
          "Água mole em pedra dura, tanto bate até que fura.", "Antes tarde do que nunca.",
          "Quem espera sempre alcança.", "Ler é sonhar de olhos abertos.", "Errar faz parte de aprender.",
          "Nem tudo que reluz é ouro.", "Mais vale um pássaro na mão do que dois voando.",
          "Para bom entendedor, meia palavra basta.", "O saber não ocupa lugar.", "Pouco a pouco se vai longe.",
          "Quem não arrisca não petisca.", "Uma andorinha só não faz verão.", "Em terra de cego, quem tem um olho é rei.",
          "Cão que ladra não morde.", "De grão em grão se enche o celeiro.", "Querer é poder.",
          "Amigo é aquele que fica quando todos vão.", "Cada um colhe o que planta.", "Hoje eu faço o meu melhor.",
          "Aprender é a única coisa que a mente nunca cansa.", "A leitura abre portas para o mundo."]

DIAS_PT = ["segunda-feira", "terça-feira", "quarta-feira", "quinta-feira", "sexta-feira", "sábado", "domingo"]
LIGHT = {dt.date(2026, 12, 24): "Véspera de Natal", dt.date(2026, 12, 25): "Natal",
         dt.date(2026, 12, 31): "Véspera de Ano Novo", dt.date(2027, 1, 1): "Ano Novo"}

WEEKS = ["Números naturais e tabuada", "Natal (semana leve)", "Ano Novo (semana leve)", "Frações",
         "Números decimais e porcentagem", "Geometria e medidas", "Prévia do 7º ano: números negativos",
         "Revisão geral e volta às aulas"]
START = dt.date(2026, 12, 14)


# ---- per-day "matéria do dia" content; each fn draws and returns answers list
def P_w1_qua():
    a = []
    q(1, "Complete com S, SS ou Ç:", 0)
    grid_items(["pá__aro", "a__úcar", "pe__oa", "can__ado", "ma__ã", "cabe__a", "dan__a", "pen__ar", "a__ado", "almo__o"], 5, 22, 11.5)
    a.append("ss, ç, ss, s, ç, ç, ç, s, ss, ç")
    q(2, "Complete com X ou CH:", 0)
    grid_items(["__ícara", "__uva", "en__ada", "mo__ila", "cai__a", "bi__o", "li__o", "fe__adura", "pei__e", "__ave"], 5, 22, 11.5)
    a.append("x, ch, x, ch, x, ch, x, ch, x, ch")
    q(3, "Escreva uma frase usando duas palavras dos exercícios acima.", 2)
    return a


def C_w1():
    q(1, "Complete a sequência dos níveis de organização do corpo: célula → __________ → órgão → __________ → organismo.", 0)
    q(2, "Cite 3 órgãos do corpo humano e a função de cada um.", 3)
    q(3, "Por que dizemos que a célula é a \"unidade básica da vida\"?", 2)
    return ["1) tecido; sistema", "3) todo ser vivo é formado por células; é a menor parte com vida"]


def G_w1():
    q(1, "Quais são os 4 estados da Região Sudeste e as suas capitais?", 2)
    q(2, "Em qual continente fica o Brasil? Cite 3 países que fazem fronteira com ele.", 2)
    q(3, "Qual oceano banha todo o litoral brasileiro?", 1)
    q(4, "Em qual estado e cidade você mora? Qual é a capital do seu estado?", 1)
    return ["1) SP–São Paulo; RJ–Rio de Janeiro; MG–Belo Horizonte; ES–Vitória",
            "2) América do Sul; ex.: Argentina, Uruguai, Paraguai, Bolívia, Peru, Colômbia, Venezuela", "3) Atlântico"]


def I_w1(r):
    text("1) Ligue o inglês ao português, escrevendo o número certo nos parênteses:", 10.5, 4)
    a = match_table([("Hello", "Olá"), ("Good morning", "Bom dia"), ("Good night", "Boa noite"),
                     ("How are you?", "Como vai você?"), ("Nice to meet you", "Prazer em conhecer"),
                     ("Goodbye", "Tchau"), ("See you later", "Até mais")], r)
    text("2) Complete sobre você: My name is ________. I am ____ years old. I live in ________. I like ________.", 10.5, 4)
    lines(2)
    return [a]


def P_w2_seg():
    q(1, "Separe as sílabas: Natal, presente, família, alegria, estrela.", 2)
    q(2, "Escreva um cartão de Natal para alguém da família (data, saudação, mensagem e assinatura).", 6)
    return ["1) Na-tal; pre-sen-te; fa-mí-li-a; a-le-gri-a; es-tre-la"]


def C_w2():
    q(1, "Em qual hemisfério (Norte ou Sul) fica a maior parte do Brasil?", 1)
    q(2, "Por que é verão no Brasil em dezembro, enquanto é inverno nos Estados Unidos?", 3)
    q(3, "Quais são as 4 estações do ano e em que mês cada uma começa no Brasil?", 2)
    return ["1) Sul", "2) O eixo da Terra é inclinado: em dezembro o hemisfério sul recebe a luz do Sol mais diretamente",
            "3) verão (dez), outono (mar), inverno (jun), primavera (set)"]


def P_w2_qua():
    q(1, "Coloque em ordem alfabética: presente, árvore, ceia, família, estrela, natal, bola, viagem.", 2)
    q(2, "Escreva 5 palavras que rimam com NATAL (ex.: legal).", 1)
    return ["1) árvore, bola, ceia, estrela, família, natal, presente, viagem"]


def P_w3_seg():
    q(1, "Ditado: um adulto dita 12 palavras dos exercícios de ortografia de 16/12. Escreva aqui:", 0)
    grid_items(["______________"] * 12, 3, 24, 11)
    q(2, "Reescreva a frase corrigindo os 3 erros: \"Eu vi um paçaro na jinela da cosinha.\"", 1)
    return ["2) Eu vi um pássaro na janela da cozinha."]


def C_w3():
    q(1, "Quanto tempo a Terra leva para girar em torno de si mesma? Como se chama esse movimento?", 1)
    q(2, "Quanto tempo a Terra leva para dar uma volta ao redor do Sol? Como se chama esse movimento?", 1)
    q(3, "Por que existe o ano bissexto, com o dia 29 de fevereiro?", 2)
    return ["1) cerca de 24 horas; rotação", "2) cerca de 365 dias e 6 horas; translação",
            "3) as 6 horas que sobram a cada ano somam 1 dia a cada 4 anos"]


def P_w3_qua():
    q(1, "Procure no livro que você está lendo 3 palavras com X e 3 palavras com CH:", 2)
    q(2, "Complete: Feliz Ano ________! Em 2027 eu quero ________________________.", 1)
    return []


def P_w4_seg():
    q(1, "Escreva P para substantivo PRÓPRIO e C para COMUM:", 0)
    grid_items(["(  ) Brasil", "(  ) cachorro", "(  ) Maria", "(  ) cidade", "(  ) Rio de Janeiro", "(  ) livro",
                "(  ) Amazonas", "(  ) escola"], 4, 22, 11)
    q(2, "Escreva o substantivo COLETIVO:", 0)
    grid_items(["abelhas: ________", "lobos: ________", "peixes: ________", "estrelas: ________",
                "músicos: ________", "ilhas: ________"], 3, 22, 11)
    q(3, "Copie do seu livro 5 substantivos próprios e 5 comuns.", 2)
    return ["1) P, C, P, C, P, C, P, C", "2) enxame, alcateia, cardume, constelação, banda/orquestra, arquipélago"]


def C_w4():
    q(1, "Quais são os 3 estados físicos da água? Dê um exemplo de cada.", 2)
    q(2, "Dê o nome da mudança: gelo → água: ________   água → vapor: ________   vapor → água: ________   água → gelo: ________", 0)
    box_draw(120, "3) Desenhe o ciclo da água (evaporação, nuvens, chuva, rios e mar):")
    return ["1) sólido (gelo), líquido (água), gasoso (vapor)", "2) fusão; vaporização/evaporação; condensação; solidificação"]


def P_w4_qua():
    q(1, "Em cada frase, sublinhe o ADJETIVO e circule o VERBO:", 0)
    for s in ["O menino corajoso salvou o gato.", "A menina alta correu muito.", "Nós comemos uma pizza deliciosa.",
              "O céu azul brilhava.", "Meu cachorro bravo latiu."]:
        text("•  " + s, 11.5, 16)
    q(2, "Escreva 3 adjetivos que descrevem você:", 1)
    q(3, "Escreva 3 verbos que você fez hoje:", 1)
    return ["1) corajoso/salvou; alta/correu; deliciosa/comemos; azul/brilhava; bravo/latiu"]


def H_w4():
    q(1, "Qual rio foi essencial para o Egito Antigo? E quais rios para a Mesopotâmia?", 1)
    q(2, "Como era chamado o rei do Egito Antigo?", 1)
    q(3, "Como se chamava a escrita dos egípcios? E a dos mesopotâmicos?", 1)
    q(4, "Para que serviam as pirâmides?", 2)
    return ["1) Nilo; Tigre e Eufrates", "2) faraó", "3) hieróglifos; cuneiforme", "4) eram túmulos dos faraós"]


def I_w4(r):
    q(1, "Escreva os números por extenso em inglês:", 0)
    grid_items(["7 = ________", "12 = ________", "15 = ________", "20 = ________", "33 = ________",
                "48 = ________", "50 = ________", "99 = ________", "100 = ________"], 3, 22, 11)
    q(2, "Escreva os dias da semana em inglês: segunda, terça, quarta, quinta, sexta, sábado e domingo.", 2)
    return ["1) seven, twelve, fifteen, twenty, thirty-three, forty-eight, fifty, ninety-nine, one hundred",
            "2) Monday, Tuesday, Wednesday, Thursday, Friday, Saturday, Sunday"]


TEXTO_NOTICIA = ("CACHORRO AJUDA A ENCONTRAR MENINO PERDIDO NA PRAIA. No último domingo, um menino de 7 anos se "
                 "perdeu dos pais em uma praia lotada. Depois de quase uma hora de buscas, foi Tobias, um cachorro "
                 "vira-lata que vive com os salva-vidas, quem encontrou o garoto perto das pedras. Segundo os "
                 "salva-vidas, Tobias já tinha ajudado em outras duas ocasiões. A família agradeceu e prometeu "
                 "voltar para visitar o novo amigo. (Texto criado para esta cartilha.)")


def P_w5_seg():
    text("Leia a notícia:", 10.5, 4)
    text(TEXTO_NOTICIA, 11, 14)
    q(1, "Qual é o fato principal da notícia?", 1)
    q(2, "Quando e onde aconteceu?", 1)
    q(3, "Quem encontrou o menino? Onde ele estava?", 1)
    q(4, "Qual palavra do texto mostra que Tobias não tem raça definida?", 1)
    q(5, "Você acha que o título é bom? Crie outro título.", 1)
    return ["1) um cachorro encontrou um menino perdido na praia", "2) no último domingo, numa praia lotada",
            "3) Tobias, o cachorro; perto das pedras", "4) vira-lata"]


def C_w5():
    q(1, "Escreva HO para mistura homogênea (uma fase só) e HE para heterogênea (dá para ver as partes):", 0)
    grid_items(["(  ) água e óleo", "(  ) água e sal dissolvido", "(  ) café com açúcar", "(  ) areia e água",
                "(  ) feijão e arroz crus"], 3, 22, 11)
    q(2, "Como separar a areia da água? E o sal da água?", 2)
    q(3, "Experimento: dissolva sal num copo d'água e deixe um pires com essa água no sol por 2 dias. O que aconteceu?", 2)
    return ["1) HE, HO, HO, HE, HE", "2) areia: filtração ou decantação; sal: evaporação da água"]


def P_w5_qua():
    text("Escolha uma tirinha (gibi, jornal ou internet), cole ou copie aqui, e responda:", 10.5, 4)
    box_draw(70, "Cole ou desenhe a tirinha aqui")
    q(1, "Quem são os personagens?", 1)
    q(2, "O que acontece na história?", 1)
    q(3, "Onde está o humor? Explique por que é engraçada.", 2)
    return []


def G_w5():
    q(1, "Quais são os 6 biomas brasileiros?", 2)
    q(2, "Qual é o maior bioma do Brasil?", 1)
    q(3, "Qual bioma tem clima semiárido, com pouca chuva, e fica principalmente no Nordeste?", 1)
    q(4, "Qual é o bioma do lugar onde você mora? Cite uma planta ou animal típico dele.", 1)
    return ["1) Amazônia, Cerrado, Mata Atlântica, Caatinga, Pampa e Pantanal", "2) Amazônia", "3) Caatinga"]


def I_w5(r):
    text("1) Food and drinks: escreva o número certo nos parênteses:", 10.5, 4)
    a = match_table([("apple", "maçã"), ("bread", "pão"), ("milk", "leite"), ("water", "água"), ("rice", "arroz"),
                     ("beans", "feijão"), ("cheese", "queijo"), ("egg", "ovo"), ("chicken", "frango")], r)
    q(2, "Escreva 2 frases com I like... e 2 frases com I don't like... (ex.: I like rice.)", 3)
    return [a]


def P_w6_seg():
    q(1, "Reescreva colocando a pontuação correta (. , ? !):", 0)
    for s in ["Que dia lindo", "Você vai à praia amanhã", "Comprei pão leite e frutas", "Pedro venha aqui agora",
              "Hoje é segunda-feira"]:
        text("•  " + s, 11.5, 16); lines(1, 30, 18)
    return ["Que dia lindo! / Você vai à praia amanhã? / Comprei pão, leite e frutas. / Pedro, venha aqui agora! / Hoje é segunda-feira."]


def C_w6():
    q(1, "Escreva os 8 planetas em ordem, do mais perto ao mais longe do Sol:", 2)
    q(2, "Qual é o maior planeta? E o mais próximo do Sol?", 1)
    q(3, "Qual planeta é famoso pelos seus anéis?", 1)
    q(4, "O Sol é um planeta ou uma estrela?", 1)
    return ["1) Mercúrio, Vênus, Terra, Marte, Júpiter, Saturno, Urano, Netuno", "2) Júpiter; Mercúrio", "3) Saturno",
            "4) estrela"]


TEXTO_CORRIDO = ("No sábado fomos à casa da minha avó. Ela mora numa cidade pequena perto da serra. Quando chegamos, "
                 "ela tinha feito um bolo de fubá enorme. Depois do almoço, meu primo e eu fomos explorar o quintal. "
                 "Encontramos um ninho de passarinho no pé de goiaba e ficamos olhando em silêncio. À noite, todos se "
                 "sentaram na varanda para ouvir as histórias do meu avô. Foi o melhor fim de semana das férias.")


def P_w6_qua():
    text("O texto abaixo foi escrito sem parágrafos. Reescreva-o em 3 parágrafos (chegada, tarde e noite), "
         "começando cada um um pouco mais para dentro:", 10.5, 4)
    text(TEXTO_CORRIDO, 11, 14)
    lines(10)
    return []


def H_w6():
    q(1, "Em qual cidade grega surgiu a democracia?", 1)
    q(2, "O que significa a palavra \"democracia\"?", 1)
    q(3, "Onde surgiram os Jogos Olímpicos?", 1)
    q(4, "Cite 2 deuses gregos e o que cada um representava.", 2)
    return ["1) Atenas", "2) governo do povo", "3) em Olímpia, na Grécia Antiga", "4) ex.: Zeus (rei dos deuses, céu e raios); Poseidon (mar); Atena (sabedoria)"]


def I_w6(r):
    text("1) My house: escreva o número certo nos parênteses:", 10.5, 4)
    a = match_table([("bedroom", "quarto"), ("kitchen", "cozinha"), ("bathroom", "banheiro"), ("living room", "sala"),
                     ("door", "porta"), ("window", "janela"), ("bed", "cama"), ("chair", "cadeira")], r)
    box_draw(110, "2) Desenhe a planta da sua casa e escreva o nome dos cômodos em inglês")
    return [a]


def P_w7_seg():
    text("Sobre o livro que você está lendo:", 10.5, 4)
    q(1, "Personagens principais (quem são e como são):", 2)
    q(2, "Tempo: quando a história acontece?", 1)
    q(3, "Espaço: onde ela acontece?", 1)
    q(4, "Conflito: qual é o problema principal da história?", 2)
    return []


def C_w7():
    q(1, "Organize a cadeia alimentar com setas: gavião, capim, gafanhoto, sapo.", 1)
    q(2, "O que são PRODUTORES, CONSUMIDORES e DECOMPOSITORES? Dê um exemplo de cada.", 3)
    box_draw(80, "3) Monte uma cadeia alimentar com 5 seres vivos:")
    return ["1) capim → gafanhoto → sapo → gavião",
            "2) produtores fazem o próprio alimento (plantas); consumidores comem outros seres (animais); decompositores decompõem restos (fungos e bactérias)"]


def P_w7_qua():
    text("Planeje uma história que você vai escrever na sexta-feira:", 10.5, 4)
    for k in ["Título:", "Personagens:", "Onde e quando:", "Começo:", "Conflito (o problema):", "Final (como resolve):"]:
        text(k, 10.5, 10, COL["Português"]); lines(1 if k in ("Título:", "Onde e quando:") else 2, 16, 18)
    return []


def G_w7():
    q(1, "Qual é o maior rio do Brasil em volume de água?", 1)
    q(2, "O que é uma planície? E um planalto?", 2)
    q(3, "Pesquise: qual é o principal rio do seu estado? E o ponto mais alto?", 2)
    return ["1) rio Amazonas", "2) planície: área plana e baixa; planalto: área mais alta, de superfície irregular, desgastada pela erosão"]


def I_w7(r):
    text("1) Daily routine: escreva o número certo nos parênteses:", 10.5, 4)
    a = match_table([("wake up", "acordar"), ("take a shower", "tomar banho"), ("have breakfast", "tomar café da manhã"),
                     ("brush my teeth", "escovar os dentes"), ("go to school", "ir para a escola"), ("study", "estudar"),
                     ("go to bed", "ir dormir")], r)
    q(2, "Escreva sua rotina em 5 frases (ex.: I wake up at 8 o'clock.)", 5)
    return [a]


def P_w8_seg():
    q(1, "Classifique: OX (oxítona, sílaba forte é a última), PAR (paroxítona, penúltima) ou PRO (proparoxítona, antepenúltima):", 0)
    grid_items(["café ____", "lâmpada ____", "lápis ____", "sofá ____", "médico ____", "açúcar ____", "jacaré ____",
                "pássaro ____", "fácil ____", "música ____"], 4, 22, 11)
    q(2, "Toda proparoxítona tem acento? Copie 3 do seu livro.", 2)
    return ["1) OX, PRO, PAR, OX, PRO, PAR, OX, PRO, PAR, PRO", "2) sim, todas são acentuadas"]


def C_w8():
    for i, t in enumerate(["o corpo humano", "a água", "o Sistema Solar", "as cadeias alimentares"]):
        q(i + 1, f"Escreva 2 coisas que você aprendeu sobre {t}:", 2)
    return []


def P_w8_qua():
    q(1, "Ditado final: um adulto dita as mesmas 12 palavras do ditado de 28/12. Compare: você melhorou?", 0)
    grid_items(["______________"] * 12, 3, 24, 11)
    q(2, "Quantas palavras você acertou em 28/12? ____  E hoje? ____", 0)
    return []


def HG_w8():
    q(1, "Complete: o rio do Egito era o ________; a democracia surgiu em ________; o maior bioma do Brasil é a ________.", 1)
    q(2, "Qual foi o assunto mais interessante destas férias? Por quê?", 3)
    return ["1) Nilo; Atenas; Amazônia"]


def I_w8(r):
    q(1, "Write about you again: My name is... I am... years old. I live in... I like...", 3)
    q(2, "Complete: My vacation was ________. I read ________. I learned ________.", 2)
    q(3, "Compare com o que você escreveu em 18/12. O que melhorou?", 1)
    return []


MAT = {  # (week, weekday) -> (label, builder)
    (0, 2): ("Tabuada do 6 ao 9 e contas armadas", lambda r: math_grid(m_tabuada, r, 3) + armed(lambda r: [x[:4] for x in m_ops(r)], r)),
    (0, 3): ("Expressões numéricas", lambda r: math_grid(m_expr, r, 3, "Ordem: 1º o que está entre parênteses; 2º multiplicação e divisão; 3º adição e subtração.")),
    (0, 4): ("Problemas com as 4 operações", "prob1"),
    (1, 0): ("Tabuada completa (marque o tempo!)", lambda r: math_grid(m_tabuada_full, r, 3)),
    (1, 1): ("Cálculo mental: faça de cabeça e só escreva o resultado", lambda r: math_grid(m_mental, r, 3)),
    (1, 2): ("Matemática em família", "jogo"),
    (2, 0): ("Múltiplos", lambda r: math_grid(m_multiplos, r, 1, "Escreva os 6 primeiros múltiplos, começando pelo próprio número. Ex.: múltiplos de 2: 2, 4, 6, 8, 10, 12.", 28)),
    (2, 1): ("Divisores e divisibilidade", "divis"),
    (2, 2): ("Números primos", lambda r: crivo()),
    (3, 0): ("O que é fração", lambda r: frac_bars(r)),
    (3, 1): ("Frações equivalentes e simplificação", lambda r: math_grid(m_frac_equiv, r, 3)),
    (3, 2): ("Comparando frações: use > ou <", lambda r: math_grid(m_frac_cmp, r, 3, "Dica: desenhe barras ou transforme para o mesmo denominador.")),
    (3, 3): ("Somar e subtrair frações", lambda r: math_grid(m_frac_ops, r, 3, "Denominadores diferentes? Encontre frações equivalentes com o mesmo denominador.")),
    (3, 4): ("Fração de uma quantidade", "fracq"),
    (4, 0): ("Números decimais", lambda r: math_grid(m_dec_write, r, 2)),
    (4, 1): ("Somar e subtrair decimais (vírgula embaixo de vírgula!)", lambda r: armed(m_dec_addsub, r)),
    (4, 2): ("Multiplicar e dividir por 10, 100 e 1000", lambda r: math_grid(m_dec_pow10, r, 3, "Dica: a vírgula anda para a direita (×) ou para a esquerda (÷) tantas casas quantos forem os zeros.")),
    (4, 3): ("Porcentagem", lambda r: math_grid(m_pct, r, 3, "10% = dividir por 10 · 50% = metade · 25% = metade da metade.")),
    (4, 4): ("Problemas com dinheiro e porcentagem", "prob2"),
    (5, 0): ("Ângulos", lambda r: angles(r)),
    (5, 1): ("Polígonos", lambda r: polygons(r)),
    (5, 2): ("Perímetro", lambda r: rects(r, "p")),
    (5, 3): ("Área", lambda r: rects(r, "a")),
    (5, 4): ("Unidades de medida", "unid"),
    (6, 0): ("Números negativos no dia a dia", "neg1"),
    (6, 1): ("A reta numérica: use > ou <", "neg2"),
    (6, 2): ("Somar e subtrair números inteiros", lambda r: math_grid(m_intops, r, 3, "Dica: use a reta numérica: somar = andar para a direita; subtrair = andar para a esquerda.")),
    (6, 3): ("Problemas com saldo e temperatura", "neg3"),
    (6, 4): ("Desafio estilo olimpíada", "olimp"),
    (7, 0): ("Revisão: operações e frações", lambda r: math_grid(lambda r: m_mix(r, [m_expr, m_frac_equiv, m_frac_ops, m_frac_qty]), r, 3)),
    (7, 1): ("Revisão: decimais, porcentagem e geometria", lambda r: math_grid(lambda r: m_mix(r, [m_dec_pow10, m_pct, m_dec_write]), r, 3) + rects(r, "a")),
    (7, 2): ("\"Prova\" de revisão: um adulto escolhe 15 questões das semanas anteriores", "prova"),
    (7, 3): ("Correção da prova", "correc"),
    (7, 4): ("Organizar para a volta às aulas", "org"),
}


def special_math(kind, r):
    global y
    a = []
    if kind == "prob1":
        q(1, "Uma escola tem 18 turmas com 32 alunos cada. Quantos alunos há na escola?", 2); a.append("1) 576")
        q(2, "Um ônibus leva 45 pessoas. Quantos ônibus são necessários para levar 300 pessoas?", 2); a.append("2) 7 ônibus (6 não bastam)")
        q(3, "João tinha R$ 1.250,00. Gastou R$ 389,00 e depois ganhou R$ 150,00. Com quanto ficou?", 2); a.append("3) R$ 1.011,00")
        q(4, "Uma caixa tem 24 lápis. Quantos lápis há em 15 caixas? Se dividir tudo entre 8 alunos, quantos cada um recebe?", 2); a.append("4) 360; 45")
        q(5, "Invente um problema de divisão e peça para alguém da família resolver.", 2)
    elif kind == "jogo":
        text("Jogue dominó, uno ou baralho com a família e marque os pontos de cada rodada. Some tudo no final!", 10.5, 4)
        grid_items(["Rodada 1: ____ ____ ____", "Rodada 2: ____ ____ ____", "Rodada 3: ____ ____ ____",
                    "Rodada 4: ____ ____ ____", "Rodada 5: ____ ____ ____", "TOTAL: ____ ____ ____"], 2, 26, 11)
        q(1, "Quem venceu? Por quantos pontos de diferença?", 1)
    elif kind == "divis":
        it, an = m_divisores(r); grid_items(it, 2, 24, 11); a += an
        text("Regras: por 2, termina em número par · por 3, a soma dos algarismos é múltiplo de 3 · por 5, termina em 0 ou 5 · por 10, termina em 0.", 10, 4, GREY)
        q(7, "Quais destes números são divisíveis por 3? 123, 250, 405, 711, 1000, 222", 1); a.append("7) 123, 405, 711, 222")
        q(8, "Quais são divisíveis por 5? 125, 342, 900, 1005, 77", 1); a.append("8) 125, 900, 1005")
    elif kind == "fracq":
        it, an = m_frac_qty(r); grid_items(it, 3, 24, 11.5); a += an
        q(10, "Numa turma de 30 alunos, 2/3 gostam de futebol. Quantos alunos gostam de futebol?", 1); a.append("10) 20")
        q(11, "Pedro comeu 3/8 de uma pizza e Ana comeu 2/8. Que fração da pizza sobrou?", 1); a.append("11) 3/8")
    elif kind == "prob2":
        q(1, "Uma camiseta custa R$ 40,00 e está com 25% de desconto. Quanto vou pagar?", 2); a.append("1) R$ 30,00")
        q(2, "Comprei 2 sorvetes de R$ 7,50 e um suco de R$ 4,80. Paguei com R$ 50,00. Quanto recebi de troco?", 2); a.append("2) R$ 30,20")
        q(3, "Um jogo de R$ 200,00 teve aumento de 10%. Qual é o novo preço?", 2); a.append("3) R$ 220,00")
        q(4, "Em uma prova de 20 questões, acertei 15. Qual foi a porcentagem de acertos?", 2); a.append("4) 75%")
        q(5, "Faça uma lista de compras com 5 itens e preços (pode inventar) e calcule o total.", 3)
    elif kind == "unid":
        it = ["3 km = ______ m", "250 cm = ______ m", "1,5 m = ______ cm", "2 kg = ______ g", "500 g = ______ kg",
              "3 L = ______ mL", "750 mL = ______ L", "2 h = ______ min", "180 min = ______ h"]
        an = ["3000 m", "2,5 m", "150 cm", "2000 g", "0,5 kg", "3000 mL", "0,75 L", "120 min", "3 h"]
        grid_items(it, 3, 24, 11); a += an
        q(10, "Uma garrafa tem 2 L. Quantos copos de 250 mL dá para encher?", 1); a.append("10) 8 copos")
    elif kind == "neg1":
        for i, s in enumerate(["Em uma cidade fazia 5 °C e a temperatura caiu 8 °C. Qual a nova temperatura?",
                               "Um mergulhador está a 12 metros abaixo do nível do mar. Como representar com número?",
                               "O elevador estava no 2º subsolo (−2) e subiu 7 andares. Em que andar parou?",
                               "Tinha R$ 50,00 e gastei R$ 80,00 no cartão. Qual é meu saldo?"]):
            q(i + 1, s, 1)
        a += ["1) −3 °C", "2) −12 m", "3) 5º andar", "4) −R$ 30,00"]
    elif kind == "neg2":
        it, an = m_negcmp(r); grid_items(it, 3, 24, 12); a += an
        q(7, "Coloque em ordem crescente: 4, −3, 0, −7, 2, −1", 1); a.append("7) −7, −3, −1, 0, 2, 4")
        ensure(50); x0 = M + 20; x1 = W - M - 20; yy = y - 24
        c.setStrokeColor(INK); c.setLineWidth(1.2); c.line(x0, yy, x1, yy)
        for k in range(-10, 11):
            xx = x0 + (k + 10) * (x1 - x0) / 20
            c.line(xx, yy - 4, xx, yy + 4)
            if k in (-10, 0, 10): c.setFont("A", 9); c.setFillColor(INK); c.drawCentredString(xx, yy - 16, str(k))
        text("", 1); y -= 30
        text("8) Escreva os números que faltam na reta numérica acima.", 10.5, 4)
    elif kind == "neg3":
        q(1, "Minha conta tinha −R$ 20,00 e depositei R$ 75,00. Qual é o novo saldo?", 1); a.append("1) R$ 55,00")
        q(2, "De manhã fazia −4 °C e à tarde 9 °C. Quantos graus a temperatura subiu?", 1); a.append("2) 13 °C")
        q(3, "Um submarino estava a −150 m e subiu 60 m. Em que profundidade ficou?", 1); a.append("3) −90 m")
        q(4, "Em um jogo, fiz +15, −8, −10 e +6 pontos. Qual foi meu total?", 1); a.append("4) +3")
    elif kind == "olimp":
        q(1, "Qual é o menor número que, dividido por 2, por 3 e por 4, deixa sempre resto 1?", 1); a.append("1) 13")
        q(2, "Quantas vezes o algarismo 1 aparece quando escrevemos os números de 1 a 20?", 1); a.append("2) 12 vezes")
        q(3, "Um tijolo pesa 1 kg mais meio tijolo. Quanto pesa um tijolo inteiro?", 1); a.append("3) 2 kg")
        q(4, "Se 5 gatos pegam 5 ratos em 5 minutos, quantos gatos pegam 100 ratos em 100 minutos?", 1); a.append("4) 5 gatos")
        text("Quer mais? O Portal da OBMEP tem provas antigas do Nível 1 (6º e 7º anos) com gabarito.", 10, 4, GREY)
    elif kind == "prova":
        text("Um adulto escolhe 15 exercícios das semanas 1, 4, 5 e 6 (sem olhar as respostas) e copia aqui. "
             "Faça sem consultar e com tempo de 40 minutos.", 10.5, 4)
        lines(16, 12, 22)
    elif kind == "correc":
        text("Corrija a prova de ontem com um adulto, usando o gabarito. Para cada erro, refaça aqui e explique o que errou:", 10.5, 4)
        lines(12, 12, 22)
        text("Nota da prova: ____ / 15", 11.5, 4)
    elif kind == "org":
        for t in ["Material escolar conferido (cadernos, lápis, borracha, régua, mochila)", "Uniforme separado",
                  "Horário das aulas anotado", "Um horário de estudo em casa combinado (ex.: 30 min após o almoço)",
                  "Lista de livros do 7º ano verificada"]:
            text("□  " + t, 11, 10)
        q(1, "Qual é a sua meta para o 7º ano?", 2)
    return a


SUBJ = {  # (week, weekday) -> (subject, label, fn)
    (0, 2): ("Português", "Português: S, SS, Ç, X e CH", P_w1_qua),
    (0, 3): ("Geografia", "Geografia: o Brasil no mapa", G_w1), (0, 4): ("Inglês", "Inglês: cumprimentos", I_w1),
    (1, 0): ("Português", "Português: sílabas e cartão de Natal", P_w2_seg), (1, 1): ("Ciências", "Ciências: as estações do ano", C_w2),
    (1, 2): ("Português", "Português: ordem alfabética e rimas", P_w2_qua),
    (2, 0): ("Português", "Português: ditado", P_w3_seg), (2, 1): ("Ciências", "Ciências: os movimentos da Terra", C_w3),
    (2, 2): ("Ciências", "Ciências: o corpo humano e as células", C_w1),
    (3, 0): ("Português", "Português: substantivos", P_w4_seg), (3, 1): ("Ciências", "Ciências: o ciclo da água", C_w4),
    (3, 2): ("Português", "Português: adjetivos e verbos", P_w4_qua), (3, 3): ("História", "História: Egito e Mesopotâmia", H_w4),
    (3, 4): ("Inglês", "Inglês: números e dias da semana", I_w4),
    (4, 0): ("Português", "Português: interpretação de notícia", P_w5_seg), (4, 1): ("Ciências", "Ciências: misturas", C_w5),
    (4, 2): ("Português", "Português: tirinha", P_w5_qua), (4, 3): ("Geografia", "Geografia: biomas do Brasil", G_w5),
    (4, 4): ("Inglês", "Inglês: food and drinks", I_w5),
    (5, 0): ("Português", "Português: pontuação", P_w6_seg), (5, 1): ("Ciências", "Ciências: o Sistema Solar", C_w6),
    (5, 2): ("Português", "Português: parágrafos", P_w6_qua), (5, 3): ("História", "História: a Grécia Antiga", H_w6),
    (5, 4): ("Inglês", "Inglês: my house", I_w6),
    (6, 0): ("Português", "Português: elementos da narrativa", P_w7_seg), (6, 1): ("Ciências", "Ciências: cadeia alimentar", C_w7),
    (6, 2): ("Português", "Português: sinônimos e antônimos", P_w7_qua), (6, 3): ("Geografia", "Geografia: relevo e rios", G_w7),
    (6, 4): ("Inglês", "Inglês: daily routine", I_w7),
    (7, 0): ("Português", "Português: acentuação", P_w8_seg), (7, 1): ("Ciências", "Ciências: revisão", C_w8),
    (7, 2): ("Português", "Português: ditado final", P_w8_qua), (7, 3): ("História", "História e Geografia: revisão", HG_w8),
    (7, 4): ("Inglês", "Inglês: about me", I_w8),
}

# ======================= PRODUÇÃO DE TEXTO (trilho diário)
def lesson(ls):
    global y
    rows = []
    for l in ls: rows += wrap(l, 10.3, W - 2 * M - 28)
    h = 13.5 * len(rows) + 14
    ensure(h + 10)
    c.setFillColor(WARM); c.roundRect(M, y - h, W - 2 * M, h, 8, fill=1, stroke=0)
    yy = y - 16
    for l in rows:
        c.setFillColor(INK); c.setFont("A", 10.3); c.drawString(M + 14, yy, l); yy -= 13.5
    y -= h + 8


def fill(minn=8, cap=30):
    n = max(minn, min(cap, int((y - BOTTOM - 6) / 21)))
    lines(n, 12, 21)


def fields(items):
    for lab, n in items:
        text(lab, 10.5, 6, COL["Escrita"]); lines(n + 1, 16, 19)


CHECK = "Ao terminar, revise com a Lista de Verificação (página 3)."


def T(*fn_and_label):
    return fn_and_label


def t_w1_qua():
    lesson(["O PARÁGRAFO é um bloco de frases sobre UMA ideia. Ele começa com um recuo (um espaço de 2 dedos) e tem:",
            "1 frase principal (a ideia) + 2 ou 3 frases que explicam, dão detalhes ou exemplos.",
            "Exemplo:  As férias são a melhor época do ano. Posso acordar mais tarde e encontrar meus amigos. "
            "Além disso, tenho tempo para ler os livros de que gosto."])
    text("Escreva um parágrafo (3 a 4 frases) sobre: \"Minha comida preferida\". Não esqueça o recuo!", 10.5, 4)
    fill(6, 8)
    return []


def t_w1_qui():
    lesson(["Bons escritores PLANEJAM antes de escrever: anotam ideias soltas, escolhem as melhores e decidem a ordem.",
            "Amanhã você vai escrever o texto \"O que eu quero fazer nestas férias\". Hoje é só o plano."])
    fields([("1. Chuva de ideias: escreva tudo o que vier à cabeça (lugares, pessoas, jogos, livros, metas):", 3),
            ("2. Escolha as 3 melhores ideias e numere na ordem em que vão aparecer:", 2),
            ("3. Frase para começar o texto (apresente o assunto):", 1),
            ("4. Frase para terminar o texto (um desejo ou uma expectativa):", 1)])
    return []


def t_w1_sex():
    lesson(["Escreva o texto \"O que eu quero fazer nestas férias\" usando o plano de ontem, em 3 parágrafos:",
            "1º parágrafo: apresente o assunto.   2º: conte seus planos, com detalhes.   3º: feche com um desejo.",
            "Dê um título ao texto. " + CHECK])
    fill(10)
    return []


def t_w2_seg():
    lesson(["A CARTA PESSOAL tem 5 partes:  1) local e data (Rio de Janeiro, 21 de dezembro de 2026)   2) vocativo, "
            "o nome de quem recebe (Querida vovó,)   3) corpo: a mensagem   4) despedida (Um abraço,)   5) assinatura.",
            "A linguagem é próxima e carinhosa, como numa conversa, mas com frases completas e pontuação."])
    q(1, "Para quem você vai escrever sua carta de Natal? Por que escolheu essa pessoa?", 2)
    q(2, "Escreva 3 coisas que você quer dizer a ela (lembranças, agradecimentos, novidades, desejos):", 3)
    return []


def t_w2_ter():
    lesson(["Hoje é dia de planejar a carta. Organize as ideias de ontem na ordem das 5 partes."])
    fields([("Local e data:", 1), ("Vocativo:", 1), ("1º assunto do corpo:", 1), ("2º assunto:", 1), ("3º assunto:", 1),
            ("Despedida:", 1)])
    return []


def t_w2_qua():
    lesson(["Escreva sua carta de Natal (mínimo de 10 linhas), seguindo o plano de ontem. Depois, passe a limpo num "
            "papel bonito e entregue à pessoa! " + CHECK])
    fill(10)
    return []


def t_w3_seg():
    lesson(["O RELATO PESSOAL conta um fato real que aconteceu com você: em 1ª pessoa (eu, nós), com verbos no passado "
            "e em ordem. Palavras que ajudam a mostrar a sequência: primeiro, depois, em seguida, então, por fim."])
    text("Numere as frases de 1 a 5 para colocar o relato em ordem:", 10.5, 4)
    for s in ["(   ) Depois, fomos para a praia e montamos a barraca.", "(   ) No fim do dia, voltamos cansados, mas felizes.",
              "(   ) Primeiro, acordamos bem cedo e arrumamos as malas.", "(   ) Em seguida, entramos no mar e pegamos onda.",
              "(   ) Então, meu pai preparou sanduíches para o almoço na areia."]:
        text(s, 11, 16)
    q(2, "Sublinhe, nas frases acima, as palavras que mostram a sequência.", 0)
    return ["Texto: 2, 5, 1, 3, 4 (ordem: Primeiro / Depois / Em seguida / Então / No fim do dia)"]


def t_w3_ter():
    lesson(["Planeje um relato pessoal: \"O melhor dia de 2026\"."])
    fields([("Quando foi?", 1), ("Onde?", 1), ("Quem estava com você?", 1),
            ("O que aconteceu, em 3 momentos (começo, meio, fim):", 3), ("Como você se sentiu? Por quê?", 1)])
    return []


def t_w3_qua():
    lesson(["Escreva o relato \"O melhor dia de 2026\" usando o plano de ontem. Use palavras de sequência e verbos no "
            "passado. Divida em parágrafos. " + CHECK])
    fill(10)
    return []


CONTO = ("Lucas sempre ia de bicicleta para o treino de futebol. Um dia, no caminho, a corrente quebrou, e faltavam dez "
         "minutos para o jogo. Ele tentou consertá-la, mas só sujou as mãos. Quando já ia desistir, uma senhora que "
         "passava de carro ofereceu uma carona até o campo. Lucas chegou a tempo, fez o gol da vitória e, no dia "
         "seguinte, levou flores para agradecer a ela. (Texto criado para esta cartilha.)")


def t_w4_seg():
    lesson(["Toda NARRATIVA (conto, história) tem 4 partes:  1) SITUAÇÃO INICIAL: apresenta personagens e lugar;  "
            "2) CONFLITO: surge um problema;  3) CLÍMAX: o momento de maior tensão;  4) DESFECHO: como o problema se resolve."])
    text(CONTO, 10.5, 10)
    fields([("Situação inicial:", 1), ("Conflito:", 1), ("Clímax:", 1), ("Desfecho:", 1)])
    return ["Texto: situação inicial: Lucas ia de bicicleta ao treino; conflito: a corrente quebra antes do jogo; "
            "clímax: ele está quase desistindo quando a senhora oferece carona; desfecho: chega a tempo, faz o gol e agradece"]


def t_w4_ter():
    lesson(["Personagens ganham vida com DESCRIÇÃO: características físicas (alto, cabelo cacheado, usa óculos) e "
            "psicológicas (corajoso, tímido, brincalhão). Mostre também o que o personagem QUER."])
    text("Crie o personagem principal do conto que você vai escrever na sexta:", 10.5, 4)
    fields([("Nome e idade:", 1), ("Aparência (3 características):", 1), ("Jeito de ser (3 características):", 1),
            ("O que ele(a) mais quer?", 1), ("Do que ele(a) tem medo?", 1)])
    return []


def t_w4_qua():
    lesson(["DIÁLOGO (discurso direto): para mostrar a fala do personagem, use dois-pontos, mude de linha e comece com "
            "travessão (—).   Exemplo:  Lucas perguntou:  — Você pode me ajudar?"])
    text("Reescreva as frases usando o discurso direto:", 10.5, 4)
    for i, s in enumerate(["A mãe disse que o jantar estava pronto.", "Pedro perguntou se podia ir ao parque.",
                           "A professora pediu que todos fizessem silêncio."]):
        text(f"{i + 1}) {s}", 11, 10); lines(2, 16, 19)
    return ["Texto: 1) A mãe disse: — O jantar está pronto. 2) Pedro perguntou: — Posso ir ao parque? "
            "3) A professora pediu: — Façam silêncio, por favor!"]


def t_w4_qui():
    lesson(["Planeje seu conto. Use o personagem que você criou na terça."])
    fields([("Título:", 1), ("Onde e quando acontece:", 1), ("Situação inicial:", 1), ("Conflito (o problema):", 1),
            ("Clímax (momento de maior tensão):", 1), ("Desfecho (como termina):", 1)])
    return []


def t_w4_sex():
    lesson(["Escreva seu conto (15 a 20 linhas) seguindo o plano de ontem. Inclua pelo menos um diálogo com "
            "travessão. " + CHECK])
    fill(12)
    return []


def t_w5_seg():
    lesson(["A NOTÍCIA informa um fato real. Ela tem MANCHETE (título curto, com verbo no presente: \"Cachorro ajuda a "
            "encontrar menino\") e LIDE, o 1º parágrafo, que responde: O quê? Quem? Quando? Onde? Como? Por quê?"])
    text("Volte à notícia do Tobias, no início desta página, e responda:", 10.5, 4)
    fields([("O quê? / Quem?", 1), ("Quando? / Onde?", 1), ("Como? / Por quê?", 1)])
    return ["Texto: o quê: um cachorro achou um menino perdido; quem: Tobias e um menino de 7 anos; quando: domingo; "
            "onde: numa praia lotada; como: encontrou o garoto perto das pedras; por quê: o menino se perdeu dos pais"]


def t_w5_ter():
    lesson(["Manchete boa é curta, chama a atenção e usa verbo no presente.  Ex.: \"Chuva forte alaga ruas do centro\"."])
    text("Crie uma manchete para cada fato:", 10.5, 4)
    for i, s in enumerate(["Os bombeiros resgataram um gato preso no telhado de uma escola.",
                           "O time do bairro venceu o campeonato depois de 10 anos.",
                           "Uma biblioteca nova foi inaugurada na praça da cidade.",
                           "Alunos plantaram 50 árvores no pátio da escola."]):
        text(f"{i + 1}) {s}", 10.5, 10); lines(1, 16, 19)
    return []


def t_w5_qua():
    lesson(["Planeje uma notícia sobre um fato da sua casa, da família ou do bairro (pode ser real ou inventado, "
            "mas escrito como se fosse real)."])
    fields([("Manchete:", 1), ("O quê?", 1), ("Quem?", 1), ("Quando? Onde?", 1), ("Como? Por quê?", 1),
            ("Uma fala de alguém que viu o fato (entre aspas):", 1)])
    return []


def t_w5_qui():
    lesson(["Escreva o rascunho da notícia: manchete, lide (1º parágrafo com as 6 respostas) e mais 1 ou 2 parágrafos "
            "com detalhes. Escreva em 3ª pessoa (ele, ela, eles), sem dar a sua opinião."])
    fill(10)
    return []


def t_w5_sex():
    lesson(["Releia o rascunho de ontem com a Lista de Verificação. Corrija o que for preciso e passe a notícia a limpo "
            "aqui, com capricho."])
    fill(10)
    return []


def t_w6_seg():
    lesson(["DESCREVER é fazer o leitor \"ver\" o que você vê. Use os 5 sentidos e palavras precisas: em vez de "
            "\"bonito\", diga \"colorido\", \"iluminado\", \"aconchegante\"."])
    text("Descreva a sua cozinha na hora do almoço:", 10.5, 4)
    fields([("O que eu vejo:", 1), ("O que eu ouço:", 1), ("Que cheiro sinto:", 1), ("O que eu toco:", 1),
            ("Que gosto sinto:", 1)])
    return []


def t_w6_ter():
    lesson(["CONECTIVOS ligam as ideias.  Adição: e, também, além disso.  Oposição: mas, porém, no entanto.  "
            "Causa: porque, pois, já que.  Conclusão: então, por isso, portanto.  Tempo: quando, depois, enquanto."])
    text("Complete com um conectivo adequado:", 10.5, 4)
    for i, s in enumerate(["Eu queria ir à praia, ________ choveu o dia todo.", "Estudei bastante, ________ tirei uma nota boa.",
                           "Não fui à festa ________ estava doente.", "Gosto de futebol. ________, adoro vôlei.",
                           "________ cheguei em casa, o almoço estava pronto."]):
        text(f"{i + 1}) {s}", 11, 10)
    q(6, "Escreva 2 frases suas usando \"porém\" e \"por isso\".", 2)
    return ["Texto: 1) mas/porém 2) por isso/então 3) porque/pois 4) Além disso/Também 5) Quando"]


def t_w6_qua():
    lesson(["Um texto fica cansativo quando repete a mesma palavra. Troque por pronomes (ele, ela, o, a) ou "
            "sinônimos, ou simplesmente omita a palavra."])
    text("Reescreva sem repetir \"meu cachorro\":  Meu cachorro se chama Bob. Meu cachorro adora correr no quintal. "
         "Meu cachorro come muito. Eu amo meu cachorro.", 10.5, 4)
    lines(4, 12, 20)
    return ["Texto (exemplo): Meu cachorro se chama Bob. Ele adora correr no quintal e come muito. Eu o amo."]


def t_w6_qui():
    lesson(["Planeje o texto descritivo \"O meu lugar preferido\" em 3 parágrafos: 1) que lugar é e onde fica; "
            "2) como ele é, usando os 5 sentidos; 3) por que ele é especial para você."])
    fields([("Que lugar é? Onde fica?", 1), ("O que vejo, ouço, sinto ali:", 2), ("Por que é especial:", 2),
            ("Conectivos que vou usar:", 1)])
    return []


def t_w6_sex():
    lesson(["Escreva \"O meu lugar preferido\" em 3 parágrafos, seguindo o plano de ontem. Use conectivos e evite "
            "repetições. " + CHECK])
    fill(12)
    return []


def t_w7_seg():
    lesson(["Na REDAÇÃO de opinião, você defende um ponto de vista. Primeiro, saiba diferenciar:  FATO pode ser "
            "comprovado (O Brasil tem 26 estados e o DF).  OPINIÃO é o que alguém pensa (Futebol é o melhor esporte)."])
    text("Escreva F para fato e O para opinião:", 10.5, 4)
    for s in ["(   ) A água ferve a 100 °C ao nível do mar.", "(   ) As férias deveriam durar o ano todo.",
              "(   ) Este livro tem 200 páginas.", "(   ) Este livro é chato.", "(   ) Choveu muito ontem à tarde.",
              "(   ) Dias de chuva são os melhores para ler."]:
        text(s, 11, 16)
    return ["Texto: F, O, F, O, F, O"]


def t_w7_ter():
    lesson(["ARGUMENTO é a razão que sustenta uma opinião. Um bom argumento vem com explicação ou exemplo: "
            "\"... porque ...\", \"por exemplo, ...\"."])
    text("Tema: \"Os alunos deveriam ter menos dever de casa?\"", 11, 4, COL["Escrita"])
    fields([("Argumento A FAVOR 1:", 1), ("Argumento A FAVOR 2:", 1), ("Argumento CONTRA 1:", 1), ("Argumento CONTRA 2:", 1),
            ("E você, o que pensa? Por quê?", 2)])
    return []


def t_w7_qua():
    lesson(["A REDAÇÃO ESCOLAR tem 3 partes:  INTRODUÇÃO (1 parágrafo): apresenta o tema e sua opinião.  "
            "DESENVOLVIMENTO (2 parágrafos): um argumento em cada, com exemplo.  CONCLUSÃO (1 parágrafo): retoma a "
            "opinião e fecha o texto.",
            "Tema: \"As férias escolares deveriam ser mais longas?\""])
    fields([("Minha opinião:", 1), ("Argumento 1 + exemplo:", 2), ("Argumento 2 + exemplo:", 2), ("Como vou concluir:", 1)])
    return []


def t_w7_qui():
    lesson(["Escreva o rascunho da redação \"As férias escolares deveriam ser mais longas?\" em 4 parágrafos "
            "(introdução, 2 de desenvolvimento e conclusão). Dê um título."])
    fill(12)
    return []


def t_w7_sex():
    lesson(["Revise o rascunho com a Lista de Verificação: cada parágrafo tem uma ideia? Usei conectivos? A conclusão "
            "retoma a opinião? Corrija e passe a limpo aqui."])
    fill(12)
    return []


def t_w8_seg():
    lesson(["REESCREVER é o segredo dos bons escritores. Escolha o texto das férias de que você mais gostou."])
    fields([("Qual texto escolhi (e de que dia):", 1), ("O que está bom nele:", 2), ("3 coisas que vou melhorar:", 3)])
    return []


def t_w8_ter():
    lesson(["Reescreva aqui o texto escolhido ontem, com as melhorias que você anotou."])
    fill(12)
    return []


def t_w8_qua():
    lesson(["Você vai escrever uma CARTA PARA SI MESMO, para abrir no fim do 7º ano. Lembra das partes da carta "
            "(local e data, vocativo, corpo, despedida, assinatura)? Planeje:"])
    fields([("Como estou hoje (gostos, amigos, o que mais faço):", 2), ("O que aprendi nestas férias:", 1),
            ("Minhas metas para o 7º ano:", 2), ("Um conselho para o meu \"eu\" do futuro:", 1)])
    return []


def t_w8_qui():
    lesson(["Escreva a carta para você mesmo. Depois, guarde num envelope fechado com a data para abrir: dezembro de 2027."])
    fill(12)
    return []


def t_w8_sex():
    lesson(["TEXTO LIVRE: escolha o gênero de que mais gostou (conto, relato, notícia, carta ou redação de opinião) e "
            "escreva sobre um tema à sua escolha. Mostre tudo o que aprendeu! " + CHECK])
    fill(12)
    return []


TXT = {(0, 2): ("O parágrafo", t_w1_qua), (0, 3): ("Planejar antes de escrever", t_w1_qui), (0, 4): ("Meu primeiro texto", t_w1_sex),
       (1, 0): ("Carta pessoal", t_w2_seg), (1, 1): ("Planejando a carta", t_w2_ter), (1, 2): ("Escrevendo a carta", t_w2_qua),
       (2, 0): ("Relato pessoal", t_w3_seg), (2, 1): ("Planejando o relato", t_w3_ter), (2, 2): ("Escrevendo o relato", t_w3_qua),
       (3, 0): ("As partes da narrativa", t_w4_seg), (3, 1): ("Criando personagens", t_w4_ter), (3, 2): ("Diálogo e travessão", t_w4_qua),
       (3, 3): ("Planejando o conto", t_w4_qui), (3, 4): ("Escrevendo o conto", t_w4_sex),
       (4, 0): ("Manchete e lide", t_w5_seg), (4, 1): ("Criando manchetes", t_w5_ter), (4, 2): ("Planejando a notícia", t_w5_qua),
       (4, 3): ("Rascunho da notícia", t_w5_qui), (4, 4): ("Revisar e passar a limpo", t_w5_sex),
       (5, 0): ("Descrever com os 5 sentidos", t_w6_seg), (5, 1): ("Conectivos", t_w6_ter), (5, 2): ("Evitando repetições", t_w6_qua),
       (5, 3): ("Planejando a descrição", t_w6_qui), (5, 4): ("Escrevendo a descrição", t_w6_sex),
       (6, 0): ("Fato ou opinião", t_w7_seg), (6, 1): ("Argumentos", t_w7_ter), (6, 2): ("A estrutura da redação", t_w7_qua),
       (6, 3): ("Rascunho da redação", t_w7_qui), (6, 4): ("Revisar e passar a limpo", t_w7_sex),
       (7, 0): ("Escolher um texto para melhorar", t_w8_seg), (7, 1): ("Reescrita", t_w8_ter), (7, 2): ("Carta para mim mesmo: plano", t_w8_qua),
       (7, 3): ("Carta para mim mesmo", t_w8_qui), (7, 4): ("Texto livre", t_w8_sex)}


def P_w7_qua():
    q(1, "Escreva um SINÔNIMO (mesmo sentido):", 0)
    grid_items(["bonito: ________", "rápido: ________", "começar: ________", "falar: ________", "alegre: ________", "medo: ________"], 3, 22, 11)
    q(2, "Escreva um ANTÔNIMO (sentido contrário):", 0)
    grid_items(["alto: ________", "cheio: ________", "entrar: ________", "antigo: ________", "aberto: ________", "claro: ________"], 3, 22, 11)
    q(3, "Por que sinônimos ajudam a escrever melhor? (Lembre da aula de repetições!)", 2)
    return ["1) ex.: belo/lindo; veloz/ligeiro; iniciar; dizer/conversar; feliz/contente; pavor/receio",
            "2) baixo; vazio; sair; novo/moderno; fechado; escuro"]


def P_w2_seg():
    q(1, "Separe as sílabas: Natal, presente, família, alegria, estrela.", 2)
    q(2, "Escreva o nome de 6 pessoas da sua família em ordem alfabética:", 2)
    q(3, "Escreva 5 palavras que rimam com NATAL (ex.: legal):", 1)
    return ["1) Na-tal; pre-sen-te; fa-mí-li-a; a-le-gri-a; es-tre-la"]


SUBJ[(1, 0)] = ("Português", "Português: sílabas e rimas", P_w2_seg)
SUBJ[(6, 2)] = ("Português", "Português: sinônimos e antônimos", P_w7_qua)

REDACAO = {0: "O que eu quero fazer nestas férias", 1: "O que eu mais gosto no Natal", 2: "Minhas metas para 2027",
           3: "Resumo do livro que estou lendo (até onde li)", 4: "Uma notícia inventada sobre a minha família (com título)",
           5: "O meu lugar preferido (em 3 parágrafos)", 6: "A história que planejei na quarta-feira",
           7: "Carta para mim mesmo, para abrir no fim do 7º ano"}
REDACAO_DAY = {0: 4, 1: 2, 2: 2, 3: 4, 4: 4, 5: 4, 6: 4, 7: 4}

DESAFIOS = [
    [("Qual é o próximo número? 2, 4, 8, 16, ___", "32"), ("E aqui? 1, 4, 9, 16, 25, ___", "36"),
     ("E aqui? 100, 90, 81, 73, ___", "66")],
    [("Ana é mais alta que Bia. Bia é mais alta que Carla. Quem é a mais baixa?", "Carla"),
     ("Pai e filho têm juntos 36 anos. O pai tem 30 anos a mais que o filho. Quantos anos tem cada um?", "filho 3, pai 33")],
    [("Numa corrida, você ultrapassa o 2º colocado. Em que posição você fica?", "2º lugar"),
     ("Quantos quadrados existem num tabuleiro de 2 × 2 casas? (cuidado: não são só 4)", "5")],
    [("Pense num número. Dobre. Some 10. Divida por 2. Tire o número que pensou. Qual é o resultado? Teste com 3 números.", "sempre 5"),
     ("Quadrado mágico: complete com 1, 3, 7 e 9 para que cada linha, coluna e diagonal some 15.  8 _ 6 / _ 5 _ / 4 _ 2", "8 1 6 / 3 5 7 / 4 9 2")],
    [("Um caracol está no fundo de um poço de 10 m. De dia sobe 3 m e à noite escorrega 2 m. Em quantos dias ele sai?", "8 dias"),
     ("Tenho 3 camisetas e 2 bermudas. De quantas formas diferentes posso me vestir?", "6")],
    [("Um relógio marca 3h. Qual é o ângulo entre os ponteiros? E às 6h?", "90°; 180°"),
     ("Quantos cubinhos formam um cubo de 3 × 3 × 3?", "27")],
    [("Coloque em ordem crescente: −3, 5, 0, −7, 2", "−7, −3, 0, 2, 5"),
     ("Hoje é sábado. Que dia da semana será daqui a 100 dias?", "segunda-feira (100 = 14 semanas + 2 dias)")],
    [("Monte uma expressão com quatro números 4 que dê 1. Ex.: (4 + 4) ÷ (4 + 4)", "ex.: 44 ÷ 44"),
     ("Agora monte expressões com quatro 4 que deem 2 e 3.", "ex.: 4÷4 + 4÷4 = 2; (4+4+4)÷4 = 3")],
]

WS_WORDS = [["tabuada", "soma", "divisão", "produto", "resto", "dobro", "metade", "célula", "tecido"],
            ["natal", "família", "presente", "estrela", "verão", "ceia", "alegria", "férias"],
            ["primo", "múltiplo", "divisor", "rotação", "translação", "ano", "meta", "sol"],
            ["fração", "metade", "terço", "quarto", "nilo", "faraó", "pirâmide", "verbo", "adjetivo"],
            ["decimal", "vírgula", "desconto", "caatinga", "cerrado", "pampa", "pantanal", "mistura"],
            ["ângulo", "área", "perímetro", "metro", "júpiter", "saturno", "atenas", "kitchen"],
            ["negativo", "saldo", "inteiro", "capim", "gavião", "planalto", "rio", "breakfast"],
            ["escola", "caderno", "revisão", "leitura", "amigos", "estudar", "sétimo", "sucesso"]]
WS_HOL = {dt.date(2026, 12, 24): ["natal", "presépio", "panetone", "família", "rena", "sino", "abraço", "paz"],
          dt.date(2026, 12, 25): ["presente", "estrela", "árvore", "ceia", "amor", "união", "festa", "neve"],
          dt.date(2026, 12, 31): ["réveillon", "fogos", "praia", "desejo", "branco", "uva", "brinde", "sonho"],
          dt.date(2027, 1, 1): ["janeiro", "meta", "novo", "ano", "começo", "plano", "sorte", "alegria"]}

# ------------------------------------------------------------- INTRO PAGES
c.setFillColor(SOFT); c.rect(0, 0, W, H, fill=1, stroke=0)
c.setFillColor(ACC); c.setFont("A", 42); c.drawCentredString(W / 2, H - 210, "Cartilha de Férias")
c.setFont("C", 26); c.setFillColor(INK); c.drawCentredString(W / 2, H - 270, "uma atividade para cada dia")
c.setFont("A", 13); c.setFillColor(GREY)
c.drawCentredString(W / 2, H - 305, "16 de dezembro de 2026 a 7 de fevereiro de 2027 · revisão do 6º ano e preparação para o 7º")
c.setFillColor(white); c.roundRect(M + 40, 190, W - 2 * M - 80, 160, 14, fill=1, stroke=0)
c.setFillColor(INK); c.setFont("A", 16)
c.drawString(M + 70, 305, "Nome: _____________________________________")
c.drawString(M + 70, 260, "Escola: ____________________________________")
c.drawString(M + 70, 215, "Vou para o: _______ ano")
foot()

header("Como usar esta cartilha")
for k, v in [("Uma folha por dia.", "De segunda a sexta, cada dia ocupa uma folha (imprima frente e verso). Sábado, domingo e feriados: uma página só."),
             ("Segunda a sexta (cerca de 1h30):", "Frente: Leitura (20 min) e Matemática (30 min). Verso: Matéria do dia (20 min) e Produção de texto (20 min)."),
             ("Sábado:", "Revisão dos erros da semana + desafio de lógica (40 min)."),
             ("Domingo:", "Leitura + caça-palavras com as palavras da semana (20 min)."),
             ("Feriados (24, 25 e 31/12 e 1º/01):", "Página leve: leitura + passatempo. Aproveite a família!"),
             ("Produção de texto:", "Todo dia tem uma etapa: aprender, planejar, escrever, revisar. A cada semana ele escreve um texto completo (veja a página 3)."),
             ("Caligrafia:", "Fica no Caderno de Caligrafia e Ortografia (outro PDF): uma folha por dia, 10 minutos."),
             ("Gabarito:", "Fica no fim da cartilha. Um adulto pode destacar essas páginas antes de entregar."),
             ("Faltou um dia?", "Não precisa fazer dois no dia seguinte: siga com a página do dia. Constância vale mais que pressa."),
             ("Contas:", "Use o espaço da página ou uma folha de rascunho. Calculadora só para conferir no final."),
             ("Pesquisa:", "Para Ciências, História e Geografia, vale consultar o livro didático, a internet ou um adulto."),
             ("Visto do adulto:", "No rodapé de cada página. Combine um prêmio para cada semana completa.")]:
    text(k, 12, 0, ACC); text(v, 11, 14); y -= 4
y -= 6
section("Leitura", "Os livros destas férias", 80)
text("A lista de livros sugeridos está na página seguinte. A meta é ler de 2 a 4 livros até fevereiro, cerca de "
     "15 a 20 páginas por dia. Ele escolhe; se não gostar de um livro, troca sem culpa.", 11, 4)
foot()


# ---------------- GUIA DE REDAÇÃO (página 3)
header("Guia de redação: como escrever um bom texto", "Volte a esta página sempre que for escrever")
section("Escrita", "Os 5 passos de todo texto", 120)
for k, v in [("1. Entender o tema.", "Leia a proposta duas vezes. Sobre o que é? Que tipo de texto: carta, conto, notícia, opinião?"),
             ("2. Planejar.", "Chuva de ideias, escolha das melhores e a ordem em que vão aparecer."),
             ("3. Escrever o rascunho.", "Sem medo de errar: o rascunho é para isso. Divida em parágrafos."),
             ("4. Revisar.", "Use a Lista de Verificação abaixo. Leia em voz alta: o ouvido percebe o que o olho não vê."),
             ("5. Passar a limpo.", "Letra caprichada, margens, título no centro e recuo no começo de cada parágrafo.")]:
    text(k, 11, 6, COL["Escrita"]); text(v, 10.3, 20)
section("Escrita", "A estrutura: início, meio e fim", 80)
text("Introdução (início): apresenta o assunto.  Desenvolvimento (meio): detalhes, fatos, argumentos, um em cada parágrafo.  "
     "Conclusão (fim): fecha a ideia, sem trazer assunto novo.", 10.5, 6)
section("Escrita", "Lista de Verificação (marque cada item ao revisar)", 200)
for item in ["Meu texto tem título e responde ao que foi pedido?", "Tem início, meio e fim?",
             "Separei em parágrafos, com recuo, e cada parágrafo fala de uma ideia?",
             "Usei conectivos (e, mas, porque, além disso, por isso, então...)?",
             "Evitei repetir as mesmas palavras?", "Toda frase começa com letra maiúscula e termina com pontuação?",
             "Conferi a ortografia das palavras em dúvida (dicionário ou caderno de ortografia)?",
             "Li o texto em voz alta e ele faz sentido?", "A letra está legível e caprichada?"]:
    text("□  " + item, 10.8, 10)
section("Escrita", "O plano das 8 semanas", 150)
for k, v in [("Semana 1", "O parágrafo e o planejamento · texto: O que eu quero fazer nestas férias"),
             ("Semana 2", "Carta pessoal · texto: carta de Natal"), ("Semana 3", "Relato pessoal · texto: O melhor dia de 2026"),
             ("Semana 4", "Narrativa: partes, personagens e diálogo · texto: um conto"),
             ("Semana 5", "Notícia: manchete e lide · texto: uma notícia"),
             ("Semana 6", "Descrição, conectivos e repetições · texto: O meu lugar preferido"),
             ("Semana 7", "Redação de opinião: fato, argumento, estrutura · texto: As férias deveriam ser mais longas?"),
             ("Semana 8", "Reescrita e carta para si mesmo · texto livre")]:
    ensure(14); c.setFillColor(COL["Escrita"]); c.setFont("A", 10.3); c.drawString(M + 6, y - 10, k)
    c.setFillColor(INK); c.drawString(M + 70, y - 10, v); y -= 14.5
foot()

BOOKS = [
    ("Aventura e mistério", [
        ("O Gênio do Crime", "João Carlos Marinho", "Uma turma de amigos investiga uma fábrica de figurinhas falsas. Clássico brasileiro, divertido e rápido."),
        ("A Droga da Obediência", "Pedro Bandeira", "Os Karas, um grupo secreto de estudantes, enfrentam um plano assustador. Suspense do começo ao fim."),
        ("O Escaravelho do Diabo", "Lúcia Machado de Almeida", "Mistério policial da Série Vaga-Lume: pessoas ruivas recebem besouros antes de crimes."),
        ("A Ilha Perdida", "Maria José Dupré", "Dois irmãos ficam presos numa ilha no rio. Aventura curta, ótima para começar."),
        ("Buracos", "Louis Sachar", "Stanley vai para um acampamento onde os meninos cavam buracos o dia todo. Por quê?")]),
    ("Fantasia", [
        ("Percy Jackson e o Ladrão de Raios", "Rick Riordan", "Um garoto descobre que é filho de um deus grego. Ajuda até em História (Grécia Antiga)!"),
        ("Harry Potter e a Pedra Filosofal", "J. K. Rowling", "O primeiro ano de Harry em Hogwarts. Ideal para quem quer uma série longa."),
        ("O Leão, a Feiticeira e o Guarda-Roupa", "C. S. Lewis", "Quatro irmãos entram em Nárnia por um guarda-roupa. Curto e clássico."),
        ("Coraline", "Neil Gaiman", "Uma menina encontra uma porta para outra casa, quase igual à dela. Levemente assustador.")]),
    ("Vida real e emoção", [
        ("Extraordinário", "R. J. Palacio", "Auggie, um menino com diferença facial, vai à escola pela primeira vez. Sobre amizade e respeito."),
        ("Meu Pé de Laranja Lima", "José Mauro de Vasconcelos", "Zezé, um menino levado e sonhador. Clássico brasileiro emocionante."),
        ("Ponte para Terabítia", "Katherine Paterson", "Dois amigos criam um reino imaginário na floresta. Bonito e marcante."),
        ("O Menino do Dedo Verde", "Maurice Druon", "Tistu faz flores nascerem onde toca. Curto, para ler em família.")]),
    ("Humor e quadrinhos (para os dias de preguiça)", [
        ("Diário de um Banana", "Jeff Kinney", "As desventuras de Greg na escola, com desenhos. Ótimo para quem ainda não gosta de ler."),
        ("Turma da Mônica Jovem", "Mauricio de Sousa", "Mangá brasileiro com a turma adolescente."),
        ("Laços (Graphic MSP)", "Vitor e Lu Cafaggi", "A turma do Cebolinha sai à procura do Floquinho. Quadrinho lindo.")]),
]
header("Livros para ler nas férias", "Marque o que ele escolher. Biblioteca pública, sebo e troca com amigos ajudam a economizar.")
for cat, bl in BOOKS:
    section("Leitura", cat, 60)
    for t, a, d in bl:
        ensure(34)
        c.setStrokeColor(GREY); c.rect(M + 6, y - 12, 10, 10, fill=0, stroke=1)
        c.setFillColor(INK); c.setFont("A", 11.5); c.drawString(M + 24, y - 11, t)
        tw = pdfmetrics.stringWidth(t, "A", 11.5)
        c.setFillColor(GREY); c.setFont("A", 10); c.drawString(M + 30 + tw, y - 11, "· " + a)
        y -= 15
        text(d, 9.8, 24, INK, 12.5)
        y -= 3
foot()

header("Ficha de leitura", "Preencha ao terminar cada livro (imprima uma cópia para cada livro)")
for k, n in [("Título:", 1), ("Autor:", 1), ("Comecei em: ___/___   Terminei em: ___/___   Número de páginas: ____", 0),
             ("Personagens principais:", 2), ("Do que trata o livro (resumo em poucas linhas):", 5),
             ("A parte de que eu mais gostei:", 3), ("Eu recomendaria para um amigo? Por quê?", 2)]:
    text(k, 11.5, 0, COL["Leitura"]); lines(n, 6, 22) if n else None; y -= 4
c.setFillColor(INK); c.setFont("A", 11.5); c.drawString(M, y - 14, "Minha nota para o livro:    ☆ ☆ ☆ ☆ ☆")
y -= 30
box_draw(170, "Desenhe a capa que você faria para este livro:")
foot()

# ------------------------------------------------------------- DAILY PAGES
EVAL[0] = True
day_n = 0
fr_i = 0
d = dt.date(2026, 12, 16)
END = dt.date(2027, 2, 7)
while d <= END:
    wk = (d - START).days // 7; wd = d.weekday(); day_n += 1
    r = random.Random(d.toordinal())
    label = f"Dia {day_n} · {DIAS_PT[wd]}, {d.strftime('%d/%m')}"
    answers = []
    if d in LIGHT:
        cur_title[0] = label
        header(label + f" · {LIGHT[d]}", "Dia de festa: página leve. Aproveite a família!", HexColor("#b9770e"))
        reading_block()
        section("Passatempo", "Caça-palavras", 340)
        wordsearch(WS_HOL[d], d.toordinal())
        section("Escrita", "Escrita", 120)
        if d.month == 12 and d.day in (24, 25):
            text("Escreva o que você mais gostou deste Natal ou faça um desenho dele:", 10.5, 4)
        else:
            text("Escreva 3 desejos para 2027 (um para você, um para a família e um para o mundo):", 10.5, 4)
        lines(5)
        closing()
        foot(); d += dt.timedelta(1); continue

    if wd < 5:
        mlabel, mfn = MAT[(wk, wd)]
        subj, slabel, sfn = SUBJ[(wk, wd)]
        cur_title[0] = label
        header(label, f"Semana {wk + 1}: {WEEKS[wk]}")
        reading_block()
        section("Matemática", "Matemática: " + mlabel, 80)
        res = special_math(mfn, r) if isinstance(mfn, str) else mfn(r)
        if res: answers.append("Matemática: " + " | ".join(res))
        if y - BOTTOM > 70:
            box_draw(y - BOTTOM - 14, "Espaço para cálculos e rascunho")
        foot()
        header(label + " · verso", f"Semana {wk + 1}: {WEEKS[wk]}")
        section(subj, slabel, 80)
        res = sfn(r) if subj == "Inglês" else sfn()
        if res: answers.append(subj + ": " + " | ".join(res))
        tl, tfn = TXT[(wk, wd)]
        section("Escrita", "Produção de texto (20 min): " + tl, 160)
        res = tfn()
        if res: answers.append(" | ".join(res))
        closing()
        foot()
    elif wd == 5:
        cur_title[0] = label
        header(label, f"Semana {wk + 1}: {WEEKS[wk]} · dia de revisão")
        reading_block()
        section("Revisão", "Revisão: refaça 3 exercícios que você errou nesta semana", 200)
        for k in range(3):
            text(f"Exercício {k + 1} (dia ____):", 10.5, 4); lines(3, 12, 20)
        q(4, "Releia o texto que você escreveu nesta semana com a Lista de Verificação (página 3). O que você corrigiu?", 2)
        section("Desafio", "Desafio de lógica", 120)
        for k, (qq, aa) in enumerate(DESAFIOS[wk]):
            q(k + 1, qq, 2); answers.append(f"Desafio {k + 1}: {aa}")
        closing()
        foot()
    else:
        cur_title[0] = label
        header(label, f"Fim da semana {wk + 1}: domingo é dia de leitura e passatempo")
        reading_block()
        q(1, "Escreva para alguém da família um resumo do que você leu nesta semana. Depois, leia em voz alta!", 4)
        section("Passatempo", "Caça-palavras da semana", 340)
        wordsearch(WS_WORDS[wk], d.toordinal())
        closing()
        foot()
    if answers: GAB.append((label, answers))
    d += dt.timedelta(1)

# ------------------------------------------------------------- GABARITO
EVAL[0] = False
cur_title[0] = "Gabarito"
header("Gabarito", "Para o adulto conferir junto com ele. Respostas abertas não estão aqui.", HexColor("#7f8c8d"))
for lab, ans in GAB:
    ensure(30)
    text(lab, 10.5, 0, ACC, 13)
    for a in ans:
        text(a, 8.8, 10, INK, 11)
    y -= 3
foot()
c.save()
print("pages", pg[0], "days", day_n)
