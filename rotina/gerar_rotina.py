import sys, datetime as dt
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
INK = HexColor("#222222"); GREY = HexColor("#777777"); ACC = HexColor("#2f6db0")
SOFT = HexColor("#eaf1fa"); WARM = HexColor("#fff4e0"); LINEC = HexColor("#b9cbe0")
COLS = {"Leitura": HexColor("#6a4fb3"), "Escrita": HexColor("#2f7d5b"),
        "Matemática": HexColor("#c0392b"), "Matéria do dia": HexColor("#d68910")}

c = canvas.Canvas(sys.argv[1], pagesize=A4)
c.setTitle("Rotina de Estudos de Férias"); c.setAuthor("Rotina de Estudos")
pg = [0]


def foot():
    pg[0] += 1
    c.setFont("A", 8.5); c.setFillColor(GREY)
    c.drawRightString(W - M, 20, f"Rotina de Estudos de Férias · dez/2026 a fev/2027 · página {pg[0]}")
    c.showPage()


def header(t, sub=None, col=ACC):
    c.setFillColor(SOFT); c.roundRect(M - 6, H - 80, W - 2 * M + 12, 52, 10, fill=1, stroke=0)
    c.setFillColor(col); c.setFont("A", 21); c.drawString(M + 6, H - 55, t)
    if sub:
        c.setFillColor(INK); c.setFont("A", 10.5); c.drawString(M + 6, H - 71, sub)
    return H - 100


def para(x, y, lines, size=10.5, lead=14, col=INK, font="A"):
    c.setFont(font, size); c.setFillColor(col)
    for ln in lines:
        c.drawString(x, y, ln); y -= lead
    return y


def wrap(s, size, width, font="A"):
    out, cur = [], ""
    for w in s.split():
        t = (cur + " " + w).strip()
        if pdfmetrics.stringWidth(t, font, size) > width:
            out.append(cur); cur = w
        else:
            cur = t
    if cur: out.append(cur)
    return out


def box(x, y, w, h, fill, title=None, tcol=ACC):
    c.setFillColor(fill); c.roundRect(x, y - h, w, h, 8, fill=1, stroke=0)
    if title:
        c.setFillColor(tcol); c.setFont("A", 12); c.drawString(x + 10, y - 17, title)


def checkbox(x, y, s=11):
    c.setStrokeColor(GREY); c.setLineWidth(0.8); c.rect(x, y, s, s, fill=0, stroke=1)


# ======================================================= PÁGINA 1: VISÃO GERAL
c.setFillColor(ACC); c.setFont("A", 30); c.drawString(M, H - 70, "Rotina de Estudos de Férias")
c.setFont("C", 20); c.setFillColor(INK); c.drawString(M, H - 108, "de ____________________")
c.setFont("A", 11.5); c.setFillColor(GREY)
c.drawString(M, H - 132, "15 de dezembro de 2026 a 7 de fevereiro de 2027  ·  revisão do 6º ano e preparação para o 7º ano")

y = H - 160
box(M, y, W - 2 * M, 168, SOFT, "O estudo de cada dia (segunda a sexta) · cerca de 1h30")
rows = [("Leitura", "20 min", "Livro à escolha dele (lista na última página). Anotar as páginas lidas."),
        ("Escrita", "15 min", "Caligrafia: copiar com capricho um parágrafo do livro do dia, em letra"),
        ("", "", "cursiva. Às sextas: um texto curto dele mesmo (tema na folha da semana)."),
        ("Matemática", "30 min", "Tema da semana: 1 vídeo curto + exercícios (Khan Academy ou caderno)."),
        ("Matéria do dia", "20 min", "Seg e Qua: Português · Ter: Ciências · Qui: História/Geografia · Sex: Inglês"),
        ("", "", "Intervalo de 5 min entre os blocos (beber água, levantar, sem celular).")]
yy = y - 38
for k, t, d in rows:
    if k:
        c.setFillColor(COLS[k]); c.circle(M + 16, yy + 3.5, 4, fill=1, stroke=0)
        c.setFont("A", 11.5); c.drawString(M + 26, yy, k)
        c.setFillColor(INK); c.setFont("A", 10.5); c.drawString(M + 128, yy, t)
    c.setFillColor(INK); c.setFont("A", 10.5); c.drawString(M + 180, yy, d)
    yy -= 19
