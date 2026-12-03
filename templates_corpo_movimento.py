"""Páginas do Relatório de Corpo e Movimento (área da professora, admin e impressão)."""
from html import escape
from urllib.parse import quote
from templates import page_shell, sidebar_nav, admin_nav
from design_system import FONTS_LINK, avatar_iniciais

CM_NAV_ITEMS = [
    ("turmas", "/professora/corpo-movimento", "🤸 Corpo e Movimento"),
    ("senha",  "/professora/trocar-senha",   "🔑 Trocar Senha"),
]

_STATUS = {
    "pendente":     ("#b52222", "#fef2f2", "#fecaca", "Pendente"),
    "em_andamento": ("#c25b0d", "#fef0e4", "#f8d4a8", "Em andamento"),
    "concluido":    ("#0a7c3e", "#e3f5ec", "#a8ddc0", "Concluído"),
}

_BTN_AZ = ("font-family:'Nunito',sans-serif;font-size:13px;font-weight:900;background:#2b3990;color:#fff;"
           "border:none;border-radius:9px;padding:10px 22px;cursor:pointer;display:inline-block;")
_BTN_CINZA = ("font-family:'Nunito',sans-serif;font-size:13px;font-weight:700;background:#f7f7f5;color:#666;"
              "border:1px solid #dcdcd8;border-radius:9px;padding:9px 18px;cursor:pointer;display:inline-block;")
_BTN_VERDE = ("font-family:'Nunito',sans-serif;font-size:13px;font-weight:900;background:#0a7c3e;color:#fff;"
              "border:none;border-radius:9px;padding:10px 22px;cursor:pointer;display:inline-block;")


def _badge(status: str) -> str:
    cor, bg, borda, label = _STATUS.get(status, _STATUS["pendente"])
    return (f'<span style="background:{bg};border:1px solid {borda};color:{cor};font-size:11px;'
            f'font-weight:800;padding:3px 11px;border-radius:20px;white-space:nowrap;">{label}</span>')


def _aviso(msg: str = "", erro: str = "") -> str:
    if erro:
        return (f'<div style="background:#fef2f2;border:1px solid #fecaca;border-radius:10px;padding:11px 16px;'
                f'margin-bottom:16px;font-size:13px;color:#b52222;font-weight:700;">✖ {escape(erro)}</div>')
    if msg:
        return (f'<div style="background:#e3f5ec;border:1px solid #a8ddc0;border-radius:10px;padding:11px 16px;'
                f'margin-bottom:16px;font-size:13px;color:#0a7c3e;font-weight:700;">✔ {escape(msg)}</div>')
    return ""


def _abas_semestre(base: str, semestre: int, extra_qs: str = "") -> str:
    html = '<div style="display:flex;gap:8px;margin-bottom:18px;flex-wrap:wrap;">'
    for s in (1, 2):
        ativo = s == semestre
        estilo = (f"background:{'#2b3990' if ativo else '#fff'};color:{'#fff' if ativo else '#2b3990'};"
                  "border:1.5px solid #2b3990;font-size:13px;font-weight:800;padding:7px 18px;border-radius:999px;")
        html += f'<a href="{base}?semestre={s}{extra_qs}" style="{estilo}">{s}º semestre</a>'
    return html + "</div>"


def _cabecalho(nome: str, subtitulo: str) -> str:
    return f"""
  <div style="background:#2b3990;border-radius:16px;padding:22px 26px;margin-bottom:20px;
              display:flex;align-items:center;gap:16px;flex-wrap:wrap;border-bottom:4px solid #f7d800;">
    {avatar_iniciais(nome, size=46)}
    <div style="flex:1;">
      <div style="font-family:'Fredoka One',cursive;font-size:21px;color:#fff;">Olá, {escape(nome)}! 🤸</div>
      <div style="font-size:12px;color:#b0b8e8;margin-top:3px;">{subtitulo}</div>
    </div>
  </div>"""


# ════════════════════════════════════════════════════════════════════════
#  PAINEL DA PROFESSORA DE CORPO E MOVIMENTO
# ════════════════════════════════════════════════════════════════════════

