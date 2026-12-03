"""
Relatório de Corpo e Movimento (Ed. Infantil, Infantil 1 ao 5).

Avaliação de desempenho preenchida exclusivamente pela professora de Corpo e
Movimento (perfil de login `corpo_movimento`). Baseado no modelo de relatório
esportivo da escola: blocos de itens com escala de 4 níveis + comentário livre
ao final.

A ficha é fixa (definida aqui, em código), com pequenas adaptações por faixa
etária: Infantil 1 e 2 têm itens de bola mais simples e "combinados" no lugar
de "regras".

Backends: PostgreSQL (Railway) quando DATABASE_URL existe; JSON local caso
contrário — mesmo padrão de db.py / db_relatorio.py / db_avaliacao.py.
"""
import json, os, re, threading
from datetime import datetime, timedelta, timezone

DATABASE_URL = os.environ.get("DATABASE_URL")
_lock = threading.Lock()

ROLE = "corpo_movimento"
ROLE_LABEL = "Corpo e Movimento"
SEMESTRES = (1, 2)
COMENTARIO_MAX = 4000

_TZ_BR = timezone(timedelta(hours=-3))


def _agora() -> str:
    return datetime.now(_TZ_BR).replace(tzinfo=None).isoformat(sep=" ")[:19]


# ── Escalas (mesmas opções do modelo) ────────────────────────────────────────
ESCALAS = {
    "participacao": [
        ("excelente", "Excelente"), ("boa", "Boa"),
        ("regular", "Regular"), ("necessita_melhorar", "Necessita melhorar"),
    ],
    "desenvolvimento": [
        ("excelente", "Excelente"), ("boa", "Boa"),
        ("em_desenvolvimento", "Em desenvolvimento"), ("necessita_estimulo", "Necessita estímulo"),
    ],
    "desenvolvimento_m": [
        ("excelente", "Excelente"), ("boa", "Bom"),
        ("em_desenvolvimento", "Em desenvolvimento"), ("necessita_estimulo", "Necessita estímulo"),
    ],
    "social": [
        ("excelente", "Excelente"), ("boa", "Boa"),
        ("regular", "Regular"), ("necessita_estimulo", "Necessita estímulo"),
    ],
}

_TODOS = (1, 2, 3, 4, 5)
_BEBES = (1, 2)
_MAIORES = (3, 4, 5)

# Cada seção: (titulo, [ (chave, rótulo, escala, níveis do Infantil) ])
SECOES = [
    ("Frequência e participação", [
        ("frequencia", "Frequência e participação", "participacao", _TODOS),
    ]),
    ("Desenvolvimento motor", [
        ("coordenacao", "Coordenação motora geral", "desenvolvimento", _TODOS),
        ("equilibrio", "Equilíbrio", "desenvolvimento", _TODOS),
        ("agilidade", "Agilidade e deslocamento", "desenvolvimento", _TODOS),
    ]),
    ("Habilidades com a bola", [
        ("bola_explorar", "Pegar, segurar e soltar a bola", "desenvolvimento", _BEBES),
        ("bola_lancar", "Rolar, lançar e chutar a bola", "desenvolvimento", _BEBES),
        ("bola_conducao", "Condução da bola", "desenvolvimento", _MAIORES),
        ("bola_controle", "Controle e domínio", "desenvolvimento", _MAIORES),
    ]),
    ("Aspectos sociais e comportamentais", [
        ("interacao", "Interação com os colegas", "social", _TODOS),
        ("combinados", "Respeito aos combinados", "social", _BEBES),
        ("regras", "Respeito às regras", "social", _MAIORES),
        ("atencao", "Atenção às orientações", "social", _TODOS),
        ("grupo", "Trabalho em grupo", "desenvolvimento_m", _TODOS),
    ]),
    ("Desenvolvimento emocional", [
        ("confianca", "Confiança para participar das atividades", "desenvolvimento", _TODOS),
        ("persistencia", "Persistência diante dos desafios", "desenvolvimento", _TODOS),
    ]),
]


def nivel_infantil(turma: str) -> int | None:
    """'Infantil 3 – A' -> 3. None se não for Infantil 1 a 5."""
    m = re.match(r"\s*infantil\s*(\d)", (turma or "").lower())
    if not m:
        return None
    n = int(m.group(1))
    return n if n in _TODOS else None


