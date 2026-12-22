"""Leitura dos dados de 2026 (Presidente, 1º turno) para o dashboard.

Arquivos em ``data/parquet/2026`` (somente leitura):

- ``candidatos.parquet``, ``resultado_uf.parquet``, ``resultado_municipio.parquet``
  e ``resumo_br.json``: resultado oficial divulgado pelo TSE (colunas ``v_<número>``
  trazem os votos de cada candidato).
- ``secoes_2026.parquet`` e ``votos_presidente_2026.parquet``: boletins de urna por
  seção, ainda sendo coletados por um processo em segundo plano. Enquanto a coleta
  não termina, os lotes ficam em ``secoes_parts/`` (com a coluna ``_lote``).

As funções aceitam coleta parcial ou ausente: lotes e arquivo consolidado são
unidos e deduplicados (fica o lote mais recente de cada seção), e arquivos
ilegíveis (ex.: um lote sendo gravado) são ignorados.

Nada aqui depende do Streamlit: o cache fica na camada de página.

2nd round files live in ``data/parquet/2026/t2`` with the same official-result
schema (read them with ``base=base_dir(2)``), plus ``secoes_t2.parquet`` (one
row per section with its BU totals), ``rdv_nacional_resumo.json`` (national RDV
recount) and ``veredicto_2026.json`` (the audit verdict shown by the dashboard).
"""

from __future__ import annotations

import json
import logging
import math
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import duckdb
import pandas as pd
import pyarrow.parquet as pq

from dataurnas.config import PARQUET_2026_DIR, PARQUET_DIR

logger = logging.getLogger("dataurnas.dashboard")

CHAVE_SECAO = ["uf", "cd_mun", "zona", "secao"]
UF_EXTERIOR = "zz"
UF_NOMES = {
    "ac": "Acre", "al": "Alagoas", "am": "Amazonas", "ap": "Amapá", "ba": "Bahia",
    "ce": "Ceará", "df": "Distrito Federal", "es": "Espírito Santo", "go": "Goiás",
    "ma": "Maranhão", "mg": "Minas Gerais", "ms": "Mato Grosso do Sul", "mt": "Mato Grosso",
    "pa": "Pará", "pb": "Paraíba", "pe": "Pernambuco", "pi": "Piauí", "pr": "Paraná",
    "rj": "Rio de Janeiro", "rn": "Rio Grande do Norte", "ro": "Rondônia", "rr": "Roraima",
    "rs": "Rio Grande do Sul", "sc": "Santa Catarina", "se": "Sergipe", "sp": "São Paulo",
    "to": "Tocantins", "zz": "Exterior",
}
BENFORD_1 = {d: math.log10(1 + 1 / d) for d in range(1, 10)}


TURNO_SUBDIR = {1: "", 2: "t2"}


def base_dir(turno: int = 1) -> Path:
    """Directory with the official results of a round (1st round at the root, 2nd in ``t2/``)."""
    return Path(PARQUET_2026_DIR) / TURNO_SUBDIR[turno]


def _sql_list(paths: list[Path]) -> str:
    return "[" + ", ".join("'" + str(p).replace("'", "''") + "'" for p in paths) + "]"


def _legivel(path: Path) -> bool:
    """Parquet completo (rodapé válido). Um lote em gravação falha aqui."""
    try:
        pq.read_metadata(path)
        return True
    except Exception:  # noqa: BLE001 (qualquer falha = arquivo ainda não utilizável)
        logger.info("Ignorando Parquet ilegível: %s", path)
        return False


def files_signature(base: Path | None = None) -> tuple:
    """Assinatura (nome, tamanho, mtime) dos arquivos: chave de cache que muda a cada lote."""
    base = base or base_dir()
    if not base.exists():
        return ()
    files = sorted(list(base.glob("*.parquet")) + list(base.glob("*.json"))
                   + list((base / "secoes_parts").glob("*.parquet")))
    sig = []
    for p in files:
        try:
            st_ = p.stat()
            sig.append((p.name, st_.st_size, int(st_.st_mtime)))
        except OSError:
            continue
    return tuple(sig)


# ----------------------------------------------------------------------
# Resultado oficial
# ----------------------------------------------------------------------
def load_resumo(base: Path | None = None) -> dict:
    return load_json("resumo_br.json", base)


# Prenomes que o TSE publica sem acento e cuja grafia é inequívoca
_ACENTOS = {"Flavio": "Flávio"}