y -= 180

half = (W - 2 * M - 12) / 2
box(M, y, half, 142, WARM, "Fim de semana", HexColor("#b9770e"))
para(M + 10, y - 38, ["Sábado (40 min):", "  · 25 min de leitura", "  · 15 min: revisar os erros da semana", "",
                      "Domingo (20 min):", "  · só leitura, de preferência em voz alta"], 10.5, 14.5)
box(M + half + 12, y, half, 142, WARM, "Feriados (dias mais leves)", HexColor("#b9770e"))
para(M + half + 22, y - 38, ["24 e 25/12 e 31/12 e 01/01:", "  · 15 min de leitura livre", "  · e mais nada!", "",
                             "Férias também são para descansar:", "  dia leve não é dia perdido."], 10.5, 14.5)
y -= 156

box(M, y, W - 2 * M, 250, SOFT, "O mapa das 8 semanas")
weeks_short = [
    ("1", "15–20/12", "Números naturais, as 4 operações e tabuada", "Ortografia: s, ss, ç, z, x, ch"),
    ("2", "21–27/12", "Semana leve (Natal): tabuada e cálculo mental", "Leitura e cartas de Natal"),
    ("3", "28/12–03/01", "Semana leve (Ano Novo): múltiplos e divisores", "Metas para o ano (texto)"),
    ("4", "04–10/01", "Frações: equivalência e operações", "Substantivo, adjetivo e verbo"),
    ("5", "11–17/01", "Números decimais e porcentagem", "Interpretação de texto"),
    ("6", "18–24/01", "Geometria: ângulos, perímetro e área", "Pontuação e parágrafos"),
    ("7", "25–31/01", "Prévia do 7º ano: números negativos", "Produção de texto (narrativa)"),
    ("8", "01–07/02", "Revisão geral + organização para a escola", "Revisão: acentuação"),
]
yy = y - 40
c.setFont("A", 9.5); c.setFillColor(GREY)
c.drawString(M + 12, yy, "SEMANA"); c.drawString(M + 70, yy, "DATAS"); c.drawString(M + 150, yy, "MATEMÁTICA")
c.drawString(M + 370, yy, "PORTUGUÊS")
yy -= 6
for n, d, mt, pt in weeks_short:
    yy -= 24
    c.setStrokeColor(LINEC); c.setLineWidth(0.5); c.line(M + 10, yy + 17, W - M - 10, yy + 17)
    c.setFillColor(ACC); c.setFont("A", 13); c.drawString(M + 22, yy, n)
    c.setFillColor(INK); c.setFont("A", 10); c.drawString(M + 70, yy, d)
    c.drawString(M + 150, yy, mt); c.drawString(M + 370, yy, pt)
y -= 262
c.setFont("A", 9.5); c.setFillColor(GREY)
c.drawString(M, y, "Se a escola voltar em outra data, é só parar ou continuar com a semana 8 até a volta às aulas.")
foot()

# ======================================================= PÁGINA 2: COMBINADOS + GUIA
y = header("Combinados e dicas", "Leiam juntos no primeiro dia. Ele assina embaixo: o compromisso é dele também.")
y -= 6
box(M, y, W - 2 * M, 226, WARM, "Nossos combinados", HexColor("#b9770e"))
rules = ["1. O estudo é de manhã, logo depois do café (sugestão: 9h às 10h30). Assim o dia fica livre.",
         "2. Celular, videogame e TV só depois do estudo feito. O celular fica em outro cômodo na hora de estudar.",
         "3. Estudar à mesa, com o material separado: caderno, lápis, borracha, régua e o livro de leitura.",
         "4. No fim, ele marca o quadro da semana e um adulto dá o visto (2 minutos à noite).",
         "5. Semana completa = prêmio combinado antes (passeio, escolher o filme, uma pizza, um tempo extra",
         "    de jogo no fim de semana...).",
         "6. Dia perdido não se \"paga\" em dobro: só retomar no dia seguinte. Constância vale mais que volume.",
         "7. Errar faz parte. No sábado, revisar os erros da semana é o exercício mais importante."]