def cm_dashboard_page(user: dict, semestre: int, turmas: list, msg: str = "") -> str:
    """turmas: [{turma, total, pendentes, andamento, concluidos}]"""
    nome = user.get("nome", "Professora")
    if not turmas:
        cards = ('<div class="gcard" style="text-align:center;color:#888;font-size:14px;">'
                 'Nenhum aluno do Infantil 1 ao 5 cadastrado ainda.</div>')
    else:
        cards = '<div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:14px;">'
        for t in turmas:
            pct = int(t["concluidos"] / t["total"] * 100) if t["total"] else 0
            href = f"/professora/corpo-movimento/turma/{quote(t['turma'], safe='')}?semestre={semestre}"
            cards += f"""
<div style="background:#fff;border-radius:14px;padding:18px 20px;box-shadow:0 2px 12px rgba(0,0,0,.08);display:flex;flex-direction:column;">
  <div style="font-family:'Fredoka One',cursive;font-size:17px;color:#2b3990;">{escape(t['turma'])}</div>
  <div style="font-size:11px;color:#999;margin-top:2px;">{t['total']} aluno(s)</div>
  <div style="margin:12px 0 10px;">
    <div style="display:flex;justify-content:space-between;font-size:10px;font-weight:800;text-transform:uppercase;color:#aaa;margin-bottom:5px;">
      <span>Relatórios concluídos</span><span>{t['concluidos']}/{t['total']}</span></div>
    <div style="background:#f0f0ee;border-radius:6px;height:8px;overflow:hidden;">
      <div style="height:100%;width:{pct}%;background:#0a7c3e;"></div></div>
    <div style="display:flex;gap:10px;margin-top:8px;flex-wrap:wrap;font-size:11px;font-weight:700;">
      <span style="color:#b52222;">{t['pendentes']} pendente(s)</span>
      <span style="color:#c25b0d;">{t['andamento']} em andamento</span></div>
  </div>
  <a href="{href}" style="margin-top:auto;{_BTN_AZ}text-align:center;padding:9px 0;">Ver alunos →</a>
</div>"""
        cards += "</div>"

    total = sum(t["total"] for t in turmas)
    body = f"""
{sidebar_nav(CM_NAV_ITEMS, 'turmas', '/professora/logout')}
<div style="max-width:960px;margin:0 auto;padding:24px 16px;">
  {_cabecalho(nome, f"Relatório de Corpo e Movimento · Infantil 1 ao 5 · {total} aluno(s)")}
  {_aviso(msg)}
  {_abas_semestre('/professora/corpo-movimento', semestre)}
  {cards}
</div>"""
    return page_shell("Corpo e Movimento — Escola Espaço Alegre", body)


def cm_turma_page(user: dict, turma: str, semestre: int, alunos: list, msg: str = "") -> str:
    """alunos: [{matricula, nome, status}]"""
    linhas = ""
    for a in alunos:
        href = f"/professora/corpo-movimento/relatorio/{quote(a['matricula'], safe='')}/{semestre}"
        rotulo = {"concluido": "Ver", "em_andamento": "Continuar"}.get(a["status"], "Preencher")
        linhas += f"""
<tr style="border-bottom:1px solid #f0f0ee;">
  <td style="padding:11px 10px;font-weight:700;color:#2b3990;">{escape(a['nome'])}</td>
  <td style="padding:11px 10px;">{_badge(a['status'])}</td>
  <td style="padding:11px 10px;text-align:right;white-space:nowrap;">
    <a href="{href}" style="background:#e8eaf8;color:#2b3990;font-size:12px;font-weight:800;padding:6px 14px;border-radius:7px;">{rotulo}</a>
  </td>
</tr>"""
    if not linhas:
        linhas = '<tr><td colspan="3" style="padding:20px;text-align:center;color:#aaa;">Nenhum aluno nesta turma.</td></tr>'
    turma_q = quote(turma, safe="")
    body = f"""
{sidebar_nav(CM_NAV_ITEMS, 'turmas', '/professora/logout')}
<div style="max-width:960px;margin:0 auto;padding:24px 16px;">
  <a href="/professora/corpo-movimento?semestre={semestre}" style="font-size:12px;font-weight:800;color:#2b3990;">← Todas as turmas</a>
  <h1 style="font-family:'Fredoka One',cursive;font-size:22px;color:#2b3990;margin:10px 0 4px;">{escape(turma)}</h1>
  <p style="font-size:12px;color:#888;margin-bottom:14px;">Relatório de Corpo e Movimento · {semestre}º semestre</p>
  {_aviso(msg)}
  {_abas_semestre('/professora/corpo-movimento/turma/' + turma_q, semestre)}
  <div class="gcard" style="overflow-x:auto;">
    <table style="width:100%;border-collapse:collapse;font-size:13px;">
      <tr style="background:#e8eaf8;font-size:10px;font-weight:800;text-transform:uppercase;letter-spacing:.5px;color:#2b3990;">
        <th style="padding:9px 10px;text-align:left;">Aluno</th><th style="padding:9px 10px;text-align:left;">Status</th><th></th></tr>
      {linhas}
    </table>
    <div style="margin-top:14px;text-align:right;">
      <a href="/professora/corpo-movimento/imprimir-turma?turma={turma_q}&semestre={semestre}" target="_blank" style="{_BTN_CINZA}">🖨️ Imprimir relatórios concluídos da turma</a>
    </div>
  </div>
</div>"""
    return page_shell(f"{turma} — Corpo e Movimento", body)


