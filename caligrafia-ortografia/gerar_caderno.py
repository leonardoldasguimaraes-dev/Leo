import sys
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
INK = HexColor("#222222"); GREY = HexColor("#777777"); ACC = HexColor("#2f7d5b")
SOFT = HexColor("#eaf4ee"); RULEBG = HexColor("#fff4e0"); LINEC = HexColor("#b9cbe0")
c = canvas.Canvas(sys.argv[1], pagesize=A4)
c.setTitle("Caderno de Caligrafia e Ortografia"); c.setAuthor("Caderno de Caligrafia e Ortografia")
pg = [0]
y = 0


def foot():
    pg[0] += 1
    c.setFont("A", 8.5); c.setFillColor(GREY)
    c.drawRightString(W - M, 20, f"Caligrafia e Ortografia · página {pg[0]}")
    if 1 < pg[0]: c.drawString(M, 20, "Data: ___/___      Visto do adulto: ______________")
    c.showPage()


def header(t, sub=None):
    global y
    c.setFillColor(SOFT); c.roundRect(M - 6, H - 76, W - 2 * M + 12, 48, 10, fill=1, stroke=0)
    c.setFillColor(ACC); c.setFont("A", 19); c.drawString(M + 6, H - 53, t)
    if sub: c.setFillColor(INK); c.setFont("A", 10); c.drawString(M + 6, H - 68, sub)
    y = H - 92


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


def text(s, size=10.5, indent=0, col=INK, lead=None):
    global y
    lead = lead or size * 1.35
    for ln in wrap(s, size, W - 2 * M - indent - 4):
        c.setFillColor(col); c.setFont("A", size); c.drawString(M + indent, y - size, ln); y -= lead


def section(t):
    global y
    y -= 6
    c.setFillColor(ACC); c.roundRect(M, y - 16, 5, 16, 2, fill=1, stroke=0)
    c.setFont("A", 12.5); c.drawString(M + 11, y - 12.5, t)
    y -= 22


def rule_box(lines_):
    global y
    ls = []
    for l in lines_: ls += wrap(l, 10.5, W - 2 * M - 28)
    h = 14 * len(ls) + 16
    c.setFillColor(RULEBG); c.roundRect(M, y - h, W - 2 * M, h, 8, fill=1, stroke=0)
    yy = y - 18
    for l in ls:
        c.setFillColor(INK); c.setFont("A", 10.5); c.drawString(M + 14, yy, l); yy -= 14
    y -= h + 6


S = 21  # cursive size


def guides(yb, x0=M, x1=W - M, size=S):
    c.setStrokeColor(LINEC); c.setLineWidth(0.5)
    c.line(x0, yb + 1.15 * size, x1, yb + 1.15 * size); c.line(x0, yb - 0.66 * size, x1, yb - 0.66 * size)
    c.setStrokeColor(HexColor("#5a8fc4")); c.setLineWidth(0.8); c.line(x0, yb, x1, yb)
    c.setStrokeColor(HexColor("#f2a7a7")); c.setDash(3, 3); c.setLineWidth(0.5)
    c.line(x0, yb + 0.52 * size, x1, yb + 0.52 * size); c.setDash()


RH = 1.81 * S + 12


def word_rows(words):
    """two words per row: model + space to copy."""
    global y
    half = (W - 2 * M) / 2
    for i in range(0, len(words), 2):
        y -= 1.15 * S + 2
        guides(y)
        for j, w in enumerate(words[i:i + 2]):
            x = M + j * half
            c.setFillColor(INK); c.setFont("C", S); c.drawString(x + 4, y, w)
            ww = pdfmetrics.stringWidth(w, "C", S)
            c.setStrokeColor(HexColor("#cccccc")); c.setLineWidth(0.5)
            c.line(x + ww + 14, y - 0.66 * S, x + ww + 14, y + 1.15 * S)
        y -= 0.66 * S + 12


def sentence(s, extra=2):
    global y
    size = S
    while pdfmetrics.stringWidth(s, "C", size) > W - 2 * M - 8: size -= 1
    y -= 1.15 * size + 2
    guides(y, size=size)
    c.setFillColor(INK); c.setFont("C", size); c.drawString(M + 4, y, s)
    for _ in range(extra):
        y -= 1.81 * size + 12; guides(y, size=size)
    y -= 0.66 * size + 10