para(M + 12, y - 40, rules, 10.5, 21)
y -= 240

box(M, y, W - 2 * M, 270, SOFT, "Para os pais: como acompanhar sem brigar")
tips = [
    ("Primeira semana com você por perto.", "Depois, ele faz sozinho e você só confere à noite. A ideia é ganhar autonomia."),
    ("Matemática pela Khan Academy (grátis, em português).", "Pesquise o tema da semana dentro do site; os conteúdos seguem"),
    ("", "a BNCC, o currículo das escolas. Sem internet: exercícios do livro didático do ano que passou."),
    ("Caligrafia aos 12 anos.", "As páginas de traçado da cartilha anterior são para crianças menores. Para ele, valem"),
    ("", "as partes 3 a 5 (cursiva, palavras e frases) e a pauta livre para as cópias diárias."),
    ("Pergunte, não corrija.", "\"Me explica como você fez essa conta?\" ensina mais que apontar o erro. Ao explicar,"),
    ("", "ele mesmo costuma achar onde errou."),
    ("Leitura é escolha dele.", "Quadrinho, mangá e livro de série também valem. O objetivo é criar o hábito."),
    ("Inglês.", "Duolingo (15 min), ou música e série com legenda em inglês, com 5 palavras novas anotadas."),
]
yy = y - 40
for k, v in tips:
    if k:
        yy -= 6; c.setFillColor(ACC); c.setFont("A", 10.5); c.drawString(M + 12, yy, "• " + k); yy -= 14
    c.setFillColor(INK); c.setFont("A", 10); c.drawString(M + 22, yy, v); yy -= 14
y -= 284
c.setFillColor(INK); c.setFont("A", 11.5)
c.drawString(M, y - 10, "Assinatura do estudante: _________________________     Responsável: _________________________")
foot()

# ======================================================= PÁGINAS SEMANAIS
DIAS = ["Seg", "Ter", "Qua", "Qui", "Sex", "Sáb", "Dom"]
MATERIA = ["Português", "Ciências", "Português", "História/Geo", "Inglês"]
LIGHT = {dt.date(2026, 12, 24), dt.date(2026, 12, 25), dt.date(2026, 12, 31), dt.date(2027, 1, 1)}