_FORM_CSS = """
.cm-item{padding:12px 0;border-bottom:1px solid #f0f0ee;}
.cm-item:last-child{border-bottom:none;}
.cm-rot{font-size:14px;font-weight:800;color:#333;margin-bottom:8px;}
.cm-ops{display:flex;flex-wrap:wrap;gap:8px;}
.cm-op input{position:absolute;opacity:0;pointer-events:none;}
.cm-op span{display:inline-block;font-size:12.5px;font-weight:800;color:#2b3990;background:#fff;
  border:1.5px solid #c8cdee;border-radius:999px;padding:7px 14px;cursor:pointer;user-select:none;}
.cm-op input:checked + span{background:#2b3990;color:#fff;border-color:#2b3990;}
.cm-op input:focus-visible + span{outline:3px solid #f7d800;}
.cm-op input:disabled + span{cursor:default;opacity:.85;}
.cm-falta .cm-rot{color:#b52222;}
@media (max-width:600px){.cm-op span{padding:8px 12px;}}
"""


def cm_form_page(user: dict, aluno: dict, matricula: str, semestre: int, rel: dict, ficha: list,
                 msg: str = "", erro: str = "", somente_leitura: bool = False, faltando: list | None = None) -> str:
    resp = rel.get("respostas") or {}
    faltando = set(faltando or [])
    dis = "disabled" if somente_leitura else ""
    secoes = ""
    for sec in ficha:
        itens = ""
        for it in sec["itens"]:
            ops = "".join(
                f'<label class="cm-op"><input type="radio" name="item_{it["chave"]}" value="{v}" '
                f'{"checked" if resp.get(it["chave"]) == v else ""} {dis}><span>{escape(lbl)}</span></label>'
                for v, lbl in it["opcoes"])
            cls = "cm-item cm-falta" if it["rotulo"] in faltando else "cm-item"
            itens += f'<div class="{cls}"><div class="cm-rot">{escape(it["rotulo"])}</div><div class="cm-ops">{ops}</div></div>'
        secoes += f"""
<div class="gcard" style="margin-bottom:14px;">
  <div style="font-family:'Fredoka One',cursive;font-size:16px;color:#2b3990;border-bottom:2px solid #f7d800;padding-bottom:6px;margin-bottom:4px;">{escape(sec['titulo'])}</div>
  {itens}
</div>"""

    comentario = escape(rel.get("comentario") or "")
    comentario_card = f"""
<div class="gcard" style="margin-bottom:14px;">
  <div style="font-family:'Fredoka One',cursive;font-size:16px;color:#2b3990;border-bottom:2px solid #f7d800;padding-bottom:6px;margin-bottom:10px;">Comentário da professora</div>
  <textarea name="comentario" rows="6" maxlength="4000" {"readonly" if somente_leitura else ""}
    placeholder="Escreva aqui suas observações sobre o desenvolvimento da criança nas aulas de Corpo e Movimento."
    style="width:100%;font-family:'Nunito',sans-serif;font-size:14px;line-height:1.55;color:#333;padding:12px 14px;
           border:1.5px solid #c8c8c4;border-radius:10px;resize:vertical;">{comentario}</textarea>
</div>"""

    imprimir = (f'<a href="/professora/corpo-movimento/imprimir/{quote(matricula, safe="")}/{semestre}" target="_blank" '
                f'style="{_BTN_CINZA}">🖨️ Imprimir</a>')
    if somente_leitura:
        acoes = f"""
<div class="gcard" style="display:flex;gap:10px;align-items:center;flex-wrap:wrap;">
  <div style="flex:1;font-size:12px;color:#666;min-width:200px;">Relatório concluído. Para corrigir algo, peça à coordenação para reabrir.</div>
  {imprimir}
</div>"""
    else:
        acoes = f"""
<div class="gcard" style="display:flex;gap:10px;align-items:center;flex-wrap:wrap;">
  <button type="submit" name="acao" value="rascunho" style="{_BTN_AZ}">💾 Salvar rascunho</button>
  <button type="submit" name="acao" value="concluir" style="{_BTN_VERDE}"
    onclick="return confirm('Concluir o relatório? Depois disso só a coordenação pode reabrir.');">✔ Concluir relatório</button>
  {imprimir if rel.get('status') != 'pendente' else ''}
</div>"""

    turma = aluno.get("turma", "")
    voltar = f"/professora/corpo-movimento/turma/{quote(turma, safe='')}?semestre={semestre}"
    action = f"/professora/corpo-movimento/relatorio/{quote(matricula, safe='')}/{semestre}/salvar"
    body = f"""
{sidebar_nav(CM_NAV_ITEMS, 'turmas', '/professora/logout')}
<div style="max-width:820px;margin:0 auto;padding:24px 16px;">
  <a href="{voltar}" style="font-size:12px;font-weight:800;color:#2b3990;">← {escape(turma)}</a>
  <div class="gcard" style="margin:10px 0 14px;">
    <div style="display:flex;align-items:center;gap:10px;flex-wrap:wrap;">
      <div style="flex:1;min-width:200px;">
        <div style="font-size:10px;font-weight:800;text-transform:uppercase;letter-spacing:.6px;color:#aaa;">Relatório de Corpo e Movimento · {semestre}º semestre</div>
        <div style="font-family:'Fredoka One',cursive;font-size:21px;color:#2b3990;margin-top:2px;">{escape(aluno.get('nome', ''))}</div>
        <div style="font-size:12px;color:#888;margin-top:2px;">{escape(turma)}</div>
      </div>
      {_badge(rel.get('status', 'pendente'))}
    </div>
  </div>
  {_aviso(msg, erro)}
  <form method="POST" action="{action}">
    {secoes}
    {comentario_card}
    {acoes}
  </form>
</div>"""
    return page_shell(f"{aluno.get('nome', '')} — Corpo e Movimento", body, extra_head=_FORM_CSS)


