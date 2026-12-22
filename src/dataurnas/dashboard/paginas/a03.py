"""Análise da inconsistência A03 (votos no log vs BU)."""

import streamlit as st

from dataurnas.dashboard.state import analysis
from dataurnas.dashboard.components.errors import show_error
from dataurnas.dashboard.components.formatting import fmt_int, fmt_pct
from dataurnas.dashboard.components.tables import show_df


def tab_a03(store, f):
    """Aba Análise A03: divergência de votos no log vs BU."""
    st.subheader("Análise A03: Divergência de Votos entre Log e Boletim de Urna")
    st.caption("Investigação detalhada da issue A03 (votos contabilizados no log divergem do BU)")

    with st.expander("Causa-raiz da issue A03"):
        st.markdown(
            "A issue **A03** ocorre quando o número de votos registrados no arquivo de log "
            "da urna diverge do total presente no Boletim de Urna (BU).\n\n"
            "**Causa identificada:** Na grande maioria dos casos, isso ocorre em **urnas reserva** "
            "(tipo `reservaSecao`), onde a urna substituiu outra que apresentou falha. "
            "O log da urna reserva registra apenas os votos computados após a substituição, "
            "enquanto o BU contém o total consolidado (incluindo votos da urna original, "
            "quando transferidos).\n\n"
            "**No 2º Turno**, o log traz também os registros do 1º, mas o leitor conta só os eventos do dia "
            "da votação de cada turno: o acúmulo do 1º turno não explica um A03. Nas ocorrências da base, o "
            "log tem sempre menos votos que o BU, nunca mais.\n\n"
            "**Contagem superestimada:** a base de 2022 foi compilada antes de o leitor abrir o log da "
            "urna substituída, que vem dentro do mesmo pacote. Em 13 de 13 seções de reserva com A03 "
            "conferidas com o leitor corrigido, o log completo coincide com o BU.\n\n"
            "**Conclusão:** nas urnas reserva, A03 vem da leitura parcial do log, "
            "**não indicando adulteração de votos**. As 7 ocorrências em seções normais, das 5.047 da base "
            "completa, não têm essa explicação e pedem conferência do log."
        )

    # A03 por turno
    st.markdown("### Resumo por Turno")
    try:
        turno_df = analysis.a03_by_turno(store, f)
        if not turno_df.empty:
            show_df(turno_df, width="stretch", hide_index=True)

            col1, col2 = st.columns(2)
            for _, row in turno_df.iterrows():
                turno_val = row.get("turno", "?")
                count_val = int(row.get("count", 0))
                pct_val = row.get("pct_of_secoes", 0)
                if turno_val == 1:
                    col1.metric("A03 no 1º Turno", fmt_int(count_val),f"{fmt_pct(pct_val, 2)} das seções")
                elif turno_val == 2:
                    col2.metric("A03 no 2º Turno", fmt_int(count_val),f"{fmt_pct(pct_val, 2)} das seções")
        else:
            st.info("Nenhuma issue A03 encontrada.")
    except Exception as e:
        show_error("Erro ao carregar A03 por turno", e)

    # Detalhes A03
    st.markdown("### Seções com Divergência A03")
    try:
        detail_df = analysis.a03_detail(store, f)
        if not detail_df.empty:
            show_df(detail_df, width="stretch", hide_index=True)

            st.caption(
                "Votos no log: contados no arquivo de log | "
                "Comparecimento: total no BU | "
                "Votos no log / BU: 1 quando os dois coincidem"
            )
        else:
            st.info("Nenhuma seção com A03 nos filtros atuais.")
    except Exception as e:
        show_error("Erro ao carregar detalhes A03", e)