weeks = [
    dict(t="Números naturais e tabuada", start=dt.date(2026, 12, 14),
         mat=["Seg: as 4 operações com números grandes (armar e conferir)", "Ter: tabuada do 6 ao 9 (escrever e falar em voz alta)",
              "Qua: expressões numéricas: ordem das operações e parênteses", "Qui: problemas com as 4 operações (ler 2 vezes antes)",
              "Sex: potência e raiz quadrada simples"],
         por=["Seg: palavras com s, ss, ç: separar em 3 colunas (15 de cada)", "Qua: palavras com x e ch: ditado de 20 palavras (um adulto dita)"],
         outras=["Ter, Ciências: o corpo humano: células e níveis de organização", "Qui, Geografia: localizar o Brasil no mapa-múndi, estados e capitais do Sudeste",
                 "Sex, Inglês: cumprimentos e apresentação pessoal (escrever 5 frases sobre si)"],
         escrita="Sexta: \"O que eu quero fazer nestas férias\" (10 linhas)."),
    dict(t="Natal (semana leve)", start=dt.date(2026, 12, 21),
         mat=["Seg: tabuada completa (cronometrar e tentar melhorar o tempo)", "Ter: cálculo mental: somar e subtrair de cabeça (20 contas)",
              "Qua: jogo de dominó, baralho ou uno com a família, contando os pontos", "Qui e Sex: feriado, só leitura"],
         por=["Seg: escrever uma carta ou cartão de Natal para alguém da família"],
         outras=["Ter, Ciências: por que é verão no Brasil e inverno no hemisfério norte?"],
         escrita="Quarta: \"O que eu mais gosto no Natal\" (8 linhas)."),
    dict(t="Ano Novo (semana leve)", start=dt.date(2026, 12, 28),
         mat=["Seg: múltiplos de um número (listar os 10 primeiros do 3 ao 9)", "Ter: divisores e critérios de divisibilidade por 2, 3, 5 e 10",
              "Qua: números primos (fazer o Crivo de Eratóstenes até 100)", "Qui e Sex: feriado, só leitura"],
         por=["Seg: revisar as palavras que errou no ditado da semana 1"],
         outras=["Ter, Ciências: o calendário e os movimentos da Terra (rotação e translação)"],
         escrita="Quarta: \"Minhas metas para 2027\" (5 metas, explicando cada uma)."),
    dict(t="Frações", start=dt.date(2027, 1, 4),
         mat=["Seg: o que é fração: desenhar pizzas e barras (1/2, 1/3, 3/4...)", "Ter: frações equivalentes e simplificação",
              "Qua: comparar frações (qual é maior?)", "Qui: somar e subtrair frações (mesmo denominador e denominadores diferentes)",
              "Sex: fração de uma quantidade (ex.: 2/5 de 30) e problemas"],
         por=["Seg: substantivos (próprio, comum, coletivo): achar 15 no livro de leitura", "Qua: adjetivos e verbos: grifar numa página do livro"],
         outras=["Ter, Ciências: estados físicos da água e o ciclo da água (fazer um desenho)", "Qui, História: as primeiras civilizações (Egito e Mesopotâmia)",
                 "Sex, Inglês: números de 1 a 100 e os dias da semana"],
         escrita="Sexta: resumo do livro lido até agora (10 linhas)."),
    dict(t="Números decimais e porcentagem", start=dt.date(2027, 1, 11),
         mat=["Seg: decimais: décimos, centésimos e a relação com o dinheiro", "Ter: somar e subtrair decimais (simular compras no mercado)",
              "Qua: multiplicar e dividir decimais por 10, 100 e 1000", "Qui: porcentagem: 10%, 25%, 50% (descontos de loja)",
              "Sex: problemas com dinheiro e porcentagem"],
         por=["Seg: interpretação: ler uma notícia curta e responder 5 perguntas", "Qua: interpretação: ler uma tirinha e explicar o humor dela"],
         outras=["Ter, Ciências: misturas e separação de misturas (experimento: água e sal)", "Qui, Geografia: tipos de clima e vegetação do Brasil",
                 "Sex, Inglês: comida e bebida (vocabulário com 15 palavras)"],
         escrita="Sexta: uma notícia inventada sobre algo da família (título + 8 linhas)."),
    dict(t="Geometria e medidas", start=dt.date(2027, 1, 18),
         mat=["Seg: ângulos: reto, agudo e obtuso (achar exemplos em casa)", "Ter: polígonos: triângulos e quadriláteros (nomes e lados)",
              "Qua: perímetro: medir a mesa, a porta e o quarto com a fita métrica", "Qui: área de quadrado e retângulo (área do quarto em m²)",
              "Sex: unidades de medida: km, m, cm, kg, g, L, mL"],
         por=["Seg: pontuação: vírgula, ponto final, interrogação e exclamação", "Qua: parágrafos: reescrever um texto corrido separando os parágrafos"],
         outras=["Ter, Ciências: o Sistema Solar (fazer uma tabela com os planetas)", "Qui, História: Grécia Antiga e a origem da democracia",
                 "Sex, Inglês: a casa e os cômodos (desenhar a planta da casa em inglês)"],
         escrita="Sexta: descrever o lugar preferido dele, com 3 parágrafos."),
    dict(t="Prévia do 7º ano: números negativos", start=dt.date(2027, 1, 25),
         mat=["Seg: números negativos no dia a dia: temperatura, saldo, andares", "Ter: a reta numérica: ordenar números positivos e negativos",
              "Qua: somar e subtrair números inteiros (regras de sinais)", "Qui: problemas com saldo bancário e temperatura",
              "Sex: desafio: 10 questões da OBMEP nível 1 (Portal da OBMEP)"],
         por=["Seg: narrativa: personagens, tempo, espaço e conflito no livro que está lendo", "Qua: planejar uma história: início, conflito e final"],
         outras=["Ter, Ciências: cadeia alimentar (montar uma com 5 seres vivos)", "Qui, Geografia: o relevo e a hidrografia do estado onde vocês moram",
                 "Sex, Inglês: verbos do dia a dia (rotina em 6 frases: I wake up...)"],
         escrita="Sexta: escrever a história planejada na quarta (até 20 linhas)."),
    dict(t="Revisão geral e volta às aulas", start=dt.date(2027, 2, 1),
         mat=["Seg: refazer os erros das semanas 1 e 4 (operações e frações)", "Ter: refazer os erros das semanas 5 e 6 (decimais e geometria)",
              "Qua: \"prova\" de revisão: 15 questões escolhidas por um adulto", "Qui: corrigir a prova juntos",
              "Sex: organizar o material escolar e o horário de estudo para as aulas"],
         por=["Seg: acentuação: oxítonas, paroxítonas e proparoxítonas", "Qua: ditado final, comparando com o ditado da semana 1"],
         outras=["Ter, Ciências: revisar os resumos feitos nas férias", "Qui: revisar os mapas e resumos de História e Geografia",
                 "Sex, Inglês: apresentação pessoal de novo; comparar com a semana 1"],
         escrita="Sexta: carta para ele mesmo abrir no fim do 7º ano."),
]