# ════════════════════════════════════════════════════════════════════════
#  ADMIN / COORDENAÇÃO
# ════════════════════════════════════════════════════════════════════════

def admin_cm_page(semestre: int, turmas: list, staff_only: bool = False, msg: str = "", erro: str = "") -> str:
    """turmas: [{turma, alunos: [{matricula, nome, status, professora_nome, atualizado_em}]}]"""
    blocos = ""
    tot = {"pendente": 0, "em_andamento": 0, "concluido": 0}
    for t in turmas:
        linhas = ""
        for a in t["alunos"]:
            tot[a["status"]] = tot.get(a["status"], 0) + 1
            mat_q = quote(a["matricula"], safe="")
            ver = (f'<a href="/admin/corpo-movimento/imprimir/{mat_q}/{semestre}" target="_blank" '
                   f'style="background:#e8eaf8;color:#2b3990;font-size:11px;font-weight:800;padding:5px 12px;border-radius:7px;">Ver / imprimir</a>'
                   if a["status"] != "pendente" else "")
            reabrir = (f'<form method="POST" action="/admin/corpo-movimento/reabrir/{mat_q}/{semestre}" style="display:inline;" '
                       f'onsubmit="return confirm(\'Reabrir para a professora corrigir?\');">'
                       f'<button type="submit" style="background:#fef0e4;color:#c25b0d;border:1px solid #f8d4a8;font-size:11px;'
                       f'font-weight:800;padding:4px 11px;border-radius:7px;cursor:pointer;">Reabrir</button></form>'
                       if a["status"] == "concluido" else "")
            quem = escape(a.get("professora_nome") or "")
            linhas += f"""
<tr style="border-bottom:1px solid #f0f0ee;">
  <td style="padding:9px 8px;font-weight:700;color:#2b3990;">{escape(a['nome'])}</td>
  <td style="padding:9px 8px;">{_badge(a['status'])}</td>
  <td style="padding:9px 8px;font-size:11px;color:#888;">{quem}</td>
  <td style="padding:9px 8px;text-align:right;white-space:nowrap;"><span style="display:inline-flex;gap:6px;align-items:center;">{ver}{reabrir}</span></td>
</tr>"""
        turma_q = quote(t["turma"], safe="")
        blocos += f"""
<div class="gcard" style="margin-bottom:14px;overflow-x:auto;">
  <div style="display:flex;align-items:center;gap:10px;margin-bottom:8px;flex-wrap:wrap;">
    <div style="flex:1;font-family:'Fredoka One',cursive;font-size:17px;color:#2b3990;">{escape(t['turma'])}</div>
    <a href="/admin/corpo-movimento/imprimir-turma?turma={turma_q}&semestre={semestre}" target="_blank" style="{_BTN_CINZA}font-size:12px;padding:6px 14px;">🖨️ Imprimir concluídos</a>
  </div>
  <table style="width:100%;border-collapse:collapse;font-size:13px;">{linhas}</table>
</div>"""
    if not blocos:
        blocos = '<div class="gcard" style="text-align:center;color:#888;">Nenhum aluno do Infantil 1 ao 5 cadastrado.</div>'

    resumo = (f'<p style="font-size:12px;color:#888;">{tot["concluido"]} concluído(s) · '
              f'{tot["em_andamento"]} em andamento · {tot["pendente"]} pendente(s)</p>')
    body = f"""
{admin_nav('corpo_movimento', staff_only=staff_only)}
<div style="max-width:960px;margin:0 auto;padding:24px 16px;">
  <h1 style="font-family:'Fredoka One',cursive;font-size:22px;color:#2b3990;">🤸 Corpo e Movimento</h1>
  <p style="font-size:12px;color:#888;margin:2px 0 6px;">Relatório de desempenho preenchido pela professora de Corpo e Movimento (Infantil 1 ao 5).</p>
  {resumo}
  <div style="height:12px;"></div>
  {_aviso(msg, erro)}
  {_abas_semestre('/admin/corpo-movimento', semestre)}
  {blocos}
</div>"""
    return page_shell("Corpo e Movimento — Escola Espaço Alegre", body)