def free_rows(n):
    global y
    for _ in range(n):
        y -= 1.15 * S + 2; guides(y); y -= 0.66 * S + 10


def grid(items, cols=2, rowh=21, size=11):
    global y
    colw = (W - 2 * M - 8) / cols
    for i in range(0, len(items), cols):
        for j, it in enumerate(items[i:i + cols]):
            x = M + 8 + j * colw
            c.setFillColor(GREY); c.setFont("A", 8.5); c.drawString(x, y - size, f"{chr(97 + i + j)})")
            c.setFillColor(INK); c.setFont("A", size); c.drawString(x + 14, y - size, it)
        y -= rowh
    y -= 2


def lines(n, gap=20, indent=12):
    global y
    for _ in range(n):
        y -= gap; c.setStrokeColor(LINEC); c.setLineWidth(0.6); c.line(M + indent, y + 3, W - M, y + 3)
    y -= 4


# ------------------------------------------------------------------ CONTENT
# (title, rule lines, words[6], exercise title, items, cols, answers, sentence)
R = [
    ("S com som de Z", ["Entre duas vogais, o S tem som de Z: casa, mesa, rosa.",
                        "Dica: pense em palavras da mesma família. Casa → casinha, casebre (sempre com S)."],
     ["casa", "mesa", "rosa", "camisa", "vaso", "princesa"],
     "Complete com S ou Z:", ["ca__a", "a__ul", "me__a", "bele__a", "ro__a", "do__e", "cami__a", "fa__er", "pre__ente", "co__inha"], 5,
     "s, z, s, z, s, z, s, z, s, z", "A princesa colocou a rosa no vaso da mesa."),
    ("SS entre vogais", ["Para ter som de S entre duas vogais, usamos SS: pássaro, massa.",
                         "O SS nunca começa uma palavra e nunca vem depois de consoante."],
     ["pássaro", "osso", "assado", "passeio", "massa", "assunto"],
     "Complete com S ou SS:", ["pa__eio", "ca__a (moradia)", "o__o", "a__ado", "me__a", "cla__e", "pe__oa", "a__unto", "u__ar", "pá__aro"], 5,
     "ss, s, ss, ss, s, ss, ss, ss, s, ss", "O pássaro passeou pelo quintal depois do almoço."),
    ("Uso do Ç", ["O Ç só aparece antes de A, O e U: açúcar, laço, açougue.",
                  "Ele nunca começa palavra e nunca vem antes de E ou I (aí usamos C: cebola, cinema)."],
     ["açúcar", "laço", "moça", "braço", "açougue", "criança"],
     "Complete com C ou Ç:", ["ca__a (caçar)", "cora__ão", "a__ender", "cabe__a", "ma__ã", "__inema", "pa__iência", "dan__a", "cal__ada", "ali__ate"], 5,
     "ç, ç, c, ç, ç, c, c, ç, ç, c", "A criança colocou açúcar no suco de maçã."),
    ("X ou CH", ["Depois de ditongo (ai, ei, ou) usamos X: caixa, peixe, frouxo.",
                 "Depois de EN no começo da palavra, também X: enxada, enxame. Exceção: encher (de cheio)."],
     ["caixa", "peixe", "enxame", "xícara", "chuva", "mochila"],
     "Complete com X ou CH:", ["fai__a", "__uveiro", "bai__o", "ma__ucado", "en__urrada", "__inelo", "lu__o", "ca__orro", "ei__o", "fle__a"], 5,
     "x, ch, x, ch, x, ch, x, ch, x, ch", "Peguei a mochila e o guarda-chuva antes da enxurrada."),
    None,  # revisão 1
    ("G ou J", ["Palavras terminadas em -AGEM, -IGEM, -UGEM são escritas com G: viagem, origem, ferrugem.",
                "Verbos terminados em -JAR mantêm o J em todas as formas: viajar → que eles viajem."],
     ["viagem", "garagem", "origem", "ferrugem", "laranjeira", "berinjela"],
     "Complete com G ou J:", ["via__em (substantivo)", "__irafa", "__eito", "cora__em", "lo__ista", "ma__estade", "__eladeira", "ti__ela", "pa__é", "su__eira"], 5,
     "g, g, j, g, j, j, g, g, j, j", "Na viagem, eles viajaram com muita coragem."),
    ("R ou RR", ["Entre vogais, o som forte do R se escreve com RR: carro, terra.",
                 "No começo da palavra e depois de consoante, basta um R: rato, honra, Israel."],
     ["carro", "terra", "cachorro", "barriga", "honra", "guerra"],
     "Complete com R ou RR:", ["ba__iga", "to__ada", "hon__a", "ma__ido", "co__ida", "te__a", "__ato", "pe__igo", "so__iso", "ga__afa"], 5,
     "rr, rr, r, r, rr, rr, r, r, rr, rr", "O cachorro correu pela terra molhada."),
    ("M antes de P e B", ["Antes de P e de B, usamos sempre M: campo, tambor, sempre.",
                          "Antes das outras consoantes, usamos N: canto, ponte, mundo."],
     ["campo", "tambor", "sempre", "embora", "empada", "bombom"],
     "Complete com M ou N:", ["ca__po", "co__ta", "te__po", "po__te", "ta__bém", "mu__do", "li__po", "e__feite", "sa__ba", "ve__to"], 5,
     "m, n, m, n, m, n, m, n, m, n", "Sempre que chove, o campo fica bonito."),
    ("MAL ou MAU", ["MAL é o contrário de BEM: dormi mal. MAU é o contrário de BOM: lobo mau.",
                    "Dica: troque por BEM ou BOM. Se BEM fizer sentido, é MAL; se BOM fizer sentido, é MAU."],
     ["mal", "mau", "bem", "bom", "Brasil", "chapéu"],
     "Complete com MAL ou MAU:", ["O lobo ______ assustou a menina.", "Dormi ______ esta noite.", "Ele não é um ______ aluno.",
                                  "______ chegou, já foi embora.", "Que ______ humor!", "Fui ______ na prova."], 2,
     "mau, mal, mau, Mal, mau, mal", "O lobo mau dormiu mal na floresta."),
    None,  # revisão 2
    ("-ÊS/-ESA ou -EZ/-EZA", ["-ÊS e -ESA indicam origem ou título: português, francesa, princesa.",
                              "-EZ e -EZA formam substantivos a partir de adjetivos: belo → beleza, rápido → rapidez."],
     ["português", "francesa", "princesa", "beleza", "rapidez", "tristeza"],
     "Complete com ÊS, ESA, EZ ou EZA:", ["chin__", "duqu__", "pobr__", "timid__", "ingl__", "cert__", "japon__ (feminino)", "limp__", "gravid__", "campon__"], 2,
     "ês, esa, eza, ez, ês, eza, esa, eza, ez, ês", "A princesa francesa falava português com rapidez."),
    ("-ISAR ou -IZAR", ["Se a palavra de origem já tem S, use -ISAR: pesquisa → pesquisar, aviso → avisar.",
                        "Se não tem S, use -IZAR: real → realizar, final → finalizar."],
     ["pesquisar", "analisar", "avisar", "realizar", "organizar", "finalizar"],
     "Complete com ISAR ou IZAR:", ["paral__", "util__", "improv__", "atual__", "rev__", "suav__", "av__", "modern__", "fris__", "simbol__"], 2,
     "isar, izar, isar, izar, isar, izar, isar, izar, isar, izar", "Vamos pesquisar e organizar as ideias antes de escrever."),
    ("Os porquês", ["POR QUE: nas perguntas (Por que você chorou?).  PORQUE: na resposta, explicação (porque perdi).",
                    "POR QUÊ: no fim da frase (Chorou por quê?).  PORQUÊ: substantivo, vem com artigo (o porquê)."],
     ["por que", "porque", "por quê", "porquê", "pergunta", "resposta"],
     "Complete com o porquê correto:", ["______ você não veio?", "Não fui ______ estava doente.", "Você saiu cedo ______?",
                                        "Ninguém sabe o ______ da briga.", "______ o céu é azul?", "Estudei ______ tinha prova."], 2,
     "Por que, porque, por quê, porquê, Por que, porque", "Por que ele chorou? Porque perdeu o jogo."),
    ("MAS ou MAIS", ["MAS indica oposição (= porém): Estudei, mas não passei.",
                     "MAIS indica quantidade, é o contrário de MENOS: Quero mais suco."],
     ["mas", "mais", "porém", "menos", "muito", "pouco"],
     "Complete com MAS ou MAIS:", ["Quero ______ suco.", "Estudei, ______ não passei.", "Ele é o ______ alto da turma.",
                                   "Corri, ______ perdi o ônibus.", "Dois ______ dois são quatro.", "Gostei, ______ é caro."], 2,
     "mais, mas, mais, mas, mais, mas", "Eu queria mais bolo, mas já tinha acabado."),
    None,  # revisão 3
    ("HÁ ou A", ["HÁ indica tempo passado (= faz): Moro aqui há dois anos.",
                 "A indica tempo futuro ou distância: Daqui a dois dias. A praia fica a 5 km."],
     ["há", "faz", "daqui a", "distância", "passado", "futuro"],
     "Complete com HÁ ou A:", ["Estudo inglês ____ três anos.", "A escola fica ____ dois quarteirões.", "Daqui ____ uma semana é meu aniversário.",
                               "____ muito tempo não te vejo.", "Ele saiu ____ dez minutos.", "A praia fica ____ 30 km daqui."], 2,
     "há, a, a, Há, há, a", "Há dois anos, viajei para uma cidade a cem quilômetros daqui."),
    ("Acento: oxítonas e proparoxítonas", ["Todas as proparoxítonas (sílaba forte é a antepenúltima) têm acento: lâmpada, médico.",
                                           "As oxítonas (sílaba forte é a última) têm acento quando terminam em A, E, O, EM (e plurais): sofá, café, avô, também."],
     ["lâmpada", "médico", "sofá", "café", "avô", "também"],
     "Reescreva colocando acento quando necessário:", ["cafe ______", "sabado ______", "parabens ______", "urubu ______", "voce ______",
                                                      "musica ______", "jacare ______", "caju ______", "armazem ______", "lampada ______"], 2,
     "café, sábado, parabéns, urubu (sem acento), você, música, jacaré, caju (sem acento), armazém, lâmpada",
     "Meu avô tomou café no sofá depois do almoço."),
    ("Acento: paroxítonas", ["A maioria das paroxítonas não tem acento: casa, livro, jovem.",
                             "Têm acento as terminadas em L, N, R, X, PS, Ã(S), ÃO(S), I(S), US, UM, UNS e ditongo: fácil, açúcar, tórax, lápis, vírus, álbum, história."],
     ["fácil", "lápis", "açúcar", "história", "vírus", "álbum"],
     "Reescreva colocando acento quando necessário:", ["facil ______", "mesa ______", "lapis ______", "virus ______", "album ______",
                                                      "janela ______", "carater ______", "historia ______", "jovem ______", "taxi ______"], 2,
     "fácil, mesa (sem), lápis, vírus, álbum, janela (sem), caráter, história, jovem (sem), táxi",
     "A história do álbum de figurinhas é fácil de contar."),
    ("Os sons do X", ["O X tem quatro sons: CH (xícara, caixa), Z (exame, exemplo), KS (táxi, tórax) e SS (próximo, máximo)."],
     ["xícara", "exame", "táxi", "próximo", "exemplo", "máximo"],
     "Escreva o som do X (CH, Z, KS ou SS):", ["enxame ____", "exército ____", "fixo ____", "auxílio ____", "lixo ____",
                                                "exato ____", "boxe ____", "trouxe ____", "xarope ____", "existir ____"], 2,
     "ch, z, ks, ss, ch, z, ks, ss, ch, z", "No próximo exame, vou pegar um táxi."),
    None,  # revisão 4
    ("SC, SÇ ou XC", ["Algumas palavras usam SC: nascer, crescer, piscina. Nas formas verbais com A ou O, vira SÇ: nasço, cresça.",
                      "E algumas usam XC: exceção, excelente."],
     ["nascer", "piscina", "crescer", "desço", "exceção", "excelente"],
     "Complete com SC, SÇ ou XC:", ["na__er", "cre__a", "pi__ina", "e__eção", "de__er", "de__o", "e__elente", "adole__ente", "na__a", "di__iplina"], 5,
     "sc, sç, sc, xc, sc, sç, xc, sc, sç, sc", "Quando eu crescer, quero nadar numa piscina excelente."),
    ("Z ou S no final", ["Muitas palavras terminam em Z: feliz, luz, nariz, arroz.",
                         "Outras terminam em S: lápis, mês, gás. Dica: veja o plural ou a família: feliz → felizes; mês → meses."],
     ["feliz", "nariz", "arroz", "lápis", "mês", "através"],
     "Complete com Z ou S:", ["lu__", "mê__", "nari__", "atrá__", "rapa__", "lápi__", "ve__ (uma vez)", "gá__", "arro__", "trê__"], 5,
     "z, s, z, s, z, s, z, s, z, s", "Fiquei feliz com o arroz que minha avó fez."),
    ("Palavras parecidas", ["CONSERTO = reparo; CONCERTO = apresentação musical. SESSÃO = tempo de um evento (sessão de cinema);",
                            "SEÇÃO = parte, setor (seção de livros). ACENDER = pôr fogo ou luz; ASCENDER = subir. CEM = 100; SEM = falta."],
     ["conserto", "concerto", "sessão", "seção", "acender", "ascender"],
     "Complete com a palavra certa:", ["O ______ da orquestra foi lindo.", "Levei a bicicleta para o ______.", "Vamos à ______ das 19h do cinema.",
                                       "Os livros estão na ______ infantil.", "Pode ______ a luz?", "Ganhei ______ reais.", "Café ______ açúcar.", "O balão vai ______ ao céu."], 2,
     "concerto, conserto, sessão, seção, acender, cem, sem, ascender", "Depois do concerto, levamos o violão para o conserto."),
    ("Letra maiúscula", ["Use maiúscula no começo das frases, em nomes próprios (pessoas, cidades, países, rios) e em títulos.",
                         "Meses e dias da semana são escritos com letra minúscula: janeiro, segunda-feira."],
     ["Brasil", "Amazonas", "Maria", "Pedro", "Bahia", "Recife"],
     "Reescreva corrigindo as maiúsculas:", [], 1,
     "1) Ontem João e Maria foram ao Rio de Janeiro. 2) Em janeiro, visitei a tia Ana em Belo Horizonte. 3) O rio Amazonas fica no Brasil.",
     "Em janeiro, Pedro viajou de Recife para a Bahia."),
    None,  # revisão 5
    ("-AM ou -ÃO nos verbos", ["-AM (som fraco no fim) indica passado ou presente: eles falaram, eles cantam.",
                               "-ÃO (som forte no fim) indica futuro: eles falarão, eles cantarão."],
     ["falaram", "falarão", "cantaram", "cantarão", "foram", "serão"],
     "Complete com o verbo no tempo certo:", ["Ontem eles ______ (jogar) bola.", "Amanhã eles ______ (viajar).", "Semana passada, elas ______ (estudar).",
                                              "Ano que vem, eles ______ (ser) do 7º ano.", "Ontem os meninos ______ (correr).", "Amanhã as aulas ______ (começar)."], 2,
     "jogaram, viajarão, estudaram, serão, correram, começarão", "Ontem eles jogaram bola; amanhã jogarão de novo."),
    ("ONDE ou AONDE", ["ONDE indica o lugar em que algo está: Onde você mora?",
                       "AONDE indica o lugar para onde se vai, com verbos de movimento: Aonde você vai?"],
     ["onde", "aonde", "lugar", "ir", "ficar", "morar"],
     "Complete com ONDE ou AONDE:", ["______ você mora?", "______ vamos nas férias?", "Não sei ______ deixei a chave.",
                                     "______ você quer ir?", "A cidade ______ nasci é pequena.", "______ eles foram ontem?"], 2,
     "Onde, Aonde, onde, Aonde, onde, Aonde", "Aonde você vai? Vou à escola onde estudo."),
    ("G/GU e C/QU", ["Antes de E e I, o G tem som de J (gelo, girafa). Para o som de G, usamos GU: guerra, guitarra.",
                     "Do mesmo jeito, antes de E e I usamos QU para o som de K: queijo, quilo."],
     ["guerra", "guitarra", "fogueira", "queijo", "pequeno", "quilo"],
     "Complete com G, GU, C ou QU:", ["__ato", "fo__eira", "__irassol", "__itarra", "fo__o", "__eijo", "__asa", "pe__eno", "__ilo", "bone__a"], 5,
     "g, gu, g, gu, g, qu, c, qu, qu, c", "Na fogueira, assamos queijo e tocamos guitarra."),
    ("Plural das palavras em -ÃO", ["Palavras em -ÃO podem ter três plurais: -ÕES (limões), -ÃES (pães) e -ÃOS (mãos).",
                                    "Na dúvida, consulte o dicionário."],
     ["limões", "pães", "mãos", "aviões", "cães", "irmãos"],
     "Escreva o plural:", ["limão → ______", "pão → ______", "mão → ______", "avião → ______", "cão → ______",
                          "irmão → ______", "balão → ______", "alemão → ______", "cidadão → ______", "coração → ______"], 2,
     "limões, pães, mãos, aviões, cães, irmãos, balões, alemães, cidadãos, corações", "Os irmãos levaram pães e limões nas mãos."),
    None,  # revisão 6
]

