import collections
import collections.abc

if not hasattr(collections, "Mapping"):
    collections.Mapping = collections.abc.Mapping

from experta import AS, Fact, KnowledgeEngine, Rule


perguntas = [
    {
        "campo": "inicioSintomas",
        "texto": "Quando os sintomas comecaram?",
        "opcoes": [
            ("semSintomas", "Sem sintomas"),
            ("ate3Dias", "Ate 3 dias"),
            ("quatroASeteDias", "De 4 a 7 dias"),
            ("maisDeSeteDias", "Mais de 7 dias"),
            ("naoSabe", "Nao sabe"),
        ],
    },
    {
        "campo": "febreCalafrios",
        "texto": "A pessoa apresenta febre ou calafrios?",
        "opcoes": [
            ("nao", "Nao"),
            ("simLeve", "Sim, leve"),
            ("simAltaOuPersistente", "Sim, alta ou persistente"),
            ("naoSabe", "Nao sabe"),
        ],
    },
    {
        "campo": "tosse",
        "texto": "A pessoa apresenta tosse?",
        "opcoes": [
            ("nao", "Nao"),
            ("seca", "Seca"),
            ("produtiva", "Produtiva"),
            ("persistente", "Persistente"),
        ],
    },
    {
        "campo": "sintomasNasaisGarganta",
        "texto": "Ha sintomas nasais ou dor de garganta?",
        "opcoes": [
            ("nenhum", "Nenhum"),
            ("corizaCongestao", "Coriza ou congestao"),
            ("dorGarganta", "Dor de garganta"),
            ("ambos", "Ambos"),
            ("naoSabe", "Nao sabe"),
        ],
    },
    {
        "campo": "sintomasGerais",
        "texto": "Qual sintoma geral mais se destaca?",
        "opcoes": [
            ("nenhum", "Nenhum"),
            ("fadigaDorCorpoCabeca", "Fadiga, dor no corpo ou cabeca"),
            ("perdaOlfatoPaladar", "Perda de olfato ou paladar"),
            ("gastrointestinal", "Gastrointestinal"),
            ("variosSintomas", "Varios sintomas"),
        ],
    },
    {
        "campo": "faltaAr",
        "texto": "A pessoa apresenta falta de ar?",
        "opcoes": [
            ("nao", "Nao"),
            ("leve", "Leve"),
            ("importante", "Importante"),
            ("naoSabe", "Nao sabe"),
        ],
    },
    {
        "campo": "contatoExposicao",
        "texto": "Houve contato ou exposicao recente?",
        "opcoes": [
            ("nenhum", "Nenhum"),
            ("contatoConfirmado", "Contato com caso confirmado"),
            ("convivioSuspeito", "Convivio com caso suspeito"),
            ("aglomeracaoRecente", "Aglomeracao recente"),
            ("naoSabe", "Nao sabe"),
        ],
    },
    {
        "campo": "testeCovid",
        "texto": "Foi realizado teste para COVID-19?",
        "opcoes": [
            ("naoRealizado", "Nao realizado"),
            ("positivo", "Positivo"),
            ("negativoRecente", "Negativo recente"),
            ("aguardandoResultado", "Aguardando resultado"),
        ],
    },
    {
        "campo": "fatoresRisco",
        "texto": "A pessoa possui fator de risco para agravamento?",
        "opcoes": [
            ("nenhum", "Nenhum"),
            ("idadeAvancada", "Idade avancada"),
            ("comorbidade", "Comorbidade"),
            ("gestanteImunossuprimido", "Gestante ou imunossuprimido"),
            ("multiplos", "Multiplos"),
            ("naoSabe", "Nao sabe"),
        ],
    },
    {
        "campo": "sinaisAlerta",
        "texto": "Ha algum sinal de alerta ou gravidade?",
        "opcoes": [
            ("nenhum", "Nenhum"),
            ("dorPressaoPeito", "Dor ou pressao no peito"),
            ("confusaoSonolencia", "Confusao ou sonolencia"),
            ("labiosUnhasAzuladosOuPalidez", "Labios ou unhas azulados, ou palidez"),
            ("incapazAcordar", "Incapaz de acordar"),
            ("naoSabe", "Nao sabe"),
        ],
    },
]