# ════════════════════════════════════════════════════════════════════════
#  IMPRESSÃO (segue o modelo em papel)
# ════════════════════════════════════════════════════════════════════════

_PRINT_CSS = """
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:'Nunito',sans-serif;background:#eef0f7;color:#222;}
.folha{background:#fff;width:210mm;min-height:297mm;margin:16px auto;padding:16mm 16mm 14mm;box-shadow:0 4px 24px rgba(0,0,0,.12);}
.topo{display:flex;align-items:center;gap:14px;border-bottom:3px solid #f7d800;padding-bottom:10px;margin-bottom:12px;}
.topo img{height:50px;object-fit:contain;}
.titulo{font-family:'Fredoka One',cursive;color:#2b3990;font-size:19px;}
.sub{font-size:11px;color:#666;font-weight:700;}
.ident{border:1.5px solid #2b3990;border-radius:8px;padding:8px 12px;font-size:12.5px;margin-bottom:12px;line-height:1.6;}
.ident b{color:#2b3990;}
.sec{margin-bottom:9px;break-inside:avoid;}
.sec h3{font-size:12.5px;text-transform:uppercase;letter-spacing:.5px;color:#fff;background:#2b3990;padding:4px 10px;border-radius:5px;margin-bottom:5px;}
.it{display:flex;gap:10px;font-size:12px;padding:3px 4px;border-bottom:1px dotted #ddd;align-items:baseline;}
.it .r{flex:0 0 44%;font-weight:800;color:#333;}
.it .o{flex:1;display:flex;flex-wrap:wrap;gap:4px 12px;color:#555;}
.it .o .x{color:#2b3990;font-weight:900;}
.obs{border:1.5px solid #ccc;border-radius:8px;padding:8px 12px;min-height:70px;font-size:12.5px;line-height:1.55;white-space:pre-wrap;margin-top:4px;}
.data{text-align:right;font-weight:800;font-size:12px;margin:14px 0 26px;}
.ass{display:flex;justify-content:space-between;gap:24px;margin-top:30px;}
.ass div{flex:1;text-align:center;border-top:1px solid #333;padding-top:4px;font-size:11.5px;font-weight:700;}
.barra{position:sticky;top:0;background:#2b3990;color:#fff;padding:10px 16px;display:flex;gap:10px;align-items:center;z-index:5;}
.barra button{background:#f7d800;color:#2b3990;border:none;border-radius:8px;padding:8px 18px;font-weight:900;cursor:pointer;font-family:inherit;}
@media print{
  @page{size:A4;margin:0;}
  body{background:#fff;}
  .no-print,#user-chip{display:none!important;}
  .folha{margin:0;box-shadow:none;page-break-after:always;}
  .folha:last-child{page-break-after:auto;}
}
"""


