#!/usr/bin/env python3
"""
Seed da estrutura avaliativa do 2º SEMESTRE do Infantil 3
(documento "Competências e habilidades — Infantil 3 — 2º semestre").

Escopo: Infantil 3 – A e B, somente 2º semestre.
Seguro para rodar múltiplas vezes (idempotente).

O que faz:
  1. Cria os 5 campos de experiência + "Competências gerais esperadas ao final
     do Infantil 3" (tópicos) com o tema "Competências e habilidades",
     aplicados só ao Infantil 3 e só ao 2º semestre.
  2. Restringe ao 1º semestre os tópicos antigos usados apenas pelo Infantil 3
     (estrutura de seed_estrutura_infantil3.py), para que o relatório do
     1º semestre continue igual e o do 2º semestre mostre só os novos itens.
     Tópicos antigos compartilhados com outras turmas não são alterados; eles
     aparecem em "compartilhados" no retorno, para ajuste manual em /admin/temas.

Uso:
    python seed_estrutura_infantil3_2sem.py
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from db_relatorio import (
    get_all_topicos, create_topico, update_topico_turmas, update_topico_semestres,
    create_tema, update_tema_turmas,
    create_subtema,
)

TURMAS_INFANTIL_3 = ["Infantil 3 – A", "Infantil 3 – B"]
SEMESTRE = 2
NOME_TEMA = "Competências e habilidades"

ESTRUTURA = [
    ("O EU, O OUTRO E O NÓS", [
        "Reconheceu a si mesmo, seu nome e suas características pessoais.",
        "Desenvolveu a identidade e a autoestima.",
        "Interagiu com outras crianças e adultos.",
        "Participou de brincadeiras e atividades coletivas.",
        "Aprendeu a compartilhar brinquedos e materiais.",
        "Desenvolveu atitudes de carinho, respeito e cooperação.",
        "Expressou sentimentos, desejos e emoções.",
        "Compreendeu e respeitou regras e combinados simples.",
        "Desenvolveu gradativamente a autonomia nas atividades diárias.",
    ]),
    ("CORPO, GESTOS E MOVIMENTOS", [
        "Explorou os movimentos do corpo por meio de brincadeiras e atividades lúdicas.",
        "Desenvolveu a coordenação motora ampla, realizando movimentos como correr, "
        "pular, saltar e dançar.",
        "Desenvolveu o equilíbrio e a orientação espacial.",
        "Explorou movimentos de mãos e dedos em atividades de encaixe, pintura, "
        "rasgadura e modelagem.",
        "Desenvolveu a coordenação motora fina.",
        "Reconheceu as partes do corpo e suas possibilidades de movimento.",
        "Participou de brincadeiras que envolveram gestos e expressões corporais.",
        "Desenvolveu hábitos de higiene e cuidados pessoais.",
    ]),
    ("TRAÇOS, SONS, CORES E FORMAS", [
        "Reconheceu e identificou cores em objetos e elementos do cotidiano.",
        "Explorou diferentes materiais, texturas e formas.",
        "Desenvolveu a expressão artística por meio de desenhos, pinturas e colagens.",
        "Experimentou diferentes materiais e técnicas de criação.",
        "Identificou e explorou sons produzidos pelo corpo e por objetos.",
        "Participou de músicas, cantigas de roda e brincadeiras cantadas.",
        "Desenvolveu a percepção visual, auditiva e sensorial.",
        "Estimulou a criatividade e a imaginação.",
        "Reconheceu e explorou formas geométricas simples.",
    ]),
    ("ESCUTA, FALA, PENSAMENTO E IMAGINAÇÃO", [
        "Ampliou gradativamente o vocabulário.",
        "Desenvolveu a linguagem oral e a comunicação.",
        "Expressou desejos, sentimentos e necessidades.",
        "Participou de rodas de conversa e momentos de contação de histórias.",
        "Ouviu e compreendeu histórias, músicas e pequenos relatos.",
        "Reconheceu o próprio nome.",
        "Identificou imagens e personagens em livros e histórias.",
        "Desenvolveu o interesse por livros e materiais impressos.",
        "Nomeou objetos, pessoas, animais e elementos do cotidiano.",
        "Estimulou a imaginação por meio de brincadeiras simbólicas e faz de conta.",
    ]),
    ("ESPAÇOS, TEMPOS, QUANTIDADES, RELAÇÕES E TRANSFORMAÇÕES", [
        "Explorou noções de quantidade: muito, pouco, mais e menos.",
        "Identificou e reconheceu alguns números em situações do cotidiano.",
        "Realizou pequenas contagens com apoio de objetos e materiais concretos.",
        "Reconheceu cores, tamanhos e formas.",
        "Explorou noções espaciais: dentro, fora, em cima, embaixo, perto e longe.",
        "Desenvolveu noções temporais relacionadas à rotina: dia e noite, antes e depois.",
        "Comparou objetos quanto ao tamanho, forma e quantidade.",
        "Observou elementos da natureza e suas características.",
        "Identificou animais, plantas e fenômenos naturais.",
        "Desenvolveu atitudes de cuidado com o ambiente.",
    ]),
    ("COMPETÊNCIAS GERAIS ESPERADAS AO FINAL DO INFANTIL 3", [
        "Reconheceu a si mesmo e aos colegas.",
        "Interagiu e socializou com outras crianças e adultos.",
        "Expressou desejos, sentimentos e necessidades por meio da fala e de gestos.",
        "Desenvolveu a autonomia nos momentos de alimentação, higiene e organização.",
        "Reconheceu algumas cores e formas.",
        "Explorou números e pequenas quantidades.",
        "Participou de músicas, histórias e brincadeiras.",
        "Desenvolveu a coordenação motora ampla e fina.",
        "Explorou diferentes materiais e experiências sensoriais.",
        "Demonstrou curiosidade, criatividade e interesse pelas descobertas.",
        "Compreendeu e participou da rotina escolar.",
    ]),
]


def _eh_nosso(tp: dict) -> bool:
    return ((tp.get("turmas") or []) == TURMAS_INFANTIL_3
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
        update_topico_turmas(topico["id"], TURMAS_INFANTIL_3)
        update_topico_semestres(topico["id"], [SEMESTRE])

        tema = next((t for t in topico.get("temas", []) if t["nome"] == NOME_TEMA), None)
        if tema is None:
            tema = create_tema(NOME_TEMA, topico_id=topico["id"])
            tema["subtemas"] = []
            temas_criados += 1
        update_tema_turmas(tema["id"], TURMAS_INFANTIL_3)

        descricoes_existentes = {s["descricao"] for s in tema.get("subtemas", [])}
        for ordem_sub, descricao in enumerate(subtemas, start=1):
            if descricao not in descricoes_existentes:
                create_subtema(tema["id"], descricao, ordem=ordem_sub)
                subtemas_criados += 1

    # 2) Tópicos antigos do Infantil 3 passam a valer só no 1º semestre
    restritos_1sem = 0
    compartilhados = []
    alvo = set(TURMAS_INFANTIL_3)
    for tp in topicos_existentes:
        if _eh_nosso(tp) or (tp.get("semestres") or []):
            continue
        turmas = set(tp.get("turmas") or [])
        # turmas vazio = "todas as turmas" (inclui Infantil 3 e outras)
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
    print("  Seed - Estrutura Avaliativa 2º semestre - Infantil 3")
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