def turma_atendida(turma: str) -> bool:
    return nivel_infantil(turma) is not None


def ficha_para_turma(turma: str) -> list:
    """Seções e itens que valem para a turma:
    [{"titulo", "itens": [{"chave", "rotulo", "opcoes": [(valor, rótulo)]}]}]"""
    nivel = nivel_infantil(turma)
    if nivel is None:
        return []
    ficha = []
    for titulo, itens in SECOES:
        sel = [{"chave": k, "rotulo": r, "opcoes": ESCALAS[e]}
               for (k, r, e, niveis) in itens if nivel in niveis]
        if sel:
            ficha.append({"titulo": titulo, "itens": sel})
    return ficha


def limpar_respostas(turma: str, form: dict) -> dict:
    """Mantém só respostas válidas para os itens da ficha da turma."""
    out = {}
    for sec in ficha_para_turma(turma):
        for it in sec["itens"]:
            v = (form.get(f"item_{it['chave']}") or "").strip()
            if v in {o for o, _ in it["opcoes"]}:
                out[it["chave"]] = v
    return out


def itens_faltando(turma: str, respostas: dict) -> list:
    return [it["rotulo"] for sec in ficha_para_turma(turma) for it in sec["itens"]
            if it["chave"] not in (respostas or {})]


def mes_referencia(semestre: int, ano_letivo: str) -> str:
    return f"{'JUNHO' if int(semestre) == 1 else 'DEZEMBRO'}/{ano_letivo}"


def semestre_atual() -> int:
    return 1 if datetime.now(_TZ_BR).month <= 7 else 2


def _vazio(matricula, semestre, ano_letivo) -> dict:
    return {"matricula": matricula, "semestre": int(semestre), "ano_letivo": str(ano_letivo),
            "respostas": {}, "comentario": "", "status": "pendente",
            "professora_nome": "", "atualizado_em": "", "confirmado_em": ""}


