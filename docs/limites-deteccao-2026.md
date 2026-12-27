# O que os testes estatísticos enxergam, e o que não enxergam

Estudo de 21/12/2026 sobre os votos por seção do 2º turno de 2026. Ele mede os limites dos testes. Não procura nem indica fraude.

## Resposta curta

**Nenhum teste estatístico deste projeto enxerga estes formatos de alteração, mesmo com votos suficientes para inverter o resultado:**

1. **Troca igual, em proporção, em todas as seções**, em um turno ou nos dois. Média de 4,4 votos por seção.
2. **Troca espalhada por cerca de metade das seções, ou metade dos municípios, feita nos dois turnos** nas mesmas urnas.
3. **Troca só em São Paulo, ou só no Sudeste, feita nos dois turnos.**
4. **Votos criados na mesma quantidade em todas as seções, lançados conforme o cadastro de cada ausente.** Com 2 milhões, nada reage. Se fossem todos lançados como "sem biometria cadastrada", a [conferência de valores impossíveis](biometria-1t-2t-2026.md#102-valores-impossíveis) acusaria 151 seções, contra 0 observada. Com 4,4 milhões, o que inverte, só um sinal reage: a contagem de seções com excesso de voto sem digital ([biometria](biometria-1t-2t-2026.md#105-poder-de-detecção-quanto-voto-inserido-o-teste-enxergaria)). Se os votos fossem criados nos dois turnos, nem ele.
5. **Votos criados nos dois turnos em metade das seções ou dos municípios, ou numa região inteira** (São Paulo, Nordeste ou Sudeste).
6. **Qualquer alteração repetida em 2022 e 2026 nas mesmas seções**, porque ela some na comparação entre os dois anos.
7. **Qualquer alteração menor que os limites das tabelas**, ou desenhada para imitar a variação real do voto.

**O que seria notado:** com votos suficientes para inverter o resultado, troca ou criação feita só no 2º turno e desigual entre seções, municípios ou regiões, e troca nos dois turnos em 25% das seções ou municípios espalhados pelo país, ou menos, ou só no Nordeste. Nada disso aparece nos dados.

Não ser enxergado não é indício de que aconteceu. Para os formatos acima, a resposta depende do teste de integridade, da perícia nas urnas e da verificação do programa ([cenários de inversão](cenarios-inversao-2026.md)).

## 1. O 2º turno de 2022 contra o de 2026, na mesma seção

A comparação entre o 1º e o 2º turno de 2026 não vê uma alteração feita nos dois. Comparar com o 2º turno de 2022 cobre essa brecha. A tabela mostra quanto a mudança da fatia do 13 variou, em pontos, em cada par de votações.

| Mudança medida | Seções | Entre seções do mesmo município | Entre municípios da mesma UF | Entre UFs |
|---|---:|---:|---:|---:|
| 2014, do 2º turno para o de 2018 | 348.212 | 6,56 | 6,47 | 6,35 |
| 2018, do 2º turno para o de 2022 | 435.421 | 4,21 | 3,46 | 4,93 |
| **2022, do 2º turno para o de 2026** | **459.489** | **3,04** | **2,41** | **1,99** |
| 2014, do 1º para o 2º turno | 424.356 | 3,92 | 2,98 | 3,19 |
| 2018, do 1º para o 2º turno | 449.591 | 4,15 | 2,98 | 3,21 |
| 2022, do 1º para o 2º turno | 469.933 | 2,03 | 0,88 | 0,50 |
| **2026, do 1º para o 2º turno** | **497.002** | **2,09** | **0,99** | **0,72** |

- **Fato:** de 2022 para 2026 as seções mudaram de forma mais parecida entre si do que nos dois intervalos anteriores.
- **O que isso não prova:** que não houve alteração. Em 2022 e 2026 a disputa foi entre Lula e um candidato da família Bolsonaro, então uma mudança menor e mais parecida entre seções já era esperada. Além disso, só 82% das seções de 2014 têm a mesma identificação em 2018, sinal de que muitas foram reorganizadas, o que infla a primeira linha. A referência serve para dizer que 2026 não é anormalmente disperso, e só.

## 2. Quantos votos trocados cada comparação precisa para reagir

A alteração soma dispersão à que já existe. O limite é a sobra: a dispersão observada menos a da mudança real do voto. A mudança real não é conhecida. A conta supõe que ela foi pelo menos tão dispersa quanto na votação mais calma das três anteriores, a de 2022 entre turnos. Também supõe que a alteração não dependia da mudança real em cada seção.

Para inverter o resultado são precisos 2.215.096 votos trocados. Em negrito, os formatos em que essa quantidade passaria sem ser notada.

| Onde a troca é feita | Só no 2º turno: notada a partir de | Nos dois turnos: notada a partir de |
|---|---:|---:|
| 50% das seções, sorteadas | 670 mil | **2,69 milhões** |
| 25% das seções | 390 mil | 1,57 milhão |
| 10% das seções | 220 mil | 900 mil |
| 5% das seções | 150 mil | 620 mil |
| 50% dos municípios, inteiros | 590 mil | **2,65 milhões** |
| 25% dos municípios | 350 mil | 1,59 milhão |
| 10% dos municípios | 220 mil | 980 mil |
| Só São Paulo | 1,23 milhão | **4,08 milhões** |
| Só o Nordeste | 530 mil | 1,76 milhão |
| Só o Sudeste | 1,13 milhão | **3,76 milhões** |
| Todas as seções, mesma proporção | **2,94 milhões** | **9,64 milhões** |

- A coluna "só no 2º turno" vem da comparação entre turnos. A coluna "nos dois turnos" vem da comparação com 2022, contando os votos trocados no 2º turno.
- **Sem supor nada sobre a mudança real**, ou seja, atribuindo toda a dispersão à troca, a inversão nos dois turnos ainda não caberia em 25% das seções (teto de 2,09 milhões), em 25% dos municípios (1,71 milhão) nem só no Nordeste (1,80 milhão).
- Os limites por região usam só 27 UFs e são os mais incertos.
- A troca simulada é do 22 para o 13, o sentido que teria produzido o resultado publicado. No sentido contrário, a ordem de grandeza é a mesma.

## 3. Quantos votos criados cada teste precisa para reagir

Votos criados para o 13 em nome de ausentes, como voto sem digital, em seis tamanhos: 100 mil, 200 mil, 500 mil, 1 milhão, 2 milhões e 4,43 milhões (o que inverte o resultado). Cada célula traz o menor tamanho a partir do qual o teste sempre reage.

| Onde os votos são criados | Divisão do voto sem digital | Votos por eleitor a mais, no mesmo local | Dispersão do comparecimento | Dispersão da fatia entre turnos | Dispersão da fatia, 2022 a 2026 |
|---|---:|---:|---:|---:|---:|
| 50% das seções, sorteadas | 1 milhão | 1 milhão | 2 milhões | 2 milhões | não reage |
| 25% das seções | 500 mil | 500 mil | 1 milhão | 1 milhão | 4,43 milhões |
| 10% das seções (cabem 2,98 milhões) | 200 mil | 200 mil | 500 mil | 500 mil | 2,98 milhões |
| 5% das seções (cabem 1,50 milhão) | 200 mil | 200 mil | 500 mil | 500 mil | não reage |
| 50% dos municípios, inteiros | não reage | não reage | 2 milhões | 2 milhões | não reage |
| 25% dos municípios | 4,43 milhões | não reage | 1 milhão | 1 milhão | 4,43 milhões |
| 10% dos municípios (cabem 2,74 milhões) | 2 milhões | 2,74 milhões | 500 mil | 500 mil | 2 milhões |
| Só São Paulo | 4,43 milhões | não reage | não reage | 2 milhões | não reage |
| Só o Nordeste | 4,43 milhões | não reage | 4,43 milhões | 4,43 milhões | não reage |
| Só o Sudeste | não reage | não reage | não reage | 2 milhões | não reage |
| **Todas as seções, mesma quantidade** | **não reage** | **não reage** | **não reage** | **não reage** | **não reage** |

- "Reagir", nos dois primeiros testes, é passar do que o controle de 2022 já mostra sem inserção. Nos de dispersão, é passar da sobra explicada na seção 2.
- Só a última coluna vale também para votos criados nos dois turnos. As outras comparam o 1º com o 2º turno e perdem a referência nesse caso.
- Os dois primeiros testes comparam seções do mesmo município ou do mesmo prédio. Por isso são os mais sensíveis à criação desigual e cegos à criação igual para todas.
- 4,43 milhões de votos iguais em todas as seções mudariam totais do país, como o comparecimento e a parcela sem digital (de 12,4% para cerca de 15,4%). O número observado não mostra esse salto, mas não há uma regra que diga qual valor seria anormal.
- **A troca de votos dentro da urna não muda nenhum campo de biometria nem o comparecimento.** Os três primeiros testes são cegos a ela, com qualquer quantidade.

## 4. Limites deste estudo

- A premissa mais forte é o piso da mudança real (2,03 pontos dentro do município, 0,88 entre municípios e 0,50 entre UFs). Se a mudança real tiver sido menos dispersa, cabe mais alteração do que a tabela diz.
- Uma alteração que compensasse a mudança real de cada seção reduziria a dispersão, e nenhum destes testes a veria.
- Entram só seções com 50 votos ou mais no 13 e no adversário, em cada votação comparada, fora o exterior.
- Seções trocam de eleitores em quatro anos. Isso aumenta a dispersão entre eleições e torna o teste menos sensível, não mais.
- "Reage" quer dizer que o número passa do limite, e não que se provaria uma fraude. Há causas legítimas para um desvio.

## Como refazer

Os dados de 2022 e 2026 estão no repositório. Os de 2014 e 2018 são os arquivos `votacao_secao_2014_BR.zip` e `votacao_secao_2018_BR.zip` dos dados abertos do TSE; o SHA-256 dos dois está no resultado.

```sh
uv run --no-project --with duckdb --with pandas --with numpy --with pyarrow \
  python scripts/ele2026/poder_deteccao.py --antigos <pasta com os dois zips>
```

Resultado em `data/parquet/2026/t2/poder_deteccao.json`. Testes em `tests/ele2026/test_analises_estatisticas.py`.