REV = [  # words to dictate, mixed exercise, sentence
    (["pássaro", "açúcar", "caixa", "mochila", "princesa", "cozinha", "assunto", "cabeça", "enxada", "chinelo", "presente", "passeio", "laço", "peixe", "camisa"],
     "Separe em colunas: S com som de Z · SS · Ç · X · CH:  mesa, osso, moça, lixo, chave, rosa, massa, braço, peixe, chuva", "s: mesa, rosa | ss: osso, massa | ç: moça, braço | x: lixo, peixe | ch: chave, chuva",
     "Grão a grão, a galinha enche o papo."),
    (["viagem", "garagem", "cachorro", "honra", "campo", "tambor", "sempre", "berinjela", "terra", "mau", "mal", "ponte", "ferrugem", "laranjeira", "sorriso"],
     "Corrija os erros: \"Na viajem, o cachoro correu no canpo e eu durmi mau.\"", "Na viagem, o cachorro correu no campo e eu dormi mal.",
     "Quem planta colhe."),
    (["português", "beleza", "rapidez", "pesquisar", "realizar", "avisar", "porque", "princesa", "mais", "mas", "tristeza", "organizar", "inglês", "analisar", "pobreza"],
     "Corrija os erros: \"Porque você não veio? Eu queria te ver, mais você sumiu e não avizou.\"",
     "Por que você não veio? Eu queria te ver, mas você sumiu e não avisou.", "A união faz a força."),
    (["lâmpada", "médico", "sofá", "também", "fácil", "lápis", "história", "próximo", "exame", "táxi", "você", "música", "álbum", "vírus", "há"],
     "Corrija os acentos: \"O medico chegou a tres dias e ja esta no hospital com voce.\"",
     "O médico chegou há três dias e já está no hospital com você.", "Água mole em pedra dura, tanto bate até que fura."),
    (["nascer", "piscina", "exceção", "excelente", "feliz", "nariz", "lápis", "mês", "conserto", "concerto", "sessão", "seção", "acender", "cresça", "desço"],
     "Corrija: \"O conçerto de ontem foi exelente; na proxima sesão, vou com o Pedro e a Maria.\"",
     "O concerto de ontem foi excelente; na próxima sessão, vou com o Pedro e a Maria.", "Quem espera sempre alcança."),
    (["falaram", "falarão", "aonde", "onde", "guerra", "queijo", "pequeno", "fogueira", "limões", "pães", "mãos", "aviões", "irmãos", "guitarra", "cidadãos"],
     "Corrija: \"Amanhã eles viajaram para onde? Aonde fica a casa dos seus irmões?\"",
     "Amanhã eles viajarão para onde? Onde fica a casa dos seus irmãos?", "Ler é sonhar de olhos abertos."),
]