def fmt(d): return d.strftime("%d/%m")


for i, wk in enumerate(weeks):
    days = [wk["start"] + dt.timedelta(k) for k in range(7)]
    if i == 0: days[0] = None  # começa na terça 15/12? -> manter seg 14 vazio
    first = wk["start"] if i else dt.date(2026, 12, 15)
    y = header(f"Semana {i + 1}: {wk['t']}", f"{fmt(first)} a {fmt(wk['start'] + dt.timedelta(6))}  ·  marque cada bloco quando terminar")

    # tasks
    def section(y, title, col, items, w=W - 2 * M):
        c.setFillColor(col); c.setFont("A", 12); c.drawString(M, y, title); y -= 15
        for it in items:
            for j, ln in enumerate(wrap(it, 10, w - 20)):
                c.setFillColor(INK); c.setFont("A", 10)
                c.drawString(M + (10 if j == 0 else 20), y, ("• " if j == 0 else "") + ln); y -= 13
        return y - 6

    y = section(y, "Matemática (30 min)", COLS["Matemática"], wk["mat"])
    y = section(y, "Matéria do dia (20 min)", COLS["Matéria do dia"], wk["por"] + wk["outras"])
    y = section(y, "Escrita (15 min)", COLS["Escrita"],
                ["Seg a Qui: copiar um parágrafo do livro em letra cursiva, com capricho.", wk["escrita"]])

    # checklist grid
    y -= 4
    cols = ["Leitura", "Escrita", "Matemática", "Matéria do dia"]
    x0 = M; dayw = 88; cw = 62; pagw = 60
    xs = [x0 + dayw + k * cw for k in range(4)]
    xpag = xs[-1] + cw; xvis = xpag + pagw
    rh = 36
    c.setFillColor(SOFT); c.rect(M, y - 22, W - 2 * M, 22, fill=1, stroke=0)
    c.setFont("A", 9.5); c.setFillColor(INK)
    c.drawString(x0 + 6, y - 15, "Dia")
    for k, nm in enumerate(cols):
        c.setFillColor(COLS[nm]); c.drawCentredString(xs[k] + cw / 2, y - 15, nm if nm != "Matéria do dia" else "Matéria")
    c.setFillColor(INK); c.drawCentredString(xpag + pagw / 2, y - 15, "Págs. lidas")
    c.drawCentredString((xvis + W - M) / 2, y - 15, "Visto do adulto")
    y -= 22
    for k in range(7):
        d = wk["start"] + dt.timedelta(k)
        yy = y - rh
        c.setStrokeColor(LINEC); c.setLineWidth(0.5); c.line(M, yy, W - M, yy)
        c.setFillColor(INK); c.setFont("A", 10.5)
        label = f"{DIAS[k]} {fmt(d)}"
        if i == 0 and k == 0:
            c.setFillColor(GREY); c.drawString(x0 + 6, yy + 13, label + "  (começa amanhã)"); y = yy; continue
        c.drawString(x0 + 6, yy + 13, label)
        if d > dt.date(2027, 2, 7):
            y = yy; continue
        if d in LIGHT:
            c.setFillColor(HexColor("#b9770e")); c.setFont("A", 10)
            c.drawString(xs[0] + 6, yy + 13, "Feriado: só 15 min de leitura")
            checkbox(xs[0] + cw / 2 - 5.5 + 150, yy + 11)
        elif k == 5:
            c.setFillColor(GREY); c.setFont("A", 9.5)
            checkbox(xs[0] + cw / 2 - 5.5, yy + 11)
            c.drawString(xs[1] + 6, yy + 13, "+ revisar os erros da semana")
            checkbox(xs[3] + 14, yy + 11)
        elif k == 6:
            checkbox(xs[0] + cw / 2 - 5.5, yy + 11)
            c.setFillColor(GREY); c.setFont("A", 9.5); c.drawString(xs[1] + 6, yy + 13, "Domingo: só leitura")
        else:
            for kk in range(4):
                checkbox(xs[kk] + cw / 2 - 5.5, yy + 11)
            c.setFont("A", 7.5); c.setFillColor(GREY)
            c.drawCentredString(xs[3] + cw / 2, yy + 3, MATERIA[k])
        c.setStrokeColor(LINEC); c.line(xpag + 8, yy + 10, xpag + pagw - 8, yy + 10)
        c.line(xvis + 8, yy + 10, W - M - 8, yy + 10)
        y = yy
    y -= 22
    c.setFillColor(INK); c.setFont("A", 10.5)
    c.drawString(M, y, "Semana completa?  (  ) Sim   (  ) Quase   ·   Prêmio: ______________________")
    y -= 20
    c.drawString(M, y, "O que foi mais difícil: _____________________________________________________________")
    foot()