def nome_exibicao(nome_urna: str) -> str:
    """Nome de urna em caixa de título, com acento restituído onde é inequívoco."""
    return " ".join(_ACENTOS.get(p, p) for p in str(nome_urna).title().split())


def load_candidatos(base: Path | None = None) -> pd.DataFrame:
    path = (base or base_dir()) / "candidatos.parquet"
    if not path.exists():
        return pd.DataFrame()
    df = pd.read_parquet(path).sort_values("votos", ascending=False).reset_index(drop=True)
    df["nome_exibicao"] = df["nome_urna"].map(nome_exibicao)
    df["rotulo"] = df["nome_exibicao"] + " (" + df["partido_sigla"] + ")"
    return df


def load_resultado_uf(base: Path | None = None) -> pd.DataFrame:
    path = (base or base_dir()) / "resultado_uf.parquet"
    return pd.read_parquet(path) if path.exists() else pd.DataFrame()


def load_resultado_municipio(base: Path | None = None) -> pd.DataFrame:
    path = (base or base_dir()) / "resultado_municipio.parquet"
    return pd.read_parquet(path) if path.exists() else pd.DataFrame()


@lru_cache(maxsize=1)
def _nomes_municipios() -> dict[str, str]:
    df = load_resultado_municipio()
    return {} if df.empty else {str(c): str(n).title() for c, n in zip(df["cd_mun"], df["nome"], strict=True)}


def municipio_rotulo(codigo) -> str:
    """``Nome (code)`` for a TSE municipality code; any other value comes back unchanged.

    The 2022 database stores only the code. TSE codes are national and stable,
    so the names published in 2026 also label 2022.
    """
    nome = _nomes_municipios().get(str(codigo))
    return f"{nome} ({codigo})" if nome else codigo


def vote_columns(df: pd.DataFrame) -> list[str]:
    return [c for c in df.columns if c.startswith("v_") and c[2:].isdigit()]


def add_leader(df: pd.DataFrame, candidatos: pd.DataFrame) -> pd.DataFrame:
    """Acrescenta líder, 2º colocado e % de cada candidato sobre os válidos."""
    out = df.copy()
    cols = vote_columns(out)
    if not cols:
        return out
    validos = out["votos_validos"].where(out["votos_validos"] > 0)
    for c in cols:
        out[f"pct_{c[2:]}"] = out[c] / validos * 100
    nomes = {}
    if not candidatos.empty:
        nomes = dict(zip(candidatos["numero"].astype(int), candidatos["rotulo"], strict=False))
    votos = out[cols].to_numpy()
    ordem = votos.argsort(axis=1)
    lider_idx = ordem[:, -1]
    segundo_idx = ordem[:, -2] if len(cols) > 1 else lider_idx
    numeros = [int(c[2:]) for c in cols]
    out["lider_numero"] = [numeros[i] for i in lider_idx]
    out["lider"] = out["lider_numero"].map(lambda n: nomes.get(n, str(n)))
    lider_votos = votos[range(len(out)), lider_idx]
    segundo_votos = votos[range(len(out)), segundo_idx]
    out["pct_lider"] = lider_votos / validos * 100
    out["margem_pp"] = (lider_votos - segundo_votos) / validos * 100
    return out


# ----------------------------------------------------------------------
# Boletins por seção (coleta parcial)
# ----------------------------------------------------------------------
@dataclass
class SecoesData:
    secoes: pd.DataFrame
    votos: pd.DataFrame
    arquivos: int
    ignorados: int

    @property
    def vazio(self) -> bool:
        return self.secoes.empty


