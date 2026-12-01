import json
T = {}
T["c0"] = [
 "Se você construísse uma casa normal na Lua, ela não ia desabar.",
 "Ia explodir. De dentro pra fora.",
 "Porque lá o maior esforço na estrutura não é o peso. É o ar que você respira.",
 "E esse é só o primeiro de 5 problemas que a engenharia civil precisa resolver antes de alguém morar lá.",
 "O último é o que mais me incomoda, como engenheiro de fundações.",
 "E o primeiro pouso está marcado pra 2028.",
]
T["c1"] = [
 "Aqui na Terra, o piso de uma casa é calculado pra carregar uns 150 quilos por metro quadrado.",
 "Na Lua não tem atmosfera. Pra você respirar, a casa precisa ser fechada e cheia de ar.",
 "E o ar, na pressão que a gente respira aqui, empurra cada metro quadrado de parede com 10 toneladas. Pra fora.",
 "Parede de tijolo aguenta ser apertada. Não aguenta ser esticada.",
 "Por isso as casas da Lua não vão parecer casas. Vão parecer balões: cilindros e cúpulas, as formas que seguram melhor a pressão.",
 "Só que um balão não protege do que vem de cima.",
]
T["c2"] = [
 "Sem ar e sem campo magnético, a radiação do espaço chega direto no chão.",
 "Em 2019, uma sonda chinesa mediu isso pela primeira vez na superfície: cerca de {200 vezes|duzentas vezes} mais do que aqui.",
 "E ainda chovem micrometeoritos, grãos menores que areia, a dezenas de quilômetros por segundo.",
 "A solução é bem de engenheiro civil: enterrar.",
 "Os estudos falam em cobrir o abrigo com algo perto de 2 metros do próprio solo lunar.",
 "E aqui vem a surpresa. Mesmo com 2 metros de terra em cima, o peso não segura o ar de dentro.",
 "Lá tudo pesa {1/6.|um sexto.} A cúpula continua querendo estourar.",
 "Então, de que material se faz isso?",
]
T["c3"] = [
 "Levar da Terra não dá.",
 "O preço de tabela de uma empresa americana pra entregar carga na Lua é de {US$ 1,2 milhão|um milhão e duzentos mil dólares} por quilo.",
 "Um saco de cimento sairia por {US$ 60 milhões.|sessenta milhões de dólares.}",
 "E nem adiantaria: concreto precisa de água, e no vácuo a água vai embora antes de o cimento endurecer direito.",
 "Então o material tem que ser o que já está lá: o regolito, a poeira que cobre a Lua inteira.",
 "A ideia é derreter essa poeira.",
 "Na Europa, um laser fundiu poeira lunar simulada em peças que se encaixam, igual piso de calçada.",
 "A NASA pagou {US$ 57 milhões|cinquenta e sete milhões de dólares} a uma empresa de impressão {3D|três dê} pra imprimir com regolito derretido.",
 "E a China deixou tijolos desse tipo {1 ano|um ano} do lado de fora da estação espacial. Voltaram inteiros.",
 "Só tem um detalhe.",
]
T["c4"] = [
 "Essa poeira também é o pior inimigo da obra.",
 "Na Terra, vento e água arredondam os grãos. Na Lua não tem nenhum dos dois.",
 "Cada grão é um caco de vidro microscópico. E ainda gruda em tudo por eletricidade estática.",
 "Nas missões Apollo, ela riscou visores e travou zíperes.",
 "Depois de {8 horas|oito horas} na Lua, os trajes estavam mais gastos que os de treino depois de {100.|cem.}",
 "Agora imagina isso numa escavadeira.",
 "E tem a temperatura: perto do equador, 120 graus de dia e 130 negativos à noite.",
 "E a noite dura {2 semanas.|duas semanas.} Todo material estica e encolhe sem parar.",
 "E o chão também não fica quieto.",
]
T["c5"] = [
 "A Lua treme.",
 "Os sismógrafos deixados pelos astronautas registraram tremores de magnitude até {5,5.|cinco e meio.}",
 "Aqui, um tremor desses passa em menos de {1 minuto.|um minuto.}",
 "Lá, sem água nas rochas pra amortecer, o chão continuou vibrando por mais de 10 minutos.",
 "Pra uma estrutura cheia de ar, o risco não é cair. É trincar e vazar.",
 "Tudo isso tem solução no papel. O que me incomoda é outra coisa.",
]
T["c6"] = [
 "Eu projeto fundações. E do meu escritório nenhuma fundação sai sem sondagem.",
 "É um ensaio simples: um peso bate num tubo, e a gente conta quantos golpes ele precisa pra descer 30 centímetros.",
 "Com esse número eu calculo a fundação. Sem ele, eu estaria chutando.",
 "Sabe quanta sondagem a gente tem da Lua? Um punhado de pontos das missões Apollo.",
 "O furo mais fundo chegou a uns 3 metros.",
 "E pra cravar um tubo 70 centímetros, os astronautas precisaram de umas 50 marteladas.",
 "Isso me diz que, debaixo de um palmo de poeira fofa, o solo é muito compacto. Ótimo pra fundação rasa.",
 "Só que todos esses pontos ficam na faixa central da Lua.",
 "A base vai ser no polo sul, onde nenhum astronauta cravou um tubo.",
 "Na Terra ou na Lua, a regra é a mesma: primeiro se investiga o solo. Depois se projeta.",
]
T["c7"] = [
 "Então, dá pra construir na Lua? Dá.",
 "Mas não vai ser uma cidade, e não vai ser logo.",
 "O plano da NASA é pousar em 2028 e só começar a montar uma base permanente a partir de 2032.",
 "A China fala em 2035.",
 "O Brasil assinou o acordo do programa americano em 2021.",
 "E a primeira obra provavelmente nem vai ser uma casa. Vai ser uma pista de pouso, pra poeira parar de voar.",
 "Depois, cúpulas enterradas, feitas de poeira derretida, que trabalham como balão e não como parede.",
 "A engenharia civil vai pra Lua. Só que de cabeça pra baixo.",
 "Se inscreve e me conta nos comentários: você moraria lá?",
]
CH = list(T)
GAP = 1.2
if __name__ == "__main__":
    falas = []
    for k in CH:
        if falas: falas.append({"silencio": GAP})
        for i, s in enumerate(T[k]):
            falas.append({"id": f"{k}_{i}", "texto": s})
    json.dump({"voz": "pm_alex", "vel": 1.0, "pausa": 0.28, "falas": falas}, open("roteiro.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(len(falas), sum(len(s.split()) for k in CH for s in T[k]), "palavras")