GAB = []

# ------------------------------------------------------------------ COVER
c.setFillColor(SOFT); c.rect(0, 0, W, H, fill=1, stroke=0)
c.setFillColor(ACC); c.setFont("A", 36); c.drawCentredString(W / 2, H - 200, "Caderno de")
c.setFont("C", 40); c.drawCentredString(W / 2, H - 268, "Caligrafia e Ortografia")
c.setFont("A", 13); c.setFillColor(INK)
c.drawCentredString(W / 2, H - 305, "30 folhas · uma por dia · letra cursiva + regras de ortografia do 6º ano")
c.setFillColor(white); c.roundRect(M + 40, 200, W - 2 * M - 80, 120, 14, fill=1, stroke=0)
c.setFillColor(INK); c.setFont("A", 16)
c.drawString(M + 70, 280, "Nome: _____________________________________")
c.drawString(M + 70, 235, "Comecei em: ___/___/______")
foot()

header("Como usar este caderno")
for k, v in [("Uma folha por dia, de segunda a sexta (10 a 15 minutos).",
              "São 30 folhas: 24 regras de ortografia e 6 revisões com ditado. Siga a ordem."),
             ("1. Leia a regra em voz alta.", "O quadro amarelo explica a regra com exemplos. Se tiver dúvida, pergunte a um adulto."),
             ("2. Copie as palavras em letra cursiva.", "Cada palavra modelo tem um espaço ao lado para copiar. Capriche: letra do mesmo tamanho, apoiada na linha."),
             ("3. Faça o exercício.", "Depois, confira no gabarito (no fim do caderno) com um adulto."),
             ("4. Copie a frase.", "Copie a frase modelo nas linhas de baixo e depois crie uma frase sua com palavras da folha."),
             ("As linhas", "Linha azul forte: onde as letras se apoiam. Rosa tracejada: altura das letras pequenas (a, c, e, m, o...). "
                           "Azuis claras: até onde sobem (b, d, l, t) e descem (g, j, p, q)."),
             ("Postura", "Costas apoiadas, folha um pouco inclinada, lápis seguro sem apertar demais. Não precisa ter pressa: capricho vale mais que velocidade."),
             ("Revisões (folhas 5, 10, 15, 20, 25 e 30)", "Um adulto dita 15 palavras (a lista está no gabarito). Ao corrigir, ele copia 3 vezes cada palavra que errou.")]:
    text(k, 12, 0, ACC); text(v, 10.5, 12); y -= 6