# ======================================================= LEITURA + RECURSOS
y = header("Sugestões de leitura e onde estudar", "Ele escolhe o livro. Um livro largado no meio não é problema: troca e segue.")
books = [("O Gênio do Crime", "João Carlos Marinho", "mistério e aventura, bem brasileiro"),
         ("A Droga da Obediência", "Pedro Bandeira", "Os Karas: suspense que prende do início ao fim"),
         ("Extraordinário", "R. J. Palacio", "amizade e respeito na escola"),
         ("Percy Jackson e o Ladrão de Raios", "Rick Riordan", "mitologia grega + aventura (ajuda em História!)"),
         ("Harry Potter e a Pedra Filosofal", "J. K. Rowling", "para quem gosta de séries longas"),
         ("Diário de um Banana", "Jeff Kinney", "humor; bom para quem ainda não gosta de ler"),
         ("O Pequeno Príncipe", "Antoine de Saint-Exupéry", "curto, para ler e conversar em família"),
         ("Meu Pé de Laranja Lima", "José Mauro de Vasconcelos", "clássico brasileiro emocionante"),
         ("Turma da Mônica Jovem / quadrinhos", "Mauricio de Sousa", "valem nos dias de preguiça")]
yy = y - 6
for t, a, d in books:
    checkbox(M, yy - 2)
    c.setFillColor(INK); c.setFont("A", 11.5); c.drawString(M + 20, yy, t)
    c.setFont("A", 10); c.setFillColor(GREY); c.drawString(M + 250, yy, a)
    c.drawString(M + 20, yy - 13, d)
    yy -= 32
y = yy - 6
box(M, y, W - 2 * M, 158, SOFT, "Onde estudar (gratuito)")
res = ["• Khan Academy (pt.khanacademy.org): vídeos e exercícios de Matemática por ano escolar, em português.",
       "• Portal da OBMEP (portaldaobmep.impa.br): videoaulas e provas antigas; para o desafio da semana 7.",
       "• Livros didáticos do 6º ano que ele já tem: ótima fonte de exercícios e de revisão.",
       "• Duolingo: Inglês em 15 minutos por dia.",
       "• Biblioteca pública ou escolar: muitas emprestam livros nas férias.",
       "• Cartilha de Caligrafia (o PDF anterior): partes 3, 4 e 5 e a pauta livre."]
para(M + 12, y - 40, res, 10.5, 19)
y -= 172
box(M, y, W - 2 * M, 96, WARM, "Livros que li nestas férias", HexColor("#b9770e"))
c.setStrokeColor(LINEC)
for k in range(3):
    c.line(M + 12, y - 45 - k * 20, W - M - 12, y - 45 - k * 20)
foot()
c.save()
print(pg[0])