def load_secoes(base: Path | None = None) -> SecoesData:
    """Une lotes (``secoes_parts``) e consolidado, mantendo o lote mais recente."""
    base = base or base_dir()
    parts_dir = base / "secoes_parts"
    sec_files = sorted(parts_dir.glob("secoes-*.parquet")) if parts_dir.exists() else []
    vot_files = sorted(parts_dir.glob("votos-*.parquet")) if parts_dir.exists() else []
    cons_s = base / "secoes_2026.parquet"
    cons_v = base / "votos_presidente_2026.parquet"

    candidatos = sec_files + vot_files + [p for p in (cons_s, cons_v) if p.exists()]
    legiveis = {p for p in candidatos if _legivel(p)}
    ignorados = len(candidatos) - len(legiveis)
    sec_files = [p for p in sec_files if p in legiveis]
    vot_files = [p for p in vot_files if p in legiveis]
    has_cons_s = cons_s in legiveis
    has_cons_v = cons_v in legiveis

    if not sec_files and not has_cons_s:
        return SecoesData(pd.DataFrame(), pd.DataFrame(), 0, ignorados)

    con = duckdb.connect()
    try:
        fontes_s = []
        if sec_files:
            fontes_s.append(f"SELECT * FROM read_parquet({_sql_list(sec_files)}, union_by_name = true)")
        if has_cons_s:
            fontes_s.append(f"SELECT *, '' AS _lote FROM read_parquet({_sql_list([cons_s])})")
        con.execute(f"""
            CREATE TEMP TABLE s AS
            SELECT * FROM ({' UNION ALL BY NAME '.join(fontes_s)})
            QUALIFY row_number() OVER (PARTITION BY uf, cd_mun, zona, secao ORDER BY _lote DESC) = 1
        """)
        secoes = con.execute("SELECT * EXCLUDE (_lote) FROM s ORDER BY uf, cd_mun, zona, secao").fetchdf()

        fontes_v = []
        if vot_files:
            fontes_v.append(f"SELECT * FROM read_parquet({_sql_list(vot_files)}, union_by_name = true)")
        if has_cons_v:
            fontes_v.append(f"SELECT *, '' AS _lote FROM read_parquet({_sql_list([cons_v])})")
        if fontes_v:
            votos = con.execute(f"""
                SELECT v.* EXCLUDE (_lote)
                FROM ({' UNION ALL BY NAME '.join(fontes_v)}) v
                JOIN s USING (uf, cd_mun, zona, secao, _lote)
            """).fetchdf()
        else:
            votos = pd.DataFrame(columns=CHAVE_SECAO + ["tipo_voto", "numero", "partido", "votos"])
    finally:
        con.close()
    return SecoesData(secoes, votos, len(sec_files) + int(has_cons_s), ignorados)


def coverage_by_uf(secoes: pd.DataFrame, res_uf: pd.DataFrame) -> pd.DataFrame:
    """Cobertura da coleta: seções com BU / seções instaladas (oficial), por UF."""
    if res_uf.empty:
        return pd.DataFrame()
    base = res_uf[["uf", "secoes_total", "secoes_instaladas"]].copy()
    if secoes.empty:
        cont = pd.DataFrame({"uf": [], "processadas": [], "com_bu": [], "agregadas": []})
    else:
        cont = secoes.groupby("uf").agg(
            processadas=("status", "size"),
            com_bu=("status", lambda s: int((s == "ok").sum())),
            agregadas=("status", lambda s: int((s == "agregada").sum())),
        ).reset_index()
    out = base.merge(cont, on="uf", how="left").fillna({"processadas": 0, "com_bu": 0, "agregadas": 0})
    for c in ("processadas", "com_bu", "agregadas"):
        out[c] = out[c].astype(int)
    out["cobertura_pct"] = (out["com_bu"] / out["secoes_instaladas"].where(out["secoes_instaladas"] > 0) * 100).fillna(0.0)
    out["completa"] = out["com_bu"] >= out["secoes_instaladas"]
    out["nome"] = out["uf"].map(UF_NOMES)
    return out.sort_values("uf").reset_index(drop=True)


def overall_coverage(cov: pd.DataFrame) -> float:
    if cov.empty or cov["secoes_instaladas"].sum() == 0:
        return 0.0
    return float(cov["com_bu"].sum() / cov["secoes_instaladas"].sum() * 100)


