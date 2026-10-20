"""
Notas das olimpíadas (4ª OP Bê-á-bá e Olimpíada Canguru) lançadas pela
administração para alunos do Fundamental já cadastrados.

Backends: PostgreSQL (Railway) quando DATABASE_URL existe; JSON local caso
contrário — mesmo padrão de db.py / db_avaliacao.py.

O ranking é calculado por série (ex.: "1º Ano", juntando as turmas A/B),
nunca pela escola toda, e trata empates compartilhando a mesma posição.
"""
import json, os, re, threading
from datetime import datetime

DATABASE_URL = os.environ.get("DATABASE_URL")
_lock = threading.Lock()

# ── Olimpíadas suportadas ────────────────────────────────────────────────────
OLIMPIADAS = {
    "beaba":   {"label": "4ª OP Bê-á-bá", "sub": "Olimpíada de Português", "icone": "📖"},
    "canguru": {"label": "Olimpíada Canguru", "sub": "Olimpíada de Matemática", "icone": "🦘"},
}
OLIMPIADA_PADRAO = "beaba"


def olimpiada_valida(olimpiada: str) -> bool:
    return olimpiada in OLIMPIADAS

def info_olimpiada(olimpiada: str) -> dict:
    return OLIMPIADAS.get(olimpiada, OLIMPIADAS[OLIMPIADA_PADRAO])


# ── Série (agrupa turmas A/B da mesma série para o ranking) ─────────────────
def extrair_serie(turma: str) -> str:
    """'1º Ano A' -> '1º Ano'. '2º Ano – A' -> '2º Ano' (há turmas cadastradas
    com separador '–' em vez de espaço). Sem letra de turma, devolve a
    própria turma."""
    t = (turma or "").strip()
    m = re.match(r'^(.*\bAno)\s*[–-]?\s*[A-Za-z]$', t)
    return m.group(1) if m else t