# ══════════════════════════════════════════════════════════════════
#  BACKEND  PostgreSQL
# ══════════════════════════════════════════════════════════════════
if DATABASE_URL:
    import psycopg2
    from psycopg2.extras import RealDictCursor

    _ready = False
    _init_lock = threading.Lock()

    _SCHEMA = """
        CREATE TABLE IF NOT EXISTS relatorios_corpo_movimento (
            id              SERIAL PRIMARY KEY,
            matricula       VARCHAR(20)  NOT NULL,
            semestre        INTEGER      NOT NULL,
            ano_letivo      VARCHAR(10)  NOT NULL DEFAULT '2026',
            respostas       JSONB        NOT NULL DEFAULT '{}',
            comentario      TEXT         NOT NULL DEFAULT '',
            status          VARCHAR(20)  NOT NULL DEFAULT 'pendente',
            professora_nome VARCHAR(120) NOT NULL DEFAULT '',
            atualizado_em   TIMESTAMP,
            confirmado_em   TIMESTAMP,
            UNIQUE (matricula, semestre, ano_letivo)
        );
    """

    def _connect():
        return psycopg2.connect(DATABASE_URL)

    def _init():
        global _ready
        if _ready:
            return
        with _init_lock:
            if _ready:
                return
            conn = _connect()
            try:
                with conn.cursor() as cur:
                    cur.execute(_SCHEMA)
                conn.commit()
            finally:
                conn.close()
            _ready = True

    def _row(r) -> dict:
        d = dict(r)
        d.pop("id", None)
        for k in ("atualizado_em", "confirmado_em"):
            d[k] = str(d[k])[:19] if d.get(k) else ""
        if isinstance(d.get("respostas"), str):
            d["respostas"] = json.loads(d["respostas"] or "{}")
        d["respostas"] = d.get("respostas") or {}
        return d

    def get_relatorio_cm(matricula: str, semestre: int, ano_letivo: str = "2026") -> dict:
        _init()
        conn = _connect()
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute(
                    "SELECT * FROM relatorios_corpo_movimento WHERE matricula=%s AND semestre=%s AND ano_letivo=%s",
                    (matricula, int(semestre), str(ano_letivo)),
                )
                r = cur.fetchone()
            return _row(r) if r else _vazio(matricula, semestre, ano_letivo)
        finally:
            conn.close()

    def listar_relatorios_cm(semestre: int) -> dict:
        """{(matricula, ano_letivo): relatório} do semestre."""
        _init()
        conn = _connect()
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute("SELECT * FROM relatorios_corpo_movimento WHERE semestre=%s", (int(semestre),))
                return {(r["matricula"], r["ano_letivo"]): _row(r) for r in cur.fetchall()}
        finally:
            conn.close()

    def salvar_relatorio_cm(matricula: str, semestre: int, ano_letivo: str, respostas: dict,
                            comentario: str, status: str, professora_nome: str) -> None:
        _init()
        agora = _agora()
        confirmado = agora if status == "concluido" else None
        conn = _connect()
        try:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO relatorios_corpo_movimento
                           (matricula, semestre, ano_letivo, respostas, comentario, status,
                            professora_nome, atualizado_em, confirmado_em)
                       VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)
                       ON CONFLICT (matricula, semestre, ano_letivo) DO UPDATE SET
                           respostas=EXCLUDED.respostas, comentario=EXCLUDED.comentario,
                           status=EXCLUDED.status, professora_nome=EXCLUDED.professora_nome,
                           atualizado_em=EXCLUDED.atualizado_em, confirmado_em=EXCLUDED.confirmado_em""",
                    (matricula, int(semestre), str(ano_letivo), json.dumps(respostas, ensure_ascii=False),
                     (comentario or "")[:COMENTARIO_MAX], status, professora_nome, agora, confirmado),
                )
            conn.commit()
        finally:
            conn.close()

    def reabrir_relatorio_cm(matricula: str, semestre: int, ano_letivo: str = "2026") -> bool:
        _init()
        conn = _connect()
        try:
            with conn.cursor() as cur:
                cur.execute(
                    """UPDATE relatorios_corpo_movimento SET status='em_andamento', confirmado_em=NULL
                       WHERE matricula=%s AND semestre=%s AND ano_letivo=%s AND status='concluido'""",
                    (matricula, int(semestre), str(ano_letivo)),
                )
                ok = cur.rowcount > 0
            conn.commit()
            return ok
        finally:
            conn.close()


# ══════════════════════════════════════════════════════════════════
#  BACKEND  JSON local (sem DATABASE_URL)
# ══════════════════════════════════════════════════════════════════
else:
    DB_FILE = "corpo_movimento.json"

    def _load() -> dict:
        if os.path.exists(DB_FILE):
            with open(DB_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        return {"itens": {}}

    def _save(db: dict):
        with open(DB_FILE, "w", encoding="utf-8") as f:
            json.dump(db, f, ensure_ascii=False, indent=2)

    def _k(matricula, semestre, ano_letivo) -> str:
        return f"{matricula}|{int(semestre)}|{ano_letivo}"

    def get_relatorio_cm(matricula: str, semestre: int, ano_letivo: str = "2026") -> dict:
        with _lock:
            r = _load()["itens"].get(_k(matricula, semestre, ano_letivo))
            return dict(r) if r else _vazio(matricula, semestre, ano_letivo)

    def listar_relatorios_cm(semestre: int) -> dict:
        with _lock:
            return {(r["matricula"], r["ano_letivo"]): dict(r)
                    for r in _load()["itens"].values() if int(r["semestre"]) == int(semestre)}

    def salvar_relatorio_cm(matricula: str, semestre: int, ano_letivo: str, respostas: dict,
                            comentario: str, status: str, professora_nome: str) -> None:
        with _lock:
            db = _load()
            agora = _agora()
            db["itens"][_k(matricula, semestre, ano_letivo)] = {
                "matricula": matricula, "semestre": int(semestre), "ano_letivo": str(ano_letivo),
                "respostas": respostas, "comentario": (comentario or "")[:COMENTARIO_MAX],
                "status": status, "professora_nome": professora_nome,
                "atualizado_em": agora, "confirmado_em": agora if status == "concluido" else "",
            }
            _save(db)

    def reabrir_relatorio_cm(matricula: str, semestre: int, ano_letivo: str = "2026") -> bool:
        with _lock:
            db = _load()
            r = db["itens"].get(_k(matricula, semestre, ano_letivo))
            if not r or r.get("status") != "concluido":
                return False
            r["status"] = "em_andamento"
            r["confirmado_em"] = ""
            _save(db)
            return True
