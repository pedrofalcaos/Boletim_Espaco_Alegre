#!/usr/bin/env python3
"""
Seed da estrutura avaliativa do 2º SEMESTRE do Infantil 1 e Infantil 2
(Ficha de Acompanhamento do Desenvolvimento — Infantil 2 — 2º semestre,
enviada pela professora Erika).

Escopo: Infantil 1 – A/B e Infantil 2 – A/B, somente 2º semestre.
Seguro para rodar múltiplas vezes (idempotente).

O que faz:
  1. Cria os 5 campos de experiência (tópicos) com o tema "Aspectos avaliativos",
     aplicados só a Infantil 1 e 2 e só ao 2º semestre.
  2. Restringe ao 1º semestre os tópicos antigos usados apenas por Infantil 1/2
     (ex.: a estrutura padrão "Habilidade"), para que o relatório do 1º semestre
     continue igual e o do 2º semestre mostre só os novos aspectos.
     Tópicos antigos compartilhados com outras turmas (Infantil 3, 4, 5) não são
     alterados; eles aparecem em "compartilhados" no retorno, para ajuste manual
     em /admin/temas.

Uso:
    python seed_estrutura_infantil12_2sem.py
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from db_relatorio import (
    get_all_topicos, create_topico, update_topico_turmas, update_topico_semestres,
    create_tema, update_tema_turmas,
    create_subtema,
)

TURMAS_INFANTIL_1_2 = [
    "Infantil 1 – A", "Infantil 1 – B",
    "Infantil 2 – A", "Infantil 2 – B",
]
SEMESTRE = 2
NOME_TEMA = "Aspectos avaliativos"

ESTRUTURA = [
    ("O EU, O OUTRO E O NÓS", [
        "Interage com os colegas e participa de brincadeiras coletivas.",
        "Compartilha brinquedos, materiais e espaços.",
        "Demonstra afeto e atitudes de carinho nas relações interpessoais.",
        "Respeita os colegas e os combinados de convivência.",
        "Expressa sentimentos, desejos e necessidades.",
        "Demonstra atitudes de cuidado, gentileza e generosidade.",
        "Desenvolve gradativamente sua autonomia nas atividades da rotina escolar.",
    ]),
    ("CORPO, GESTOS E MOVIMENTOS", [
        "Explora diferentes possibilidades de movimentos corporais.",
        "Demonstra equilíbrio e controle nos deslocamentos.",
        "Apresenta coordenação motora ampla nas brincadeiras e atividades propostas.",
        "Desenvolve a coordenação motora fina por meio de pinturas, desenhos e colagens.",
        "Demonstra domínio progressivo dos movimentos de mãos e dedos.",
        "Utiliza diferentes instrumentos e materiais, como pincel e giz de cera, "
        "de acordo com a proposta.",
        "Reconhece e identifica partes do corpo e suas possibilidades de movimento.",
    ]),
    ("TRAÇOS, SONS, CORES E FORMAS", [
        "Demonstra interesse e participação nas experiências artísticas.",
        "Reconhece e identifica cores trabalhadas nas propostas pedagógicas.",
        "Explora diferentes materiais, texturas e suportes artísticos.",
        "Utiliza diferentes recursos para realizar pinturas, desenhos e colagens.",
        "Demonstra criatividade e espontaneidade em suas produções.",
        "Expressa ideias e percepções por meio de produções artísticas.",
        "Participa de cantigas, brincadeiras musicais e explorações sonoras.",
        "Acompanha músicas e ritmos utilizando movimentos corporais.",
    ]),
    ("ESCUTA, FALA, PENSAMENTO E IMAGINAÇÃO", [
        "Comunica-se oralmente para expressar desejos, sentimentos e necessidades.",
        "Compreende orientações e comandos simples.",
        "Apresenta ampliação progressiva do vocabulário.",
        "Demonstra interesse e atenção durante a contação de histórias.",
        "Participa de rodas de conversa e situações de diálogo.",
        "Expressa ideias, opiniões e experiências vivenciadas.",
        "Identifica e nomeia elementos presentes em histórias, imagens e situações cotidianas.",
        "Reconhece a letra inicial do próprio nome.",
        "Realiza registros espontâneos por meio de desenhos e outras representações gráficas.",
    ]),
    ("ESPAÇOS, TEMPOS, QUANTIDADES, RELAÇÕES E TRANSFORMAÇÕES", [
        "Observa e identifica características de objetos, animais e elementos da natureza.",
        "Compara objetos e elementos, percebendo semelhanças e diferenças.",
        "Identifica e classifica elementos considerando atributos como cor, tamanho e forma.",
        "Estabelece relações entre objetos e suas características.",
        "Reconhece numerais trabalhados nas propostas pedagógicas.",
        "Relaciona numerais às respectivas quantidades.",
        "Realiza contagens orais em situações cotidianas.",
        "Compreende e explora noções espaciais e conceitos como aberto e fechado.",
        "Demonstra curiosidade, interesse e iniciativa diante de novas descobertas.",
        "Participa de experiências de observação e exploração do ambiente natural.",
    ]),
]


def _eh_nosso(tp: dict) -> bool:
    return ((tp.get("turmas") or []) == TURMAS_INFANTIL_1_2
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
        update_topico_turmas(topico["id"], TURMAS_INFANTIL_1_2)
        update_topico_semestres(topico["id"], [SEMESTRE])

        tema = next((t for t in topico.get("temas", []) if t["nome"] == NOME_TEMA), None)
        if tema is None:
            tema = create_tema(NOME_TEMA, topico_id=topico["id"])
            tema["subtemas"] = []
            temas_criados += 1
        update_tema_turmas(tema["id"], TURMAS_INFANTIL_1_2)

        descricoes_existentes = {s["descricao"] for s in tema.get("subtemas", [])}
        for ordem_sub, descricao in enumerate(subtemas, start=1):
            if descricao not in descricoes_existentes:
                create_subtema(tema["id"], descricao, ordem=ordem_sub)
                subtemas_criados += 1

    # 2) Tópicos antigos de Infantil 1/2 passam a valer só no 1º semestre
    restritos_1sem = 0
    compartilhados = []
    alvo = set(TURMAS_INFANTIL_1_2)
    for tp in topicos_existentes:
        if _eh_nosso(tp) or (tp.get("semestres") or []):
            continue
        turmas = set(tp.get("turmas") or [])
        # turmas vazio = "todas as turmas" (inclui Infantil 1/2 e outras)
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
    print("  Seed - Estrutura Avaliativa 2º semestre - Infantil 1 e 2")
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