# ══════════════════════════════════════════════════════════════════
#  BACKEND  PostgreSQL
# ══════════════════════════════════════════════════════════════════
if DATABASE_URL:
    import psycopg2
    from psycopg2.extras import RealDictCursor

    _ready = False
    _init_lock = threading.Lock()

    _SCHEMA = """
        CREATE TABLE IF NOT EXISTS olimpiadas_notas (
            id            SERIAL PRIMARY KEY,
            matricula     VARCHAR(20)  NOT NULL,
            olimpiada     VARCHAR(20)  NOT NULL,
            pontuacao     NUMERIC(8,2) NOT NULL,
            lancado_por   VARCHAR(120) NOT NULL DEFAULT '',
            criado_em     TIMESTAMP DEFAULT NOW(),
            atualizado_em TIMESTAMP DEFAULT NOW()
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
                    cur.execute("CREATE UNIQUE INDEX IF NOT EXISTS olimpiadas_notas_unq "
                                "ON olimpiadas_notas (matricula, olimpiada)")
                conn.commit()
            finally:
                conn.close()
            _ready = True

    def _row(r) -> dict:
        d = dict(r)
        d["pontuacao"] = float(d["pontuacao"])
        for k in ("criado_em", "atualizado_em"):
            if d.get(k) is not None:
                d[k] = str(d[k])[:19]
        return d

    def get_pontuacao(matricula: str, olimpiada: str = OLIMPIADA_PADRAO) -> dict | None:
        _init()
        conn = _connect()
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute(
                    "SELECT * FROM olimpiadas_notas WHERE matricula=%s AND olimpiada=%s",
                    (matricula, olimpiada),
                )
                r = cur.fetchone()
            return _row(r) if r else None
        finally:
            conn.close()

    def get_pontuacoes_map(olimpiada: str = OLIMPIADA_PADRAO) -> dict:
        _init()
        conn = _connect()
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute(
                    "SELECT * FROM olimpiadas_notas WHERE olimpiada=%s", (olimpiada,),
                )
                return {r["matricula"]: _row(r) for r in cur.fetchall()}
        finally:
            conn.close()

    def set_pontuacao(matricula: str, olimpiada: str, pontuacao: float, lancado_por: str) -> None:
        _init()
        conn = _connect()
        try:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO olimpiadas_notas (matricula, olimpiada, pontuacao, lancado_por)
                       VALUES (%s,%s,%s,%s)
                       ON CONFLICT (matricula, olimpiada) DO UPDATE SET
                           pontuacao=EXCLUDED.pontuacao,
                           lancado_por=EXCLUDED.lancado_por,
                           atualizado_em=NOW()""",
                    (matricula, olimpiada, pontuacao, lancado_por),
                )
            conn.commit()
        finally:
            conn.close()

    def remover_pontuacao(matricula: str, olimpiada: str = OLIMPIADA_PADRAO) -> bool:
        _init()
        conn = _connect()
        try:
            with conn.cursor() as cur:
                cur.execute(
                    "DELETE FROM olimpiadas_notas WHERE matricula=%s AND olimpiada=%s",
                    (matricula, olimpiada),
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
    DB_FILE = "olimpiadas_notas.json"

    def _load() -> dict:
        if os.path.exists(DB_FILE):
            with open(DB_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        return {"itens": []}

    def _save(db: dict):
        with open(DB_FILE, "w", encoding="utf-8") as f:
            json.dump(db, f, ensure_ascii=False, indent=2)

    def _item_match(it, matricula, olimpiada) -> bool:
        return it["matricula"] == matricula and it["olimpiada"] == olimpiada

    def get_pontuacao(matricula: str, olimpiada: str = OLIMPIADA_PADRAO) -> dict | None:
        with _lock:
            db = _load()
            for it in db["itens"]:
                if _item_match(it, matricula, olimpiada):
                    return dict(it)
            return None

    def get_pontuacoes_map(olimpiada: str = OLIMPIADA_PADRAO) -> dict:
        with _lock:
            db = _load()
            return {it["matricula"]: dict(it) for it in db["itens"] if it["olimpiada"] == olimpiada}

    def set_pontuacao(matricula: str, olimpiada: str, pontuacao: float, lancado_por: str) -> None:
        with _lock:
            db = _load()
            agora = datetime.now().isoformat()[:19]
            for it in db["itens"]:
                if _item_match(it, matricula, olimpiada):
                    it.update(pontuacao=pontuacao, lancado_por=lancado_por, atualizado_em=agora)
                    _save(db)
                    return
            db["itens"].append({
                "matricula": matricula,
                "olimpiada": olimpiada,
                "pontuacao": pontuacao,
                "lancado_por": lancado_por,
                "criado_em": agora,
                "atualizado_em": agora,
            })
            _save(db)

    def remover_pontuacao(matricula: str, olimpiada: str = OLIMPIADA_PADRAO) -> bool:
        with _lock:
            db = _load()
            antes = len(db["itens"])
            db["itens"] = [it for it in db["itens"] if not _item_match(it, matricula, olimpiada)]
            if len(db["itens"]) != antes:
                _save(db)
                return True
            return False


# ── Helpers de alto nível (válidos para ambos os backends) ───────────────────
def tem_alguma_pontuacao(matricula: str) -> bool:
    """True se o aluno tem nota lançada em pelo menos uma das olimpíadas."""
    return any(get_pontuacao(matricula, o) for o in OLIMPIADAS)


def calcular_ranking(alunos: dict, olimpiada: str = OLIMPIADA_PADRAO) -> dict:
    """{matricula: {posicao, total, pontuacao, empatados, serie}}.

    Ranking calculado dentro de cada série (ex.: "1º Ano", juntando as turmas
    A/B) — nunca entre séries diferentes. Alunos empatados compartilham a
    mesma posição (ranking 1-2-2-4); `empatados` é o nº de colegas na mesma
    posição (0 quando sozinho nela)."""
    pontuacoes = get_pontuacoes_map(olimpiada)
    por_serie: dict[str, list] = {}
    for mat, al in alunos.items():
        nota = pontuacoes.get(mat)
        if nota is None:
            continue
        serie = extrair_serie(al.get("turma", ""))
        por_serie.setdefault(serie, []).append((mat, nota["pontuacao"]))

    resultado = {}
    for serie, lista in por_serie.items():
        lista.sort(key=lambda par: par[1], reverse=True)
        total = len(lista)
        grupos: dict[int, list] = {}
        posicao = 0
        pontuacao_anterior = None
        for i, (mat, pont) in enumerate(lista):
            if pont != pontuacao_anterior:
                posicao = i + 1
                pontuacao_anterior = pont
            grupos.setdefault(posicao, []).append((mat, pont))
        for posicao, grupo in grupos.items():
            for mat, pont in grupo:
                resultado[mat] = {
                    "posicao": posicao,
                    "total": total,
                    "pontuacao": pont,
                    "empatados": len(grupo) - 1,
                    "serie": serie,
                }
    return resultado
