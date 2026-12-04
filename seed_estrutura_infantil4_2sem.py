#!/usr/bin/env python3
"""
Seed da estrutura avaliativa do 2º SEMESTRE do Infantil 4
(documento "Competências e habilidades — Infantil 4 — 2º semestre").

Escopo: Infantil 4 – A e B, somente 2º semestre.
Seguro para rodar múltiplas vezes (idempotente).

O que faz:
  1. Cria os 5 campos de experiência + "Competências gerais esperadas ao final
     do Infantil 4" (tópicos) com o tema "Competências e habilidades",
     aplicados só ao Infantil 4 e só ao 2º semestre.
  2. Restringe ao 1º semestre os tópicos antigos usados apenas pelo Infantil 4
     (estrutura de seed_estrutura_infantil4.py), para que o relatório do
     1º semestre continue igual e o do 2º semestre mostre só os novos itens.
     Tópicos antigos compartilhados com outras turmas não são alterados; eles
     aparecem em "compartilhados" no retorno, para ajuste manual em /admin/temas.

Uso:
    python seed_estrutura_infantil4_2sem.py
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from db_relatorio import (
    get_all_topicos, create_topico, update_topico_turmas, update_topico_semestres,
    create_tema, update_tema_turmas,
    create_subtema,
)

TURMAS_INFANTIL_4 = ["Infantil 4 – A", "Infantil 4 – B"]
SEMESTRE = 2
NOME_TEMA = "Competências e habilidades"

ESTRUTURA = [
    ("O EU, O OUTRO E O NÓS", [
        "Reconheceu sua identidade, características pessoais e preferências.",
        "Desenvolveu a autoestima e a confiança em suas capacidades.",
        "Interagiu com colegas e adultos, estabelecendo relações de amizade e respeito.",
        "Compartilhou brinquedos, materiais e espaços.",
        "Respeitou regras e combinados da sala de aula.",
        "Expressou sentimentos, desejos e emoções.",
        "Desenvolveu atitudes de cooperação, solidariedade e cuidado com o próximo.",
        "Demonstrou progressiva autonomia nas atividades da rotina escolar.",
    ]),
    ("CORPO, GESTOS E MOVIMENTOS", [
        "Desenvolveu a coordenação motora ampla e fina.",
        "Explorou movimentos como correr, pular, saltar, dançar e equilibrar-se.",
        "Participou de jogos, brincadeiras e atividades corporais.",
        "Desenvolveu habilidades manuais por meio de pinturas, desenhos, recortes, "
        "colagens e modelagens.",
        "Reconheceu as possibilidades e os limites do próprio corpo.",
        "Desenvolveu hábitos de higiene e cuidados pessoais.",
        "Utilizou gestos e movimentos para expressar sentimentos e ideias.",
    ]),
    ("TRAÇOS, SONS, CORES E FORMAS", [
        "Identificou e nomeou cores primárias e secundárias.",
        "Reconheceu e explorou diferentes formas geométricas.",
        "Explorou texturas, materiais e diferentes técnicas artísticas.",
        "Desenvolveu a criatividade e a imaginação por meio de desenhos e pinturas.",
        "Reconheceu e produziu diferentes sons e ritmos.",
        "Participou de músicas, cantigas, danças e brincadeiras cantadas.",
        "Desenvolveu a percepção visual e auditiva.",
        "Valorizou suas produções artísticas e as dos colegas.",
    ]),
    ("ESCUTA, FALA, PENSAMENTO E IMAGINAÇÃO", [
        "Ampliou o vocabulário e desenvolveu a linguagem oral.",
        "Expressou desejos, sentimentos, ideias e opiniões.",
        "Participou de rodas de conversa, diálogos e relatos de experiências.",
        "Ouviu e compreendeu histórias, contos, poemas e músicas.",
        "Recontou histórias com auxílio de imagens e da memória.",
        "Reconheceu o próprio nome e identificou algumas letras do alfabeto.",
        "Demonstrou interesse por livros e diferentes portadores textuais.",
        "Identificou letras iniciais de palavras conhecidas.",
        "Realizou tentativas de escrita espontânea.",
        "Desenvolveu a imaginação e a criatividade na construção de histórias.",
    ]),
    ("ESPAÇOS, TEMPOS, QUANTIDADES, RELAÇÕES E TRANSFORMAÇÕES", [
        "Reconheceu os números e realizou contagens orais.",
        "Relacionou números às respectivas quantidades em situações cotidianas.",
        "Identificou e comparou quantidades: muito, pouco, mais e menos.",
        "Reconheceu formas geométricas básicas.",
        "Identificou conceitos espaciais: dentro, fora, em cima, embaixo, perto e longe.",
        "Desenvolveu noções temporais: dia, noite, ontem, hoje e amanhã.",
        "Comparou objetos quanto ao tamanho, forma, peso e comprimento.",
        "Identificou e organizou sequências simples.",
        "Observou elementos da natureza e suas transformações.",
        "Desenvolveu atitudes de cuidado e preservação do meio ambiente.",
    ]),
    ("COMPETÊNCIAS GERAIS ESPERADAS AO FINAL DO INFANTIL 4", [
        "Reconheceu sua identidade e valorizou suas características.",
        "Interagiu e conviveu de maneira respeitosa com outras crianças e adultos.",
        "Expressou-se oralmente com maior clareza e segurança.",
        "Demonstrou autonomia nos momentos de alimentação, higiene e organização.",
        "Reconheceu o próprio nome e algumas letras do alfabeto.",
        "Identificou cores, formas geométricas e números.",
        "Realizou contagens e reconheceu pequenas quantidades.",
        "Desenvolveu a coordenação motora fina e ampla.",
        "Participou de brincadeiras e atividades coletivas.",
        "Demonstrou curiosidade, criatividade e interesse pelas descobertas.",
    ]),
]


def _eh_nosso(tp: dict) -> bool:
    return ((tp.get("turmas") or []) == TURMAS_INFANTIL_4
            and (tp.get("semestres") or []) == [SEMESTRE])


def run_seed() -> dict:
    """
    Executa o seed de forma idempotente.
    Retorna contadores para exibição no admin.
    """
    topicos_existentes = [tp for tp in get_all_topicos() if tp.get("id") is not None]

    topicos_criados = 0
    temas_criados = 0
    subtemas_criados = 0

    # 1) Novos tópicos do 2º semestre (casa por nome + turmas + semestre)
    for ordem, (nome_topico, subtemas) in enumerate(ESTRUTURA, start=1):
        topico = next(
            (tp for tp in topicos_existentes if tp["nome"] == nome_topico and _eh_nosso(tp)),
            None,
        )
        if topico is None:
            topico = create_topico(nome_topico, ordem=ordem)
            topico["temas"] = []
            topicos_criados += 1
        update_topico_turmas(topico["id"], TURMAS_INFANTIL_4)
        update_topico_semestres(topico["id"], [SEMESTRE])

        tema = next((t for t in topico.get("temas", []) if t["nome"] == NOME_TEMA), None)
        if tema is None:
            tema = create_tema(NOME_TEMA, topico_id=topico["id"])
            tema["subtemas"] = []
            temas_criados += 1
        update_tema_turmas(tema["id"], TURMAS_INFANTIL_4)

        descricoes_existentes = {s["descricao"] for s in tema.get("subtemas", [])}
        for ordem_sub, descricao in enumerate(subtemas, start=1):
            if descricao not in descricoes_existentes:
                create_subtema(tema["id"], descricao, ordem=ordem_sub)
                subtemas_criados += 1

    # 2) Tópicos antigos do Infantil 4 passam a valer só no 1º semestre
    restritos_1sem = 0
    compartilhados = []
    alvo = set(TURMAS_INFANTIL_4)
    for tp in topicos_existentes:
        if _eh_nosso(tp) or (tp.get("semestres") or []):
            continue
        turmas = set(tp.get("turmas") or [])
        # turmas vazio = "todas as turmas" (inclui Infantil 4 e outras)
        if turmas and not (turmas & alvo):
            continue
        if turmas and turmas <= alvo:
            update_topico_semestres(tp["id"], [1])
            restritos_1sem += 1
        else:
            compartilhados.append(tp["nome"])

    return {
        "topicos": topicos_criados,
        "temas": temas_criados,
        "subtemas": subtemas_criados,
        "restritos_1sem": restritos_1sem,
        "compartilhados": compartilhados,
    }


def main():
    print("=" * 64)
    print("  Seed - Estrutura Avaliativa 2º semestre - Infantil 4")
    print("=" * 64)
    result = run_seed()
    print(f"  Tópicos criados:  {result['topicos']}")
    print(f"  Temas criados:    {result['temas']}")
    print(f"  Subtemas criados: {result['subtemas']}")
    print(f"  Tópicos antigos restritos ao 1º semestre: {result['restritos_1sem']}")
    if result["compartilhados"]:
        print("  ATENÇÃO: tópicos antigos compartilhados com outras turmas (não alterados):")
        for nome in result["compartilhados"]:
            print(f"    - {nome}")
    print("=" * 64)


if __name__ == "__main__":
    main()