def reconcile_by_uf(secoes: pd.DataFrame, votos: pd.DataFrame, res_uf: pd.DataFrame,
                    candidatos: pd.DataFrame) -> pd.DataFrame:
    """Soma dos BUs x resultado oficial por UF (mesma regra de ``scripts/ele2026/reconcile.py``).

    Voto nominal em número que não é candidato válido conta como nulo técnico.
    Em UF com coleta parcial a diferença é esperada; a coluna ``completa`` indica
    quando a comparação é conclusiva.
    """
    if secoes.empty or res_uf.empty:
        return pd.DataFrame()
    numeros = [int(n) for n in candidatos["numero"]] if not candidatos.empty else []
    ok = secoes[secoes["status"] == "ok"]
    agg = ok.groupby("uf").agg(
        secoes_bu=("status", "size"),
        comparecimento=("comparecimento", "sum"),
        brancos=("votos_brancos", "sum"),
        nulos=("votos_nulos", "sum"),
        nominais=("votos_nominais", "sum"),
    )
    nom = votos[votos["tipo_voto"] == "nominal"] if not votos.empty else votos
    por_cand = (nom.groupby(["uf", "numero"])["votos"].sum().unstack(fill_value=0)
                if not nom.empty else pd.DataFrame())

    linhas = []
    oficial = res_uf.set_index("uf")
    for uf, row in agg.iterrows():
        if uf not in oficial.index:
            continue
        of = oficial.loc[uf]
        cand = por_cand.loc[uf] if uf in por_cand.index else pd.Series(dtype="int64")
        nulos_tec = int(sum(int(v) for n, v in cand.items() if int(n) not in numeros))
        completa = int(row["secoes_bu"]) >= int(of["secoes_instaladas"])
        itens = [
            ("Seções com BU", int(row["secoes_bu"]), int(of["secoes_instaladas"])),
            ("Comparecimento", int(row["comparecimento"]), int(of["comparecimento"])),
            ("Brancos", int(row["brancos"]), int(of["votos_brancos"])),
            ("Nulos", int(row["nulos"]), int(of["votos_nulos"])),
            ("Nulos técnicos", nulos_tec, int(of.get("votos_nulos_tecnicos", 0) or 0)),
            ("Nominais válidos", int(row["nominais"]) - nulos_tec, int(of["votos_nominais"])),
        ]
        itens += [(f"Candidato {n}", int(cand.get(n, 0)), int(of.get(f"v_{n}", 0))) for n in numeros]
        for item, soma, ref in itens:
            linhas.append({"uf": uf, "item": item, "soma_bu": soma, "oficial": ref,
                           "diferenca": soma - ref, "completa": completa,
                           "confere": soma == ref})
    return pd.DataFrame(linhas)


def reconcile_summary(rec: pd.DataFrame) -> pd.DataFrame:
    """Uma linha por UF: completa? itens divergentes? diferença absoluta total."""
    if rec.empty:
        return pd.DataFrame()
    g = rec.groupby("uf").agg(
        completa=("completa", "first"),
        itens=("item", "size"),
        divergentes=("confere", lambda s: int((~s).sum())),
        diferenca_abs=("diferenca", lambda s: int(s.abs().sum())),
    ).reset_index()
    g["situacao"] = g.apply(
        lambda r: ("Confere" if r["divergentes"] == 0 else "Diverge") if r["completa"] else "Coleta parcial",
        axis=1,
    )
    return g


def parse_hora(serie: pd.Series) -> pd.Series:
    """'20261004T060001' -> Timestamp (horário registrado no BU, fuso local da urna)."""
    return pd.to_datetime(serie, format="%Y%m%dT%H%M%S", errors="coerce")


def benford_first_digit(votos: pd.DataFrame, numeros: list[int], min_secoes: int = 50) -> pd.DataFrame:
    """Distribuição do 1º dígito dos votos por seção, por candidato, com qui-quadrado e V de Cramér."""
    from scipy import stats

    if votos.empty:
        return pd.DataFrame()
    nom = votos[(votos["tipo_voto"] == "nominal") & (votos["numero"].isin(numeros)) & (votos["votos"] > 0)]
    linhas = []
    for numero, grupo in nom.groupby("numero"):
        digitos = grupo["votos"].astype(str).str[0].astype(int)
        n = len(digitos)
        if n < min_secoes:
            continue
        obs = digitos.value_counts().reindex(range(1, 10), fill_value=0)
        esperado = [BENFORD_1[d] * n for d in range(1, 10)]
        chi2, p = stats.chisquare(obs.to_numpy(), esperado)
        v = math.sqrt(chi2 / (n * 8)) if n else 0.0
        for d in range(1, 10):
            linhas.append({"numero": int(numero), "digito": d, "observado_pct": obs[d] / n * 100,
                           "esperado_pct": BENFORD_1[d] * 100, "n": n, "chi2": float(chi2),
                           "p_valor": float(p), "cramers_v": v})
    return pd.DataFrame(linhas)


