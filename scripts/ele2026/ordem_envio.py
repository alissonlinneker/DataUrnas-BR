"""Curva acumulada da fatia do 22 na ordem de chegada das seções (2022 e 2026).

Mede viradas de liderança na ordem real, em 3.000 ordens aleatórias e em ordens
embaralhadas só dentro da mesma janela de tempo (1, 10 e 30 min), e lista os
maiores vales da curva com o município que domina cada bloco. Roda no servidor de análise
sobre a exportação de scripts/ele2026/ordem_envio_ch.sql; saída em resultado.json.

Ties: in 2022 the only clock is the BU emission time, in whole seconds, and about
1,400 sections share each second. The order inside one second is unknown, so ties are
broken by a seeded draw. Breaking them by state and municipality, as the first version
did, creates one artificial valley per second; the script keeps that order only to
measure the artefact ("desempate").
"""
import json
import numpy as np
import pandas as pd
from multiprocessing import Pool

def viradas(d13, d22):
    s = np.sign(np.cumsum(d22) - np.cumsum(d13))
    s = s[s != 0]
    m = np.nonzero(s[1:] != s[:-1])[0]
    return len(m), (int(m[-1]) + 1 if len(m) else 0)

def perm_aleatoria(args):
    seed, v13, v22 = args
    r = np.random.default_rng(seed)
    out = []
    for _ in range(100):
        p = r.permutation(len(v13))
        out.append(viradas(v13[p], v22[p]))
    return out

def perm_janela(args):
    seed, v13, v22, jan = args
    r = np.random.default_rng(seed)
    out = []
    for _ in range(50):
        k = np.lexsort((r.random(len(v13)), jan))
        out.append(viradas(v13[k], v22[k]))
    return out

CHAVE = ["uf", "cd_mun", "zona", "secao"]

def ordenar(df, seed=2026):
    """Order by time with ties drawn at random; the key sort makes the draw reproducible."""
    df = df.dropna(subset=["envio"]).sort_values(CHAVE)
    sorteio = np.random.default_rng(seed).random(len(df))
    return df.iloc[np.lexsort((sorteio, df.envio.to_numpy()))].reset_index(drop=True)

