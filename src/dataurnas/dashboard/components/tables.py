"""Tabelas com formatação numérica preservada (ordenação continua numérica)."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from dataurnas.dashboard.components.formatting import SEVERIDADE_LABEL, acentuar, fmt_int, severidade_label
from dataurnas.dashboard.data2026 import municipio_rotulo
from dataurnas.dashboard.reference import CARGOS_SEM_NOME_NA_BASE

MAX_TABLE_HEIGHT = 520

METRICAS_LABEL = {"abstencao": "Abstenção", "biometria": "Biometria", "duracao": "Duração"}
TIPOS_URNA_LABEL = {
    "secao": "Urna da seção",
    "reservaSecao": "Urna de reserva",
    "reservaEncerrandoSecao": "Urna de reserva que encerrou a seção",
}

# Rótulos legíveis para colunas recorrentes
COLUMN_LABELS = {
    "uf": "UF",
    "estado": "UF",
    "secoes": "Seções",
    "secao": "Seção",
    "secao_id": "ID da seção",
    "municipio": "Município",
    "zona": "Zona",
    "modelo": "Modelo",
    "modelo_urna": "Modelo",
    "turno": "Turno",
    "codigo": "Código",
    "severidade": "Severidade",
    "descricao": "Descrição",
    "base_legal": "Base legal",
    "regiao": "Região",
    # Votes
    "candidato": "Candidato", "codigo_candidato": "Candidato", "nome": "Nome", "partido": "Partido",
    "cargo": "Cargo", "votos": "Votos", "quantidade": "Quantidade", "pct": "%", "total": "Total",
    "tipo_voto": "Tipo de voto", "nominais": "Nominais", "brancos": "Brancos", "nulos": "Nulos",
    "legenda": "Legenda", "pct_brancos": "Brancos (%)", "pct_nulos": "Nulos (%)",
    "votos_13": "Votos 13", "votos_22": "Votos 22", "lula": "Lula (votos)", "bolsonaro": "Bolsonaro (votos)",
    "pct_lula": "Lula (%)", "pct_bolso": "Bolsonaro (%)", "lula_pct": "Lula (%)", "bolsonaro_pct": "Bolsonaro (%)",
    "lula_t1_pct": "Lula 1º turno (%)", "lula_t2_pct": "Lula 2º turno (%)",
    "bolso_t1_pct": "Bolsonaro 1º turno (%)", "bolso_t2_pct": "Bolsonaro 2º turno (%)",
    "swing_lula": "Variação de Lula (p.p.)", "tipo_extremo": "Votação extrema",
    # Turnout and sections
    "eleitores": "Eleitores aptos", "eleitores_aptos": "Eleitores aptos", "comparecimento": "Comparecimento",
    "abstencao_pct": "Abstenção (%)", "pct_abstencao": "Abstenção (%)", "ufs": "UFs", "id": "ID da seção",
    "secoes_pareadas": "Seções nos dois turnos", "comp_t1": "Comparecimento 1º turno",
    "comp_t2": "Comparecimento 2º turno", "variacao_pct": "Variação (%)", "turno_presente": "Turno presente",
    "count": "Seções", "pct_of_secoes": "% das seções", "total_secoes": "Seções",
    "media_comparecimento": "Comparecimento médio", "tipo": "Tipo", "tipo_urna": "Tipo de urna",
    "versao_sw": "Software", "is_reserva": "Reserva",
    # Biometry
    "biometria": "Reconhecidos pela digital", "lib_codigo": "Liberados por código", "pct_bio": "Biometria (%)", "pct_biometria": "Biometria (%)",
    "biometria_pct": "Biometria (%)", "media_biometria": "Biometria média (%)", "pct_bio_media": "Biometria média (%)",
    "pct_zero_bio": "Seções sem biometria (%)",
    # Log events and times
    "reboots": "Reinícios", "total_reboots": "Reinícios", "secoes_reboot": "Seções com reinício",
    "secoes_com_reboot": "Seções com reinício", "pct_reboot": "Seções com reinício (%)",
    "pct_reboots": "Seções com reinício (%)", "media_reboots": "Média de reinícios",
    "pct_lula_reboot": "Lula, com reinício (%)", "pct_lula_normal": "Lula, sem reinício (%)",
    "diff_pp": "Diferença (p.p.)", "erros_log": "Erros no log", "media_erros": "Média de erros",
    "max_erros": "Máximo de erros", "secoes_com_erros": "Seções com erros", "pct_com_erros": "Seções com erros (%)",
    "votos_log": "Votos no log", "ratio": "Votos no log / BU",
    "secoes_com_substituicao": "Seções com substituição", "total_substituicoes": "Substituições",
    "pct_secoes": "% das seções", "media_substituicoes": "Média por seção com substituição",
    "hora_abertura": "Abertura", "hora_encerramento": "Encerramento", "duracao_min": "Duração (min)",
    "duracao_media": "Duração média (min)", "media_duracao": "Duração média (min)", "media_min": "Média (min)",
    "mediana_min": "Mediana (min)", "min_min": "Mínimo (min)", "max_min": "Máximo (min)",
    "faixa": "Faixa", "percentual": "%", "quartil": "Quartil", "grupo": "Grupo",
    # Occurrences and statistics
    "has_issues": "Com ocorrência", "com_issues": "Seções com ocorrência", "secoes_issues": "Seções com ocorrência",
    "n_issues": "Ocorrências", "issues": "Ocorrências", "total_issues": "Ocorrências",
    "pct_issues": "Seções com ocorrência (%)", "detalhes": "Detalhes", "density": "Ocorrências por seção",
    "density_issues": "Ocorrências por seção", "z_density": "Z-score da densidade", "rate": "Ocorrências por seção",
    "rate_critica": "Críticas por seção", "rate_alta": "Altas por seção", "score_risco": "Score de risco",
    "rank": "Posição", "zscore": "Z-score", "zscore_nulos": "Z-score de nulos", "zscore_brancos": "Z-score de brancos",
    "metric": "Métrica", "metrica": "Métrica", "value": "Valor", "valor": "Valor", "media_uf": "Média da UF",
    "std_uf": "Desvio padrão da UF", "media": "Média", "mediana": "Mediana", "std": "Desvio padrão",
    "desvio_padrao": "Desvio padrão", "min": "Mínimo", "max": "Máximo",
    "outliers_abstencao": "Atípicas em abstenção", "outliers_biometria": "Atípicas em biometria",
    "outliers_duracao": "Atípicas em duração", "outliers_nulos": "Atípicas em nulos",
    "outliers_brancos": "Atípicas em brancos",
    # Benford
    "digito": "Dígito", "contagem": "Contagem", "chi2": "Qui-quadrado", "p_value": "Valor de p",
    "p_chi2": "Valor de p (qui-quadrado)", "ks_stat": "KS", "p_ks": "Valor de p (KS)", "cramers_v": "Cramér's V",
    "conforme": "Conforme", "chi2_13": "Qui-quadrado 13", "chi2_22": "Qui-quadrado 22",
    "conforme_13": "Conforme 13", "conforme_22": "Conforme 22",
    # Severities, when a pivot turns them into columns
    **SEVERIDADE_LABEL,
}

# Numbers that name something: no thousands separator (candidate 2222, not 2.222)
CODE_COLUMNS = {"candidato", "codigo_candidato", "partido", "turno", "turno_presente"}

# Internal values shown with a readable name
VALUE_LABELS = {
    "cargo": CARGOS_SEM_NOME_NA_BASE,
    "tipo_extremo": {"dominancia_13": "13 com 95% ou mais", "dominancia_22": "22 com 95% ou mais"},
    "metric": METRICAS_LABEL,
    "metrica": METRICAS_LABEL,
    "tipo": TIPOS_URNA_LABEL,
    "tipo_urna": TIPOS_URNA_LABEL,
    "grupo": {"com_substituição": "Com substituição", "sem_substituição": "Sem substituição"},
}


def _auto_config(df: pd.DataFrame, given: dict | None) -> dict:
    config = dict(given or {})
    for col in df.columns:
        if col in config or not isinstance(col, str):
            continue
        name = str(col)
        series = df[col]
        label = COLUMN_LABELS.get(name)
        if pd.api.types.is_bool_dtype(series):
            continue
        if pd.api.types.is_numeric_dtype(series):
            # "localized" segue o idioma do navegador: 1.234.567 e 12,34 em pt-BR,
            # mantendo o valor numérico (a ordenação da coluna continua correta)
            config[col] = st.column_config.NumberColumn(label, format="%d" if name in CODE_COLUMNS else "localized")
        elif label:
            config[col] = st.column_config.TextColumn(label)
    return config


def prepare_display(df: pd.DataFrame) -> pd.DataFrame:
    """Acentua textos vindos do banco (descrições, severidades) só para exibição."""
    out = df
    if "descricao" in df.columns:
        out = out.copy()
        out["descricao"] = out["descricao"].map(acentuar)
    if "municipio" in df.columns:  # the 2022 database stores only the TSE code
        out = out.copy() if out is df else out
        out["municipio"] = out["municipio"].map(municipio_rotulo)
    if "severidade" in df.columns:
        out = out.copy() if out is df else out
        out["severidade"] = out["severidade"].map(severidade_label)
    for col, nomes in VALUE_LABELS.items():
        if col in df.columns:
            out = out.copy() if out is df else out
            out[col] = out[col].map(lambda v, nomes=nomes: nomes.get(v, v))
    return out


def show_top(df: pd.DataFrame, total: int, rotulo: str) -> None:
    """Show the first rows of a longer list and say how many there are in all."""
    show_df(df, hide_index=True)
    if len(df) < total:
        st.caption(f"Exibindo {fmt_int(len(df))} de {fmt_int(total)} {rotulo}.")


def show_df(data, width="stretch", height=None, hide_index=None, column_config=None, **kwargs):
    """``st.dataframe`` com formatação pt-BR automática e altura limitada."""
    if isinstance(data, pd.DataFrame):
        data = prepare_display(data)
        column_config = _auto_config(data, column_config) if not isinstance(data.columns, pd.MultiIndex) else column_config
        if height is None and len(data) > 14:
            height = MAX_TABLE_HEIGHT
        elif isinstance(height, int):
            height = min(height, MAX_TABLE_HEIGHT)
    return st.dataframe(
        data,
        width=width,
        height=height if height is not None else "auto",
        hide_index=hide_index,
        column_config=column_config,
        **kwargs,
    )


def data_expander(df: pd.DataFrame, label: str = "Ver dados do gráfico") -> None:
    """Alternativa textual a um gráfico (acessibilidade)."""
    with st.expander(label):
        show_df(df, hide_index=True)