rotulosClassificacao = {
    "baixaSuspeitaDeCovid": "Baixa suspeita de COVID-19",
    "suspeitaModeradaDeCovid": "Suspeita moderada de COVID-19",
    "altaSuspeitaDeCovid": "Alta suspeita de COVID-19",
    "casoConfirmadoSemSinaisGravidade": "Caso confirmado sem sinais de gravidade",
    "suspeitaCovidComSinaisGravidade": "Suspeita de COVID-19 com sinais de gravidade",
    "outroQuadroRespiratorioProvavel": "Outro quadro respiratorio provavel",
    "semClassificacao": "Sem classificacao",
}

avisoFinal = (
    "Aviso: este sistema faz apenas uma triagem simulada e nao substitui "
    "atendimento profissional ou diagnostico medico."
)

# A ordem importa: a primeira regra que combinar define o resultado.
regrasTriagem = [
    ("R01", "Caso positivo com sinal de alerta", "suspeitaCovidComSinaisGravidade", {"testeCovid": "positivo", "sinaisAlerta": "dorPressaoPeito"}),
    ("R02", "Caso positivo com confusao ou sonolencia", "suspeitaCovidComSinaisGravidade", {"testeCovid": "positivo", "sinaisAlerta": "confusaoSonolencia"}),
    ("R03", "Caso positivo com labios ou unhas azulados", "suspeitaCovidComSinaisGravidade", {"testeCovid": "positivo", "sinaisAlerta": "labiosUnhasAzuladosOuPalidez"}),
    ("R04", "Caso positivo com incapacidade de acordar", "suspeitaCovidComSinaisGravidade", {"testeCovid": "positivo", "sinaisAlerta": "incapazAcordar"}),
    ("R05", "Falta de ar importante", "suspeitaCovidComSinaisGravidade", {"faltaAr": "importante"}),
    ("R06", "Dor ou pressao no peito", "suspeitaCovidComSinaisGravidade", {"sinaisAlerta": "dorPressaoPeito"}),
    ("R07", "Confusao ou sonolencia importante", "suspeitaCovidComSinaisGravidade", {"sinaisAlerta": "confusaoSonolencia"}),
    ("R08", "Alteracao importante de coloracao", "suspeitaCovidComSinaisGravidade", {"sinaisAlerta": "labiosUnhasAzuladosOuPalidez"}),
    ("R09", "Incapacidade de acordar ou permanecer acordado", "suspeitaCovidComSinaisGravidade", {"sinaisAlerta": "incapazAcordar"}),
    ("R10", "Teste positivo sem sinais de gravidade", "casoConfirmadoSemSinaisGravidade", {"testeCovid": "positivo", "sinaisAlerta": "nenhum", "faltaAr": "nao"}),
    ("R11", "Teste positivo com falta de ar leve", "casoConfirmadoSemSinaisGravidade", {"testeCovid": "positivo", "sinaisAlerta": "nenhum", "faltaAr": "leve"}),
    ("R12", "Alta suspeita por perda de olfato ou paladar", "altaSuspeitaDeCovid", {"sintomasGerais": "perdaOlfatoPaladar", "sinaisAlerta": "nenhum", "testeCovid": "naoRealizado"}),
    ("R13", "Alta suspeita por contato confirmado e sintomas principais", "altaSuspeitaDeCovid", {"contatoExposicao": "contatoConfirmado", "febreCalafrios": "simLeve", "tosse": "seca", "sinaisAlerta": "nenhum"}),
    ("R14", "Alta suspeita por contato confirmado e tosse persistente", "altaSuspeitaDeCovid", {"contatoExposicao": "contatoConfirmado", "tosse": "persistente", "sintomasGerais": "fadigaDorCorpoCabeca", "sinaisAlerta": "nenhum"}),
    ("R15", "Alta suspeita por contato confirmado e perda de olfato ou paladar", "altaSuspeitaDeCovid", {"contatoExposicao": "contatoConfirmado", "sintomasGerais": "perdaOlfatoPaladar", "sinaisAlerta": "nenhum"}),
    ("R16", "Alta suspeita por febre persistente, tosse e varios sintomas", "altaSuspeitaDeCovid", {"febreCalafrios": "simAltaOuPersistente", "tosse": "persistente", "sintomasGerais": "variosSintomas", "sinaisAlerta": "nenhum"}),
    ("R17", "Alta suspeita em pessoa com fator de risco", "altaSuspeitaDeCovid", {"fatoresRisco": "comorbidade", "febreCalafrios": "simAltaOuPersistente", "tosse": "persistente", "sinaisAlerta": "nenhum"}),
    ("R18", "Alta suspeita em pessoa com multiplos fatores de risco", "altaSuspeitaDeCovid", {"fatoresRisco": "multiplos", "febreCalafrios": "simLeve", "tosse": "seca", "sinaisAlerta": "nenhum"}),
    ("R19", "Alta suspeita com teste aguardando e sintomas fortes", "altaSuspeitaDeCovid", {"testeCovid": "aguardandoResultado", "febreCalafrios": "simAltaOuPersistente", "sintomasGerais": "variosSintomas", "sinaisAlerta": "nenhum"}),
    ("R20", "Suspeita moderada por febre e tosse", "suspeitaModeradaDeCovid", {"febreCalafrios": "simLeve", "tosse": "seca", "contatoExposicao": "nenhum", "sinaisAlerta": "nenhum"}),
    ("R21", "Suspeita moderada por sintomas respiratorios e fadiga", "suspeitaModeradaDeCovid", {"sintomasNasaisGarganta": "ambos", "sintomasGerais": "fadigaDorCorpoCabeca", "sinaisAlerta": "nenhum"}),
    ("R22", "Suspeita moderada por convivencia com suspeito", "suspeitaModeradaDeCovid", {"contatoExposicao": "convivioSuspeito", "sintomasNasaisGarganta": "dorGarganta", "sintomasGerais": "fadigaDorCorpoCabeca", "sinaisAlerta": "nenhum"}),
    ("R23", "Suspeita moderada por aglomeracao e sintomas respiratorios", "suspeitaModeradaDeCovid", {"contatoExposicao": "aglomeracaoRecente", "febreCalafrios": "simLeve", "sintomasNasaisGarganta": "ambos", "sinaisAlerta": "nenhum"}),
    ("R24", "Suspeita moderada por sintomas gastrointestinais com febre", "suspeitaModeradaDeCovid", {"sintomasGerais": "gastrointestinal", "febreCalafrios": "simLeve", "sinaisAlerta": "nenhum"}),
    ("R25", "Suspeita moderada com teste aguardando", "suspeitaModeradaDeCovid", {"testeCovid": "aguardandoResultado", "sintomasGerais": "fadigaDorCorpoCabeca", "sinaisAlerta": "nenhum"}),
    ("R26", "Suspeita moderada apesar de teste negativo recente", "suspeitaModeradaDeCovid", {"testeCovid": "negativoRecente", "contatoExposicao": "contatoConfirmado", "sintomasGerais": "variosSintomas", "sinaisAlerta": "nenhum"}),
    ("R27", "Outro quadro respiratorio provavel por coriza isolada", "outroQuadroRespiratorioProvavel", {"febreCalafrios": "nao", "tosse": "nao", "sintomasNasaisGarganta": "corizaCongestao", "contatoExposicao": "nenhum"}),
    ("R28", "Outro quadro respiratorio provavel por tosse produtiva sem exposicao", "outroQuadroRespiratorioProvavel", {"tosse": "produtiva", "contatoExposicao": "nenhum", "sintomasGerais": "nenhum", "sinaisAlerta": "nenhum"}),
    ("R29", "Outro quadro respiratorio provavel por dor de garganta isolada", "outroQuadroRespiratorioProvavel", {"febreCalafrios": "nao", "sintomasNasaisGarganta": "dorGarganta", "sintomasGerais": "nenhum", "contatoExposicao": "nenhum"}),
    ("R30", "Baixa suspeita sem sintomas e sem exposicao", "baixaSuspeitaDeCovid", {"inicioSintomas": "semSintomas", "contatoExposicao": "nenhum", "testeCovid": "naoRealizado"}),
    ("R31", "Baixa suspeita com teste negativo e sem sintomas", "baixaSuspeitaDeCovid", {"inicioSintomas": "semSintomas", "testeCovid": "negativoRecente", "contatoExposicao": "nenhum"}),
    ("R32", "Baixa suspeita com exposicao isolada, sem sintomas", "baixaSuspeitaDeCovid", {"inicioSintomas": "semSintomas", "contatoExposicao": "aglomeracaoRecente", "febreCalafrios": "nao", "tosse": "nao"}),
    ("R33", "Baixa suspeita com teste negativo e sintomas leves inespecificos", "baixaSuspeitaDeCovid", {"testeCovid": "negativoRecente", "febreCalafrios": "nao", "tosse": "nao", "sintomasGerais": "fadigaDorCorpoCabeca", "contatoExposicao": "nenhum"}),
]


