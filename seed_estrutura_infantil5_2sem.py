#!/usr/bin/env python3
"""
Seed da estrutura avaliativa do 2º SEMESTRE do Infantil 5
(documento "Competências e habilidades — Infantil 5 — 2º semestre").

Escopo: Infantil 5 – A, somente 2º semestre.
Seguro para rodar múltiplas vezes (idempotente).

O que faz:
  1. Cria os 5 campos de experiência + "Competências gerais esperadas ao final
     do Infantil 5" (tópicos) com o tema "Competências e habilidades",
     aplicados só ao Infantil 5 e só ao 2º semestre.
  2. Restringe ao 1º semestre os tópicos antigos usados apenas pelo Infantil 5
     (estrutura de seed_estrutura_infantil5.py), para que o relatório do
     1º semestre continue igual e o do 2º semestre mostre só os novos itens.
     Tópicos antigos compartilhados com outras turmas não são alterados; eles
     aparecem em "compartilhados" no retorno, para ajuste manual em /admin/temas.

Uso:
    python seed_estrutura_infantil5_2sem.py
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from db_relatorio import (
    get_all_topicos, create_topico, update_topico_turmas, update_topico_semestres,
    create_tema, update_tema_turmas,
    create_subtema,
)

TURMAS_INFANTIL_5 = ["Infantil 5 – A"]
SEMESTRE = 2
NOME_TEMA = "Competências e habilidades"

ESTRUTURA = [
    ("O EU, O OUTRO E O NÓS", [
        "Reconheceu sua identidade, características e preferências.",
        "Desenvolveu atitudes de respeito, cooperação e solidariedade.",
        "Interagiu com colegas e adultos, estabelecendo vínculos afetivos.",
        "Compartilhou brinquedos, materiais e espaços coletivos.",
        "Respeitou regras e combinados de convivência.",
        "Demonstrou autonomia na resolução de pequenos conflitos.",
        "Reconheceu e expressou seus sentimentos e emoções.",
    ]),
    ("CORPO, GESTOS E MOVIMENTOS", [
        "Desenvolveu a coordenação motora ampla e fina.",
        "Demonstrou equilíbrio, agilidade e controle corporal.",
        "Participou de jogos, brincadeiras, danças e atividades físicas.",
        "Utilizou movimentos corporais para expressar sentimentos e ideias.",
        "Desenvolveu habilidades manuais, como recortar, pintar, desenhar, colar e modelar.",
        "Reconheceu hábitos de higiene, alimentação e cuidados com o próprio corpo.",
    ]),
    ("TRAÇOS, SONS, CORES E FORMAS", [
        "Explorou diferentes materiais, cores, texturas e formas.",
        "Expressou ideias e sentimentos por meio de desenhos, pinturas e produções artísticas.",
        "Reconheceu e explorou sons, ritmos e melodias.",
        "Participou de atividades musicais e manifestações culturais.",
        "Desenvolveu a criatividade e a imaginação.",
        "Identificou e nomeou cores e formas geométricas.",
        "Valorizou suas produções e as dos colegas.",
    ]),
    ("ESCUTA, FALA, PENSAMENTO E IMAGINAÇÃO", [
        "Expressou ideias, desejos, sentimentos e opiniões com clareza.",
        "Ampliou o vocabulário e desenvolveu a oralidade.",
        "Participou de conversas, relatos e rodas de histórias.",
        "Ouviu e compreendeu histórias, contos e diferentes gêneros textuais.",
        "Reconheceu o próprio nome e identificou letras do alfabeto.",
        "Reconheceu letras e percebeu seus sons.",
        "Demonstrou interesse pela leitura e pela escrita.",
        "Realizou tentativas de escrita espontânea.",
        "Identificou rimas e percebeu sons iniciais das palavras.",
        "Recontou histórias e criou narrativas.",
    ]),
    ("ESPAÇOS, TEMPOS, QUANTIDADES, RELAÇÕES E TRANSFORMAÇÕES", [
        "Reconheceu e utilizou os números em situações do cotidiano.",
        "Realizou contagem oral e relacionou números às quantidades.",
        "Identificou e comparou quantidades: mais, menos e igual.",
        "Reconheceu formas geométricas e explorou suas características.",
        "Identificou conceitos de localização: dentro, fora, em cima, embaixo, perto e longe.",
        "Compreendeu noções de tempo: ontem, hoje, amanhã, dia e noite.",
        "Comparou objetos quanto ao tamanho, peso, comprimento e capacidade.",
        "Identificou sequências e padrões.",
        "Explorou situações simples de adição e subtração por meio de brincadeiras "
        "e materiais concretos.",
        "Observou a natureza e compreendeu a importância de cuidar do meio ambiente.",
    ]),
    ("COMPETÊNCIAS GERAIS ESPERADAS AO FINAL DO INFANTIL 5", [
        "Demonstrou maior autonomia nas atividades diárias.",
        "Comunicou-se e expressou suas ideias e opiniões.",
        "Conviveu e interagiu respeitando as diferenças.",
        "Participou de atividades individuais e coletivas.",
        "Desenvolveu a coordenação motora e a criatividade.",
        "Reconheceu letras, números, cores e formas.",
        "Demonstrou interesse pela leitura e pela escrita.",
        "Realizou contagens e reconheceu quantidades.",
        "Resolveu situações-problema simples com auxílio de estratégias próprias.",
        "Demonstrou curiosidade, iniciativa e interesse em aprender.",
    ]),
]


def _eh_nosso(tp: dict) -> bool:
    return ((tp.get("turmas") or []) == TURMAS_INFANTIL_5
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
        update_topico_turmas(topico["id"], TURMAS_INFANTIL_5)
        update_topico_semestres(topico["id"], [SEMESTRE])

        tema = next((t for t in topico.get("temas", []) if t["nome"] == NOME_TEMA), None)
        if tema is None:
            tema = create_tema(NOME_TEMA, topico_id=topico["id"])
            tema["subtemas"] = []
            temas_criados += 1
        update_tema_turmas(tema["id"], TURMAS_INFANTIL_5)

        descricoes_existentes = {s["descricao"] for s in tema.get("subtemas", [])}
        for ordem_sub, descricao in enumerate(subtemas, start=1):
            if descricao not in descricoes_existentes:
                create_subtema(tema["id"], descricao, ordem=ordem_sub)
                subtemas_criados += 1

    # 2) Tópicos antigos do Infantil 5 passam a valer só no 1º semestre
    restritos_1sem = 0
    compartilhados = []
    alvo = set(TURMAS_INFANTIL_5)
    for tp in topicos_existentes:
        if _eh_nosso(tp) or (tp.get("semestres") or []):
            continue
        turmas = set(tp.get("turmas") or [])
        # turmas vazio = "todas as turmas" (inclui Infantil 5 e outras)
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
    print("  Seed - Estrutura Avaliativa 2º semestre - Infantil 5")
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