def forma_da_curva(df, w=300):
    """Statistics that depend on the order inside a tie: runs of one municipality and valleys."""
    mun = (df.uf + df.cd_mun.astype(str)).to_numpy()
    v13, v22 = df.v13.to_numpy(np.int64), df.v22.to_numpy(np.int64)
    pct22 = np.cumsum(v22) / np.maximum(np.cumsum(v13 + v22), 1)
    queda = (pct22[w:] - pct22[:-w])[max(20000 - w, 0):]
    k = len(df) // w
    b22 = v22[:k * w].reshape(k, w).sum(1)
    fatia = b22 / np.maximum(b22 + v13[:k * w].reshape(k, w).sum(1), 1)
    nv, ult = viradas(v13, v22)
    return {"viradas": nv, "ultima_virada_secao": ult,
            "mesmo_municipio_que_a_anterior_pct": round(float((mun[1:] == mun[:-1]).mean()) * 100, 1),
            "maior_queda_300_secoes_pp": round(float(queda.min()) * 100, 3) if len(queda) else None,
            "dp_fatia22_blocos_de_300_pp": round(float(fatia[min(20000 // w, k - 1):].std()) * 100, 2)}

def zoom(df, ini=72000, fim=83000):
    """Valleys in the stretch zoomed by the video, and where the clock changes second in it."""
    pct22 = (df.v22.cumsum() / (df.v13 + df.v22).cumsum()).to_numpy()
    x = np.arange(ini, fim)
    resto = pct22[x] - np.polyval(np.polyfit(x - ini, pct22[x], 2), x - ini)
    y = pd.Series(resto).rolling(200, center=True).mean().to_numpy()
    vales = [int(x[i]) for i in range(500, len(x) - 500) if y[i] == np.nanmin(y[max(0, i - 600):i + 600])]
    envio = df.envio.to_numpy()
    troca = np.flatnonzero(envio[1:] != envio[:-1]) + 1
    return {"vales": vales, "trocas_de_segundo": [int(i) for i in troca if ini <= i < fim]}

def analisar(ano, arq, pool):
    bruto = pd.read_parquet(arq)
    df = ordenar(bruto)
    v13, v22 = df.v13.to_numpy(np.int64), df.v22.to_numpy(np.int64)
    n = len(df)
    c13, c22 = np.cumsum(v13), np.cumsum(v22)
    pct22 = c22 / np.maximum(c13 + c22, 1)
    nv, ult = viradas(v13, v22)
    r = {"ano": ano, "secoes": n, "soma_13": int(c13[-1]), "soma_22": int(c22[-1]),
         "pct22_final": round(float(pct22[-1]) * 100, 3),
         "pct22_max_apos_1000": round(float(pct22[1000:].max()) * 100, 2),
         "real_viradas": nv, "real_ultima_virada_secao": ult,
         "real_ultima_virada_hora": str(df.envio.iloc[ult]) if ult else None}
    res = [x for b in pool.map(perm_aleatoria, [(s, v13, v22) for s in range(30)]) for x in b]
    a = np.array(res)
    r["aleatorio_3000"] = {"viradas_media": round(float(a[:, 0].mean()), 1), "viradas_mediana": float(np.median(a[:, 0])),
        "viradas_min": int(a[:, 0].min()), "viradas_max": int(a[:, 0].max()),
        "pct_com_1_virada_ou_menos": round(float((a[:, 0] <= 1).mean()) * 100, 1),
        "ultima_virada_mediana_secao": float(np.median(a[:, 1])), "ultima_virada_p99_secao": float(np.percentile(a[:, 1], 99))}
    por_segundo = df.envio.value_counts()
    empate = df.envio.map(por_segundo)
    r["empates"] = {"segundos_distintos": len(por_segundo), "maximo_no_mesmo_segundo": int(por_segundo.max()),
                    "mediana_no_mesmo_segundo": float(empate.median()),
                    "pct_secoes_empatadas": round(float((empate > 1).mean()) * 100, 1)}
    alfabetica = bruto.dropna(subset=["envio"]).sort_values(["envio", *CHAVE]).reset_index(drop=True)
    r["desempate"] = {"sorteado": forma_da_curva(df), "por_uf_e_municipio": forma_da_curva(alfabetica)}
    if ano == 2022:
        r["zoom_72_a_83_mil_desempate_por_uf_e_municipio"] = zoom(alfabetica)
    for rotulo in ("1s", "1min", "10min", "30min"):
        jan = pd.factorize(df.envio.dt.floor(rotulo))[0]
        res = [x for b in pool.map(perm_janela, [(s, v13, v22, jan) for s in range(20)]) for x in b]
        a = np.array(res)
        r[f"embaralhado_dentro_de_{rotulo}_1000"] = {"viradas_media": round(float(a[:, 0].mean()), 2),
            "viradas_min": int(a[:, 0].min()), "viradas_max": int(a[:, 0].max()),
            "pct_sem_virada": round(float((a[:, 0] == 0).mean()) * 100, 1),
            "ultima_virada_mediana_secao": float(np.median(a[:, 1]))}
    # agrupamento: seções consecutivas do mesmo município
    mun = (df.uf + df.cd_mun.astype(str)).to_numpy()
    r["mesmo_municipio_que_a_anterior_pct_real"] = round(float((mun[1:] == mun[:-1]).mean()) * 100, 1)
    p = np.random.default_rng(1).permutation(n)
    r["mesmo_municipio_que_a_anterior_pct_aleatorio"] = round(float((mun[p][1:] == mun[p][:-1]).mean()) * 100, 2)
    # vales: quedas de pct22 em janelas de 300 seções depois da secao 20 mil
    w = 300
    dlt = pct22[w:] - pct22[:-w]
    idx = np.arange(w, n)
    sel = idx >= 20000
    ordem = np.argsort(dlt[sel])
    usados, vales = [], []
    for j in ordem:
        i = int(idx[sel][j])
        if any(abs(i - u) < w for u in usados):
            continue
        usados.append(i)
        bloco = df.iloc[i - w:i]
        top = (bloco.uf + "-" + bloco.cd_mun.astype(str)).value_counts()
        b13, b22 = int(bloco.v13.sum()), int(bloco.v22.sum())
        vales.append({"secao_fim": i, "hora": str(df.envio.iloc[i]), "queda_pp": round(float(dlt[sel][j]) * 100, 3),
                      "pct22_no_bloco": round(b22 / max(b13 + b22, 1) * 100, 1),
                      "municipio_dominante": top.index[0], "secoes_dele_no_bloco": int(top.iloc[0])})
        if len(vales) == 15:
            break
    r["maiores_vales"] = vales
    curva = pd.DataFrame({"i": np.arange(n), "pct22": pct22, "envio": df.envio, "uf": df.uf, "cd_mun": df.cd_mun})
    curva.iloc[::50].to_parquet(f"curva_{ano}.parquet")
    return r

if __name__ == "__main__":
    with Pool(60) as pool:
        out = [analisar(2022, "o2022.parquet", pool), analisar(2026, "o2026.parquet", pool)]
    json.dump(out, open("resultado.json", "w"), ensure_ascii=False, indent=1, default=str)
    print(json.dumps(out, ensure_ascii=False, default=str)[:200])