class ConsultaCovid(Fact):
    pass


class MotorTriagemCovid(KnowledgeEngine):
    def __init__(self):
        super().__init__()
        self.classificacaoTriagem = None
        self.regraAplicada = None

    @Rule(AS.consulta << ConsultaCovid())
    def analisarConsulta(self, consulta):
        respostas = dict(consulta)
        respostas.pop("__factid__", None)

        for codigo, descricao, classificacaoTriagem, condicoes in regrasTriagem:
            combinou = all(respostas.get(campo) == valor for campo, valor in condicoes.items())
            if combinou:
                self.classificacaoTriagem = classificacaoTriagem
                self.regraAplicada = f"{codigo} - {descricao}"
                self.halt()
                return


def lerOpcao(pergunta):
    print()
    print(pergunta["texto"])

    for indice, (_, rotulo) in enumerate(pergunta["opcoes"], start=1):
        print(f"{indice}. {rotulo}")

    while True:
        entrada = input("Escolha uma opcao: ").strip()

        if entrada.isdigit():
            indice = int(entrada) - 1
            if 0 <= indice < len(pergunta["opcoes"]):
                return pergunta["opcoes"][indice][0]

        print("Opcao invalida. Digite apenas o numero da resposta.")


def coletarRespostas():
    respostas = {}

    print("Sistema Especialista para Triagem Inicial de Suspeita de COVID-19")
    print("Feito por Luiz Fernando e Natan")
    print(avisoFinal)

    for pergunta in perguntas:
        respostas[pergunta["campo"]] = lerOpcao(pergunta)

    return respostas


def avaliarRespostas(respostas):
    motor = MotorTriagemCovid()
    motor.reset()
    motor.declare(ConsultaCovid(**respostas))
    motor.run()

    classificacaoTriagem = motor.classificacaoTriagem or "semClassificacao"
    regraAplicada = motor.regraAplicada

    return classificacaoTriagem, regraAplicada


def mostrarResultado(classificacaoTriagem, regraAplicada):
    print()
    if classificacaoTriagem == "semClassificacao":
        print("O sistema não conseguiu classificar.")
    else:
        print("Resultado da triagem:")
        print(rotulosClassificacao[classificacaoTriagem])

    if classificacaoTriagem == "semClassificacao":
        print("Revize respostas.")

    print(avisoFinal)



respostas = coletarRespostas()
classificacaoTriagem, regraAplicada = avaliarRespostas(respostas)
mostrarResultado(classificacaoTriagem, regraAplicada)
