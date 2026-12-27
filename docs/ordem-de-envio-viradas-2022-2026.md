# Ordem de chegada das seções e a "virada" da curva acumulada (2022 e 2026)

Verificação das duas alegações de um vídeo que circula após o 2º turno de 2026, gravado por quem se apresenta como doutor em matemática aplicada, sobre o 2º turno de 2022:

1. **"Só houve uma inversão."** Ao reproduzir as 472 mil urnas "na ordem de envio", o percentual acumulado dos dois candidatos teria se cruzado uma vez só. Ao embaralhar a ordem mais de 3 mil vezes, haveria "várias inversões". Daí a conclusão de que "o dado disponibilizado já chega adulterado".
2. **"Vales igualmente espaçados."** Num zoom da curva, apareceriam quedas regulares ("1, 2, 3, 4, 5, 6, 7 igualmente espaçados") do candidato 22, atribuídas a "um algoritmo que liga e desliga" e "penaliza linearmente".

O vídeo mostra um gráfico Plotly (`go.Scatter(x=data2.index, y=data2['total'])`) da fração acumulada de cada candidato contra o índice da urna, com o cruzamento perto da urna 285 mil e um zoom entre as urnas 72 mil e 83 mil.

## Dados

- **2022, 2º turno:** 470.834 seções com BU (`ref_secoes_2022`, `ref_votos_2022`). A ordem é a hora de emissão do BU convertida para Brasília (`emissao - fuso_offset`). O horário de recebimento pelo TSE em 2022 não está na base.
- **2026, 2º turno:** 499.205 seções com voto (`v_votos_t2_secao`; são 499.207 com BU, duas com zero voto). A ordem é o horário de recebimento publicado no `aux.json` (`v_bu_ultima.recebimento`), que é a ordem publicada pelo TSE. Ela pode refletir a fila de processamento, e não a chegada física ([detalhes](chegada-bus-2026.md)). Abaixo, "ordem real" quer dizer a ordem publicada.
- **Código:** exportação em `scripts/ele2026/ordem_envio_ch.sql` e análise em `scripts/ele2026/ordem_envio.py` (rodada no servidor de processamento; a saída, `data/parquet/2026/t2/ordem_envio/resultado.json`, fica fora do repositório).
- **Medida:** "viradas" são as trocas de sinal de `acumulado_22 - acumulado_13`. Ordens aleatórias: 3.000 permutações completas. Ordens embaralhadas por janela: 1.000 permutações que só trocam seções que chegaram no mesmo segundo (ou minuto, ou janela de 10 ou 30 min) e mantêm a sequência das janelas.
- **Empates:** o relógio só tem segundos. Em 2022 há 2.350 segundos distintos para 470.834 seções, e a seção típica divide o segundo com outras 1.435. Em 2026 são 8.049 segundos, e a típica divide com 104. A ordem dentro do mesmo segundo é desconhecida, então o desempate é por sorteio, com semente fixa.

## Resultados

| | 2022 | 2026 |
|---|---:|---:|
| Seções | 470.834 | 499.205 |
| Viradas na ordem real: média em 1.000 desempates (mínimo e máximo desse sorteio, que mudam com a semente) | 18,5 (2 a 84) | 24,3 (10 a 48) |
| Última virada na ordem real, mediana (seção nº) | 286.982 | 259.227 |
| **3.000 ordens aleatórias:** viradas, média | 14,5 | 6,9 |
| última virada, mediana (seção nº) | **150** | **35** |
| última virada, percentil 99 (seção nº) | 2.511 | 569 |
| **Embaralhado só dentro do mesmo minuto:** viradas, média | 15,4 | 16,3 |
| última virada, mediana (seção nº) | **281.952** | **257.064** |
| **Embaralhado dentro de 10 minutos:** viradas, média | **0** | 20,3 |
| última virada, mediana (seção nº) | não há | 252.644 |
| **Embaralhado dentro de 30 minutos:** viradas, média | **0** | 30,9 |
| última virada, mediana (seção nº) | não há | 236.858 |
| Seções consecutivas do mesmo município, ordem real | 0,8% | 2,6% |
| Seções consecutivas do mesmo município, ordem aleatória | 0,54% | 0,50% |

### 1. A ordem aleatória não produz "várias inversões ao longo do processo"

Com a ordem embaralhada, a curva acumulada estabiliza no resultado final logo no começo, pela lei dos grandes números. Todas as viradas acontecem nas primeiras centenas de seções (mediana da última virada na seção 150 em 2022 e 35 em 2026; em 99% das simulações, antes da seção 2.511 e 569). Depois disso as linhas ficam paralelas e nunca mais se cruzam.

O que o vídeo descreve, um cruzamento lá pela urna 285 mil, é justamente o que a ordem aleatória **não** produz. Esse cruzamento tardio é a marca de uma ordem **não aleatória**, e a apuração não chega em ordem aleatória: chegam primeiro as regiões que fecham e transmitem antes, e o eleitorado de cada região vota de forma diferente.

### 2. A posição da virada vem da sequência de horários

Mantendo apenas "quais seções estão em cada minuto" e embaralhando todo o resto, a última virada cai na seção 281.952 (2022) e 257.064 (2026), em mediana. Na ordem real, é na 286.982 e na 259.227. A ordem dentro do minuto não importa; o que importa é quais seções vêm em cada minuto.

**Isso depende da largura da janela, e em 2022 só vale para janelas estreitas.** Com janelas de 10 ou 30 minutos, 2026 ainda cruza, perto da seção 252.644 e da 236.858. Em 2022 não cruza nenhuma vez em 1.000 simulações. O motivo é que 95,8% das seções de 2022 emitiram o BU entre 17:00 e 17:09: embaralhar 10 minutos equivale a embaralhar quase tudo. A virada tardia de 2022 vem da ordem minuto a minuto dentro desses 10 minutos.