# ----------------------------------------------------------------------
# Comparação com 2022 (1º turno), lida direto dos Parquet distribuídos
# ----------------------------------------------------------------------
def load_2022_t1_by_uf(parquet_dir: Path | None = None) -> pd.DataFrame:
    """Comparecimento, brancos e nulos (Presidente) por UF no 1º turno de 2022.

    Usa ``data/parquet/secoes.parquet`` e ``totais_cargo.parquet`` (não exige o banco).
    """
    parquet_dir = parquet_dir or Path(PARQUET_DIR)
    secoes = parquet_dir / "secoes.parquet"
    totais = parquet_dir / "totais_cargo.parquet"
    if not secoes.exists() or not totais.exists():
        return pd.DataFrame()
    con = duckdb.connect()
    try:
        return con.execute(
            """
            WITH s AS (
                SELECT id, uf, eleitores_aptos, comparecimento
                FROM read_parquet(?) WHERE turno = 1
            ), t AS (
                SELECT secao_id, SUM(brancos) AS brancos, SUM(nulos) AS nulos, SUM(total) AS total
                FROM read_parquet(?) WHERE cargo = 'Presidente' GROUP BY secao_id
            )
            SELECT s.uf,
                   COUNT(*) AS secoes_2022,
                   SUM(s.eleitores_aptos) AS eleitorado_2022,
                   SUM(s.comparecimento) AS comparecimento_2022,
                   SUM(t.brancos) AS brancos_2022,
                   SUM(t.nulos) AS nulos_2022,
                   SUM(t.total) AS votos_2022
            FROM s LEFT JOIN t ON t.secao_id = s.id
            GROUP BY s.uf ORDER BY s.uf
            """,
            [str(secoes), str(totais)],
        ).fetchdf()
    finally:
        con.close()


def compare_2022_2026(res_uf: pd.DataFrame, t1_2022: pd.DataFrame) -> pd.DataFrame:
    if res_uf.empty or t1_2022.empty:
        return pd.DataFrame()
    a = res_uf[["uf", "eleitorado", "comparecimento", "votos_total", "votos_brancos", "votos_nulos_total"]].copy()
    a["comparecimento_pct_2026"] = a["comparecimento"] / a["eleitorado"] * 100
    a["brancos_pct_2026"] = a["votos_brancos"] / a["votos_total"] * 100
    a["nulos_pct_2026"] = a["votos_nulos_total"] / a["votos_total"] * 100
    b = t1_2022.copy()
    b["comparecimento_pct_2022"] = b["comparecimento_2022"] / b["eleitorado_2022"] * 100
    b["brancos_pct_2022"] = b["brancos_2022"] / b["votos_2022"] * 100
    b["nulos_pct_2022"] = b["nulos_2022"] / b["votos_2022"] * 100
    out = a.merge(b, on="uf", how="inner")
    for m in ("comparecimento", "brancos", "nulos"):
        out[f"{m}_var_pp"] = out[f"{m}_pct_2026"] - out[f"{m}_pct_2022"]
    out["eleitorado_var_pct"] = (out["eleitorado"] / out["eleitorado_2022"] - 1) * 100
    out["nome"] = out["uf"].map(UF_NOMES)
    return out


# ----------------------------------------------------------------------
# 2nd round: comparison with the 1st round, BU sums and audit verdict
# ----------------------------------------------------------------------
def load_json(name: str, base: Path | None = None) -> dict:
    """Read a JSON file from the 2026 data directory; empty dict when it does not exist."""
    path = (base or base_dir()) / name
    if not path.exists():
        return {}
    with path.open(encoding="utf-8") as fh:
        return json.load(fh)


def compare_turnos_by_uf(res_t1: pd.DataFrame, res_t2: pd.DataFrame, numeros: list[int]) -> pd.DataFrame:
    """Per-state share of each runoff candidate and turnout in both rounds, with the change in p.p.

    Shares are over valid votes of each round, so the 1st round share of a
    candidate ignores the votes that went to the eliminated candidates.
    """
    if res_t1.empty or res_t2.empty:
        return pd.DataFrame()

    def _shares(df: pd.DataFrame, sufixo: str) -> pd.DataFrame:
        validos = df["votos_validos"].where(df["votos_validos"] > 0)
        out = pd.DataFrame({"uf": df["uf"]})
        out[f"comparecimento_pct_{sufixo}"] = df["comparecimento"] / df["eleitorado"].where(df["eleitorado"] > 0) * 100
        out[f"comparecimento_{sufixo}"] = df["comparecimento"]
        for n in numeros:
            col = f"v_{n}"
            out[f"pct_{n}_{sufixo}"] = (df[col] / validos * 100) if col in df.columns else float("nan")
        return out

    out = _shares(res_t1, "t1").merge(_shares(res_t2, "t2"), on="uf", how="inner")
    out["comparecimento_var_pp"] = out["comparecimento_pct_t2"] - out["comparecimento_pct_t1"]
    for n in numeros:
        out[f"pct_{n}_var_pp"] = out[f"pct_{n}_t2"] - out[f"pct_{n}_t1"]
    out["nome"] = out["uf"].map(UF_NOMES)
    return out.sort_values("uf").reset_index(drop=True)