def _folha(aluno: dict, rel: dict, ficha: list, mes_ref: str) -> str:
    resp = rel.get("respostas") or {}
    secs = ""
    for sec in ficha:
        itens = ""
        for it in sec["itens"]:
            ops = "".join(
                f'<span class="{"x" if resp.get(it["chave"]) == v else ""}">'
                f'({"X" if resp.get(it["chave"]) == v else "&nbsp;&nbsp;"}) {escape(lbl)}</span>'
                for v, lbl in it["opcoes"])
            itens += f'<div class="it"><div class="r">{escape(it["rotulo"])}</div><div class="o">{ops}</div></div>'
        secs += f'<div class="sec"><h3>{escape(sec["titulo"])}</h3>{itens}</div>'
    prof = escape(rel.get("professora_nome") or "")
    sem = rel.get("semestre", 1)
    ano = escape(str(rel.get("ano_letivo", "")))
    return f"""
<div class="folha">
  <div class="topo">
    <img src="/static/logo.png" alt="Escola Espaço Alegre">
    <div><div class="titulo">Relatório de Corpo e Movimento</div>
    <div class="sub">Educação Infantil · {sem}º semestre de {ano}</div></div>
  </div>
  <div class="ident">
    <div><b>Estudante:</b> {escape(aluno.get('nome', ''))}</div>
    <div><b>Turma:</b> {escape(aluno.get('turma', ''))}</div>
    <div><b>Desenvolvido por:</b> {prof}</div>
  </div>
  {secs}
  <div class="sec"><h3>Comentário da professora</h3><div class="obs">{escape(rel.get('comentario') or '')}</div></div>
  <div class="data">{escape(mes_ref)}</div>
  <div class="ass" style="justify-content:center;"><div style="flex:0 0 48%;">Professora de Corpo e Movimento</div></div>
  <div class="ass"><div>Psicóloga Escolar</div><div>Diretora</div></div>
</div>"""


def cm_print_html(folhas: list, titulo: str) -> str:
    """folhas: [(aluno, rel, ficha, mes_ref)]"""
    corpo = "".join(_folha(*f) for f in folhas) or (
        '<div class="folha" style="min-height:auto;text-align:center;color:#888;">'
        'Nenhum relatório concluído para imprimir.</div>')
    return f"""<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>{escape(titulo)}</title>
<link rel="icon" type="image/png" href="/static/favicon.png">
{FONTS_LINK}
<style>{_PRINT_CSS}</style></head>
<body>
<div class="barra no-print"><div style="flex:1;font-weight:800;">{escape(titulo)}</div>
<button onclick="window.print()">🖨️ Imprimir / salvar PDF</button></div>
{corpo}
</body></html>"""