**O que este teste não prova.** Ele embaralha a ordem e mantém os votos publicados. Mostra que o cruzamento tardio nasce da ordem das seções, e não que os votos estejam certos.

### 3. Os "vales igualmente espaçados" de 2022 são efeito da ordenação da planilha

Cerca de 2 mil seções emitiram o BU no mesmo segundo. Quem ordena a base só pelo horário recebe, dentro de cada segundo, a ordem em que a base já estava: por UF e município. A cada segundo a lista recomeça no Acre e percorre o país. Quando passa pelo Nordeste, a fatia do 22 cai; quando passa pelo Sul, sobe. O resultado é **um vale por segundo**.

No trecho do zoom (seções 72 mil a 83 mil), com a base nessa ordem:

| | Posição na lista (seção nº) | Distância entre um e outro |
|---|---|---|
| Vales da curva | 72.717, 74.626, 76.559, 78.507, 80.505, 82.456 | 1.909 a 1.998 |
| Troca de segundo no relógio | 73.614, 75.549, 77.484, 79.447, 81.442 | 1.935 a 1.995 |

Basta sortear a ordem dentro do mesmo segundo, sem mudar nenhum voto nem horário, e os vales de 2022 somem:

| Medida | 2022, empate por UF e município | 2022, empate sorteado | 2026, empate por UF e município | 2026, empate sorteado |
|---|---:|---:|---:|---:|
| Seções seguidas do mesmo município | 39,0% | 0,8% | 35,6% | 2,6% |
| Maior queda em 300 seções (pontos) | -0,122 | -0,040 | -0,131 | -0,131 |
| Desvio-padrão da fatia do 22 em blocos de 300 (pontos) | 6,34 | 1,74 | 4,46 | 4,44 |

É inferência que o autor do vídeo ordenou a planilha assim, porque ele não mostra o código. É fato que essa ordenação produz, no trecho mostrado, vales no mesmo espaçamento.

**Em 2026 os vales são reais e vêm de quem chegou junto.** Eles não dependem do desempate. As maiores quedas depois da seção 20 mil:

| Seção | Queda (pontos) | Fatia do 22 nas 300 seções | Município com mais seções no bloco |
|---:|---:|---:|---|
| 23.087 | -0,131 | 39,0% | PR 75353 (34 seções) |
| 21.347 | -0,108 | 41,6% | PA 04278 (43) |
| 31.991 | -0,087 | 40,1% | AM 02550 (Manaus, 24) |
| 24.847 | -0,086 | 42,3% | AM 02550 (Manaus, 41) |
| 26.788 | -0,086 | 41,5% | PA 04278 (31) |

O município mais presente tem de 8% a 14% do bloco. Não é, portanto, lote de um município só: é um período em que chegaram mais seções de lugares onde o 22 foi pior.

### 4. A curva não altera o total

A curva acumulada só depende da **ordem** das seções. O ponto final é a soma dos BUs, que são assinados por cada urna. Em 2026, a soma dos 499.205 BUs assinados bate exatamente com o resultado oficial (13: 64.256.232; 22: 59.826.041; ver [certificados](certificados-2turno-2026.md)). Se o "dado fosse modificado em algum lugar" entre a urna e a divulgação, a soma dos BUs assinados divergiria do total oficial, e isso não acontece. Para 2022 a base de referência deste estudo tem 470.834 das cerca de 472 mil seções, por isso não comparo a soma com o oficial aqui.

## Conclusão

As duas "provas" do vídeo não se sustentam com os dados:

- A virada não foi única: na ordem real são em média 18,5 trocas em 2022 e 24,3 em 2026, conforme o desempate, e nunca menos de 2. A última troca, tardia, é o comportamento **esperado** quando as seções não vêm em ordem aleatória. Uma ordem aleatória a teria jogado para as primeiras centenas de seções, ao contrário do que o vídeo afirma.
- Os vales regulares de 2022 são efeito da ordenação: um por segundo do relógio, quando a lista por UF passa pelo Nordeste. Sorteando a ordem dentro do segundo, somem.
- O formato da curva não tem como indicar adulteração do total, porque o total é a soma de BUs assinados que podem ser conferidos individualmente.

O que este estudo **não** cobre: a integridade do software da urna, que é outra questão, tratada em [falhas de controle](falhas-de-controle-2026.md). Veja também o estudo de [horário de chegada](chegada-bus-2026.md), que testa se o voto muda com a hora em que a seção chegou.

## Correções de 21/12/2026

- **Causa dos vales de 2022.** A primeira versão dizia que eram lotes de um mesmo município chegando juntos e citava 39,0% de seções seguidas do mesmo município. Esse número era criado pelo desempate por UF e município dentro do mesmo segundo. Com desempate sorteado, é 0,8%. A mesma correção leva 2026 de 35,6% para 2,6%.
- **Janelas de 10 e 30 minutos.** Foram calculadas desde o início e não estavam publicadas. Em 2022 dão zero cruzamento, o que limita a frase "o calendário de chegada explica a virada sozinho" à janela de 1 minuto.
- **"Sem nenhuma alteração de voto".** A frase foi retirada: o teste mantém os votos publicados e não pode provar isso.
- **Viradas na ordem real.** Eram 14 (2022) e 26 (2026) com um único desempate; agora é a média de 1.000 desempates. As simulações foram refeitas, com diferenças pequenas de sorteio.