def soma_bus_por_uf(path: Path) -> pd.DataFrame:
    """Sum the per-section BU totals of the 2nd round (``secoes_t2.parquet``) by state."""
    if not path.exists():
        return pd.DataFrame()
    con = duckdb.connect()
    try:
        return con.execute(
            """
            SELECT uf, COUNT(*) AS secoes_bu, SUM(comparecimento) AS comparecimento,
                   SUM(v13) AS v_13, SUM(v22) AS v_22, SUM(brancos) AS votos_brancos,
                   SUM(nulos) AS votos_nulos
            FROM read_parquet(?) GROUP BY uf ORDER BY uf
            """,
            [str(path)],
        ).fetchdf()
    finally:
        con.close()


ITENS_CONFERENCIA_T2 = {
    "secoes_bu": ("Seções com BU", "secoes_instaladas"),
    "comparecimento": ("Comparecimento", "comparecimento"),
    "v_13": ("Candidato 13", "v_13"),
    "v_22": ("Candidato 22", "v_22"),
    "votos_brancos": ("Brancos", "votos_brancos"),
    "votos_nulos": ("Nulos", "votos_nulos_total"),
}


def reconcile_bus_t2(soma: pd.DataFrame, res_uf: pd.DataFrame) -> pd.DataFrame:
    """One row per state and item: BU sum, official value, difference and whether it matches exactly."""
    if soma.empty or res_uf.empty:
        return pd.DataFrame()
    oficial = res_uf.set_index("uf")
    linhas = []
    for _, row in soma.iterrows():
        if row["uf"] not in oficial.index:
            continue
        of = oficial.loc[row["uf"]]
        for col_bu, (item, col_of) in ITENS_CONFERENCIA_T2.items():
            soma_bu, ref = int(row[col_bu]), int(of.get(col_of, 0) or 0)
            linhas.append({"uf": row["uf"], "item": item, "soma_bu": soma_bu, "oficial": ref,
                           "diferenca": soma_bu - ref, "confere": soma_bu == ref})
    return pd.DataFrame(linhas)


def load_veredicto(base: Path | None = None) -> dict:
    """Audit verdict (``veredicto_2026.json``, kept with the 2nd round data)."""
    return load_json("veredicto_2026.json", base or base_dir(2))


def load_rdv_resumo(base: Path | None = None) -> dict:
    """National RDV x BU recount of the 2nd round (``rdv_nacional_resumo.json``)."""
    return load_json("rdv_nacional_resumo.json", base or base_dir(2))


SITUACAO_VERIFICACAO = {
    "confere": "Sem anomalia",
    "ressalva": "Contagem confere; pendência de registro",
}


def verificacoes_df(veredicto: dict) -> pd.DataFrame:
    """Table of the audit checks with a readable status label, ordered by check number."""
    df = pd.DataFrame(veredicto.get("verificacoes", []))
    if df.empty:
        return df
    df["situacao_label"] = df["situacao"].map(SITUACAO_VERIFICACAO).fillna(df["situacao"])
    return df.sort_values("n").reset_index(drop=True)


RDV_ITENS = {
    "13": "Candidato 13", "22": "Candidato 22", "brancos": "Brancos", "nulos": "Nulos",
    "outros_nominais": "Outros nominais", "legenda": "Legenda", "presidente_total": "Total (Presidente)",
}


def rdv_totais_df(rdv: dict) -> pd.DataFrame:
    """National RDV recount totals against the BU totals, one row per item."""
    linhas = [
        {"item": RDV_ITENS.get(chave, chave), "rdv": int(v["rdv"]), "bu": int(v["bu"]),
         "diferenca": int(v["rdv"]) - int(v["bu"]), "confere": int(v["rdv"]) == int(v["bu"])}
        for chave, v in rdv.get("totais", {}).items()
    ]
    return pd.DataFrame(linhas)