foot()

# ------------------------------------------------------------------ SHEETS
ri = 0; rev_i = 0
for n, item in enumerate(R, 1):
    if item is None:
        words, ex, ans, sent = REV[rev_i]; rev_i += 1
        header(f"Folha {n} · Revisão {rev_i}", "Ditado + correção de erros")
        section("Ditado: um adulto dita 15 palavras (a lista está no gabarito)")
        free_rows(0)
        grid(["____________________"] * 15, 3, 26, 11)
        section("Exercício")
        text(ex, 10.5, 4); lines(4 if "colunas" in ex else 3)
        section("Copie a frase em letra cursiva")
        sentence(sent, 2)
        section("Palavras que errei no ditado (copie 3 vezes cada uma)")
        free_rows(max(1, int((y - 60) / RH)))
        GAB.append((f"Folha {n} · Revisão {rev_i}", ["Ditado: " + ", ".join(words), "Exercício: " + ans]))
        foot(); continue
    title, rule, words, extitle, items, cols, ans, sent = item
    header(f"Folha {n} · {title}", "Leia a regra, copie as palavras, faça o exercício e copie a frase")
    rule_box(rule)
    section("Copie as palavras em letra cursiva")
    word_rows(words)
    section(extitle)
    if items:
        L = max(len(i) for i in items)
        cols = 5 if L <= 10 else (3 if L <= 18 else 2)
        grid(items, cols, 22, 11)
    else:
        for i, s in enumerate(["ontem joão e maria foram ao rio de janeiro.", "em janeiro, visitei a tia ana em belo horizonte.",
                               "o rio amazonas fica no brasil."]):
            text(f"{i + 1}) {s}", 11, 6); lines(1, 20)
    section("Copie a frase em letra cursiva")
    sentence(sent, 2)
    section("Agora crie uma frase sua com 2 palavras desta folha")
    free_rows(max(1, min(5, int((y - 60) / RH))))
    GAB.append((f"Folha {n} · {title}", [ans]))
    foot()

# ------------------------------------------------------------------ GABARITO
header("Gabarito", "Para o adulto conferir e para os ditados das revisões")
for lab, ans in GAB:
    if y < 90:
        foot(); header("Gabarito (continuação)")
    text(lab, 10.5, 0, ACC, 13)
    for a in ans: text(a, 9.2, 10, INK, 11.5)
    y -= 4
foot()

header("Pauta livre", "Para cópias extras, ditados e para treinar as palavras que errou")
free_rows(int((y - 50) / RH))
foot()
c.save()
print("pages", pg[0])
