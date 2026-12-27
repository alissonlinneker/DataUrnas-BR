# A virada do 2º turno de 2026: aritmética, história e probabilidade

Pergunta: a virada de Lula no 2º turno de 2026 (perdeu o 1º turno por 2.224.965 votos e venceu o 2º por 4.430.191) é matematicamente impossível ou rara a ponto de indicar fraude? Existe algum caminho, pelos dados publicados, para estimar a chance de Flávio Bolsonaro ter sido o vencedor real?

Este documento junta os estudos feitos para responder a isso. Cada item remete ao estudo completo, com método, dados e scripts.

## Resumo

| Pergunta | Resposta curta | Estudo |
|---|---|---|
| A virada fecha nos números? | Sim, voto a voto. Lula ganhou 10.376.694 votos entre os turnos e Flávio 3.721.538. A soma (14.098.232) é exatamente o que ficou disponível: eleitores dos outros candidatos, brancos e nulos a menos e comparecimento maior. | seção 1 |
| Algum candidato ganhou mais votos do que havia para ganhar, em alguma seção? | Em 11 das 497.897 seções, sim: 10 a favor de Lula (20 votos somados) e 1 a favor de Flávio (24 votos). Nelas, algum eleitor teve de trocar de um finalista para o outro, o que é permitido. Em 2022 também foram 11 seções. | [viradas por seção](viradas-1t-2t-2026.md), [forense estatística](forense-estatistica-2026.md) |
| O líder do 1º turno nunca perdeu o 2º? | Para presidente, no Brasil, de fato nunca tinha perdido (6 de 6 desde 2002, mais 1989). Para governador, perdeu 29 vezes em 103 disputas. Em disputas com margem abaixo de 3 pontos, o líder perdeu em 12 de 23. Fora do Brasil, há 31 casos conferidos de líder que perdeu o 2º turno, 7 deles com margem menor que a de 2026. | seção 2 |
| A fatia de Lula nos votos disponíveis (73,6%) é anormal? | Não. Em 2022, quem estava atrás (Bolsonaro) ficou com 69,8%. Entre as 103 disputas de governador, 73,6% está no percentil 81. | seção 3 |
| As pesquisas indicavam outro resultado? | As de véspera davam Flávio com 50,8% a 51% dos válidos; Lula fez 51,79%. Erro de cerca de 2,8 pontos, entre os maiores da Datafolha em 2ºs turnos desde 1989 (2,7 em 2002; 1,1 em 2022), e no mesmo sentido em 19 institutos. A causa não é conhecida. | seção 4 |
| Os apoios a Flávio não deveriam ter levado os votos? | Apoio declarado não transfere voto de forma automática. A estimativa por seção indica que os eleitores do 3º colocado foram mais para Lula. Brancos e nulos que voltaram foram, em boa parte, para Lula. | seção 5 |
| Quanta fraude seria necessária para inverter o resultado, e ela apareceria? | No mínimo 2.215.096 votos trocados. Feita só no 2º turno e concentrada em parte das seções ou numa região, apareceria. Passariam sem padrão estatístico: uma troca quase igual em todas as urnas, de 4 a 5 votos por seção, e algumas trocas feitas nos dois turnos nas mesmas urnas. | seção 6, [limites de detecção](limites-deteccao-2026.md) |
| A ordem de chegada dos BUs mostra injeção? | Não. A curva da noite é reproduzida só com a geografia de chegada e o voto esperado de cada seção. | [chegada dos BUs](chegada-bus-2026.md) |
| Votos sem biometria foram inseridos? | Nenhum valor impossível, e os eleitores extras sem digital votaram como os com digital. O teste enxerga a partir de um ponto entre 200 mil e 600 mil votos, se eles estiverem concentrados em 20% das seções. Espalhados por igual em todas e lançados conforme o cadastro dos ausentes, não enxerga nem 2 milhões. | [biometria](biometria-1t-2t-2026.md) |
| Eleitorado maior que a população favoreceu Lula? | Não há relação. Nesses municípios a virada para Lula foi menor, mas porque são municípios pequenos: comparando municípios do mesmo porte, a diferença some. | seção 7 |
| Os arquivos das urnas conferem entre si? | Sim. Imagem do BU, BU e RDV conferem em todas as seções com esses arquivos. O log confere em todas as seções de urna, menos 16, com causa descrita e RDV igual ao BU. | [pacote nacional](pacote-nacional-imgbu-logs-2026.md), [RDV e log](rdv-log-2026.md) |
| Qual a probabilidade de Flávio ter vencido de verdade? | Não existe número honesto para isso. A estatística descarta as fraudes grandes que deixam rastro; a fraude que não deixa rastro estatístico só pode ser descartada pela verificação do software. | seção 8 |

## 1. A aritmética da virada

Votos de presidente, totais oficiais conferidos com os BUs de todas as seções.

| | 1º turno | 2º turno | Variação |
|---|---:|---:|---:|
| Flávio (22) | 56.104.503 | 59.826.041 | +3.721.538 |
| Lula (13) | 53.879.538 | 64.256.232 | +10.376.694 |
| Diferença (13 menos 22) | -2.224.965 | +4.430.191 | +6.655.156 |

Os 14.098.232 votos que os dois somaram a mais vieram de:

- 9,32 milhões de eleitores de outros candidatos no 1º turno;
- 1,82 milhão de brancos e nulos a menos;
- 2,96 milhões de comparecimentos a mais.

Lula precisava de 57,9% desse total para empatar: metade de 14,10 milhões mais metade da desvantagem do 1º turno, ou seja, 7,05 milhões mais 1,11 milhão, que dão 8,16 milhões. Teve 73,6%. Não há nada impossível nessa conta. A pergunta real é se 73,6% é plausível, o que as seções 2 a 5 tratam.

## 2. Base histórica: o líder do 1º turno perde o 2º?

Fonte: arquivos de votação por município e zona do TSE (`votacao_candidato_munzona` e `detalhe_votacao_munzona`, 1994 a 2026). Uma linha por disputa de 2º turno para presidente, governador e prefeito, com o mesmo par de finalistas do 1º turno. Script: [scripts/historico/viradas_segundo_turno.py](../scripts/historico/viradas_segundo_turno.py). Dados: [data/parquet/historico/](../data/parquet/historico/).

São 454 disputas de 1994 a 2024, das quais 116 foram viradas (25,6%).

| Cargo | Disputas | Viradas |
|---|---:|---:|
| Presidente (2002 a 2022) | 6 | 0 |
| Governador | 103 | 29 |
| Prefeito (municípios acima de 200 mil eleitores) | 345 | 87 |

**Presidente.** É verdade que, até 2026, nenhum líder do 1º turno tinha perdido o 2º para presidente (1989 também não: Collor liderou e venceu). Mas são só 7 casos, e nenhum tinha margem pequena: a menor era a de 2022 (5,2 pontos). Com 7 observações, "nunca aconteceu" não diz quase nada sobre a probabilidade num caso de margem de 1,87 ponto. A comparação útil são as disputas com margem parecida.

**Taxa de virada por margem do 1º turno** (presidente e governador):

| Margem do líder no 1º turno (pontos) | Disputas | Viradas | Taxa |
|---|---:|---:|---:|
| 0 a 1 | 10 | 5 | 50% |
| 1 a 2 | 10 | 5 | 50% |
| 2 a 3 | 3 | 2 | 67% |
| 3 a 5 | 11 | 3 | 27% |
| 5 a 7,5 | 20 | 7 | 35% |
| 7,5 a 10 | 11 | 3 | 27% |
| 10 a 15 | 16 | 3 | 19% |
| 15 a 20 | 18 | 0 | 0% |
| acima de 20 | 10 | 1 | 10% |

Viradas de governador com margem abaixo de 3 pontos: DF 1994, PA 1994, SE 1994, RS 1998, RR 2002, AP 2010, RR 2010, AM 2014, PA 2014, PB 2014, SC 2018 e MS 2022. Em 2026, além da Presidência, houve virada para governador no RN (margem de 0,78 ponto) e no TO (1,58).

**Modelo logístico.** A probabilidade de o líder perder, ajustada só pela margem do 1º turno, nas 109 disputas de presidente e governador, é de **48%** para a margem de 2026 (intervalo de 95%: 34% a 63%). Incluindo a fatia dos outros candidatos, 40% (24% a 59%). Com todas as 454 disputas, 30% a 40%, conforme o modelo. Outros modelos dão menos. Só com prefeitos, os que usam a margem dão 24% a 38%; só com prefeitos de capital, 10% a 30%. Os que usam só a votação do líder, sem a margem, dão 7% a 19%. Esses se ajustam pior quando incluem presidente e governador (AIC de 125 contra 113) e de forma parecida só entre prefeitos. O de 48% é o maior de todos os ajustados. Uma virada como a de 2026 é menos provável do que a manutenção do líder, mas não é rara. Detalhes em [modelo_logistico.json](../data/parquet/historico/modelo_logistico.json).

**Outros países.** Uma pesquisa em fontes abertas achou 31 eleições presidenciais em que o líder do 1º turno perdeu o 2º. A lista completa, com as fontes, ainda não foi publicada; abaixo estão 15 delas. Em 7 delas a margem do 1º turno era menor que a do Brasil em 2026:

| País e ano | Margem no 1º turno (pontos) | Resultado do 2º turno |
|---|---:|---|
| Chipre 2008 | 0,22 | Christofias 53,37 x Kasoulides 46,63 |
| Lituânia 2019 | 0,37 | Nausėda 66,53 x Šimonytė 33,47 |
| Libéria 2023 | 0,39 | Boakai 50,64 x Weah 49,36 |
| Colômbia 1998 | 0,41 | Pastrana 50,34 x Serpa 46,58 |
| Gana 2008 | 1,21 | Atta Mills 50,23 x Akufo-Addo 49,77 |
| Croácia 2014/15 | 1,27 | Grabar-Kitarović 50,74 x Josipović 49,26 |
| Polônia 2025 | 1,82 | Nawrocki 50,89 x Trzaskowski 49,11 |

Outras 5 tiveram margem entre 2 e 3 pontos: Chile 2021, França 1981 e 1995, Chile 2025 e Argentina 2015. Há viradas com margem bem maior, como Peru 2016 (18,8 pontos), Romênia 2025 (20,0) e Portugal 1986 (20,9).

### Correções feitas na base histórica

Ao rodar a base, dois defeitos de leitura dos arquivos do TSE apareceram e foram corrigidos antes de qualquer conclusão:

1. Em 2002 e 2010, as linhas de presidente e governador trazem o código do município em `SG_UE`. Lido como estava, cada município virava uma "disputa" (2.788 em 2002). A unidade da disputa passou a ser definida pelo cargo: Brasil para presidente, UF para governador e município para prefeito.
2. Alguns municípios pequenos têm linhas de turno 2 que não são 2º turno (por exemplo, Cerro Grande/RS em 2020, com 2.346 votos). Como só há 2º turno de prefeito acima de 200 mil eleitores (Constituição, art. 29, II), essas linhas foram excluídas.

O arquivo de 2016 também não abria com a codificação latin-1; a leitura passou a converter cada arquivo de cp1252 para UTF-8.

## 3. A fatia dos votos disponíveis que ficou com quem estava atrás

"Votos disponíveis" é o que os dois finalistas somaram a mais no 2º turno. A tabela mostra quanto disso ficou com quem estava em 2º lugar no 1º turno.

| Ano | Líder do 1º turno | 2º colocado | Margem (pontos) | Votos disponíveis | Fatia do 2º colocado |
|---|---|---|---:|---:|---:|
| 2002 | Lula | Serra | 23,2 | 27.003.425 | 50,6% |
| 2006 | Lula | Alckmin | 7,0 | 9.207.486 | -26,3% (Alckmin perdeu votos) |
| 2010 | Dilma | Serra | 14,3 | 18.680.200 | 56,6% |
| 2014 | Dilma | Aécio | 8,0 | 27.377.394 | 59,0% |
| 2018 | Bolsonaro | Haddad | 16,8 | 24.219.692 | 64,8% |
| 2022 | Lula | Bolsonaro | 5,2 | 10.220.504 | 69,8% |
| 2026 | Flávio | Lula | 1,9 | 14.098.232 | 73,6% |

Em 2022, Bolsonaro, que estava atrás, ficou com 69,8% dos votos disponíveis e não virou porque a margem era de 5,2 pontos. Em 2026, Lula ficou com 73,6%, 3,8 pontos acima, numa margem de 1,9 ponto. Entre as 103 disputas de governador, 19% tiveram fatia do 2º colocado maior que 73,6%.

## 4. Pesquisas de véspera

As últimas pesquisas antes do 2º turno davam Flávio na frente: Datafolha com 51% x 49% dos válidos e AtlasIntel com 49,9% x 48,4% do total. Lula fez 51,79% dos válidos. O erro foi de cerca de 2,8 pontos na fatia de Lula.

**Esse erro foi incomum para um 2º turno.** No Datafolha de véspera, 2026 (2,8 pontos) fica no nível de 2002 (2,7), os dois maiores da [série desde 1989](https://sportdeverdade.com.br/politica/datafolha-compare-as-pesquisas-com-os-resultados-oficiais-desde-1989/). Em 2022 o erro foi de 1,1. E foi no mesmo sentido em todos: os 19 institutos com campo encerrado a partir de 20/10 deram a Lula menos do que ele teve ([tabela da Wikipédia](https://pt.wikipedia.org/wiki/Pesquisas_de_opini%C3%A3o_para_a_elei%C3%A7%C3%A3o_presidencial_no_Brasil_em_2026)).

**O que isso significa:** a virada nesse tamanho não estava prevista por nenhuma pesquisa, e não sabemos se a causa foi erro comum das pesquisas ou mudança de última hora. Não houve boca de urna no 2º turno. Isso não é prova nem indício de fraude: três semanas antes, no 1º turno, o Datafolha errou cerca de 5 pontos no sentido contrário, contra Flávio.

**Correção de 22/12/2026:** a versão anterior comparava com o 1º turno de 2022 e dizia que a disputa "estava dentro da margem que as pesquisas conseguem medir". A comparação adequada é com outros 2ºs turnos, e nela o erro de 2026 está entre os maiores.

Fontes: [Datafolha de véspera, Bem Paraná](https://www.bemparana.com.br/eleicoes-2026/datafolha-flavio-bolsonaro-tem-51-dos-votos-validos-e-lula-49-na-vespera-do-2o-turno/), [última AtlasIntel, BP Money](https://bpmoney.com.br/politica/flavio-499-lula-484-ultima-atlasintel-antes-urnas/), [Datafolha de véspera de 2022, O Povo](https://www.opovo.com.br/eleicoes-2022/2022/10/29/pesquisa-datafolha-lula-52-bolsonaro-48-no-2-turno.html).

## 5. Apoios declarados e para onde foram os votos

Cinco dos dez derrotados apoiaram Flávio (Cury, Caiado, Zema, Clariana e [Wilson Grassi](https://www.metropoles.com/brasil/eleicoes-2026-wilson-grassi-anuncia-apoio-a-flavio-bolsonaro-no-2o-turno)). Juntos tiveram 6.437.129 votos, 69,1% dos votos dos derrotados. Flávio cresceu 3.721.538. Renan Santos ficou neutro ([Viva](https://viva.com.br/politica/lula-x-flavio-bolsonaro-quem-os-candidatos-derrotados-apoiam-no-segundo-turno.html)). Apoio de candidato não obriga o eleitor.

A regressão ecológica (Goodman) sobre as seções estima para onde foi cada grupo do 1º turno. Valores com efeito fixo de município entre parênteses. Detalhes em [forense estatística](forense-estatistica-2026.md#regressão-ecológica-goodman).

| Grupo do 1º turno de 2026 | Para Lula | Para Flávio |
|---|---:|---:|
| 3º colocado (70) | 0,567 (0,528) | 0,285 (0,305) |
| 4º (14) | 0,428 (0,321) | 0,436 (0,350) |
| 5º (55) | 0,416 (0,354) | 0,532 (0,575) |
| Branco | 0,881 (0,673) | 0,114 (-0,013) |
| Nulo | 0,661 (0,608) | 0,113 (0,114) |
| Abstenção | 0,089 (0,119) | 0,038 (0,044) |

Nessa estimativa, Lula e Flávio mantiveram praticamente todos os seus eleitores do 1º turno (coeficientes de 0,99 a 1,03). **Limite:** esse método supõe que a transferência de votos é igual em todas as seções do grupo, o que não se pode verificar. Ele não confirma nem exclui uma passagem direta de votos entre os finalistas. Sem nenhuma suposição, os totais por seção provam só que ao menos 382.939 eleitores de Flávio no 1º turno não repetiram o voto (e 58.796 de Lula), por falta, anulação ou troca. A conta soma a queda de votos de cada um nas seções em que caiu, sem o exterior. A diferença veio dos eleitores do 3º colocado, dos brancos e nulos que voltaram a escolher e dos ausentes do 1º turno. Isso é compatível com mobilização e voto útil, mas a regressão não prova a causa. O movimento aparece espalhado pelo país, não concentrado em seções. É inferência ecológica: não identifica eleitor nenhum e é frágil para candidatos pequenos.

## 6. Quanta fraude seria necessária, e se ela apareceria

Para Flávio vencer, pelo menos 2.215.096 votos teriam de ter saído dele e ido para Lula (metade da margem, mais um). A simulação parte do 2º turno publicado e desfaz essa troca de várias formas: devolve os votos de Lula a Flávio nas seções escolhidas. O resultado é a eleição que teria existido antes de uma fraude com aquele formato. A pergunta é se ela seria plausível. Script: [scripts/ele2026/simulacao_inversao.py](../scripts/ele2026/simulacao_inversao.py). Dados: [simulacao_inversao.json](../data/parquet/2026/t2/simulacao_inversao.json).

O número comparado é o desvio-padrão, entre seções, da variação da fatia de Lula do 1º para o 2º turno. Observado em 2026: 2,37 pontos. Em 2022: 2,20.

| Onde a troca teria ocorrido | Votos por seção alterada | Dispersão que a troca sozinha cria | Dispersão que sobraria para a mudança real do voto | Dispersão com a troca desfeita, só no 2º turno | Dispersão com a troca desfeita nos dois turnos |
|---|---:|---:|---:|---:|---:|
| Todas as seções, mesma proporção | 4,4 | 0,60 | 2,29 | 2,58 | 2,29 |
| 50% das seções, sorteadas | 8,9 | 1,99 | 1,28 | 3,21 | 2,29 |
| 25% das seções | 17,8 | 3,34 | não cabe | 4,18 | 2,30 |
| 10% das seções | 44,5 | 5,74 | não cabe | 6,26 | 2,32 |
| 5% das seções | 89,0 | 8,30 | não cabe | 8,67 | 2,36 |
| Só no Nordeste | 15,7 | 2,92 | não cabe | 4,22 | 2,34 |
| Só no Sudeste | 10,9 | 2,25 | 0,75 | 2,96 | 2,25 |

"Não cabe" quer dizer que a troca sozinha espalharia mais do que tudo o que se observou. A coluna do que sobraria supõe que a troca não dependia da mudança real do voto em cada seção.

- **Só no 2º turno, concentrada em parte das seções ou numa região: não combina com os dados.** Ou a troca não cabe na dispersão observada, ou sobraria para a mudança real do voto muito menos do que se viu em 2022 (1,28 ou 0,75 ponto contra 2,20).
- **Nos dois turnos, nas mesmas seções: esta comparação não vê.** A variação entre turnos cancela a troca, e a última coluna fica igual ao normal em todos os formatos. Para esse caso existe a comparação do 2º turno de 2022 com o de 2026, que exclui a troca em 25% das seções ou menos, quando espalhadas pelo país, mas não a espalhada por metade delas nem a feita só em São Paulo ou só no Sudeste ([limites de detecção](limites-deteccao-2026.md)).
- **Uma troca quase igual em todas as urnas, de 4 a 5 votos por seção, passaria sem padrão estatístico visível.** Isso exigiria adulterar o software de todas as urnas, e nenhum teste estatístico consegue descartar essa hipótese. O teste de integridade ajuda: um programa que trocasse votos sempre, inclusive no teste, teria sido percebido ali. Sobra o programa que se comportasse bem só quando testado ([cenários 1c e 1d](cenarios-inversao-2026.md#1c-em-todas-as-urnas-pouco-em-cada-uma)).

## 7. Eleitorado maior que a população adulta

Em 2.866 municípios, o eleitorado de 2026 é maior que a população com 12 anos ou mais no Censo 2022 (excesso somado de 2,44 milhões). Se votos em nome de ausentes tivessem favorecido Lula, esses municípios teriam virada maior. Não tiveram: a variação da fatia de Lula foi de 2,05 pontos neles, contra 3,15 no resto. Essa diferença também não indica o contrário, porque vem do porte: municípios pequenos têm mais eleitores por morador e se moveram menos. Dentro de cada UF, o efeito da razão entre eleitorado e população é de -1,51 ponto por unidade (erro de 0,10); entre municípios da mesma UF e do mesmo porte, cai para +0,02 (erro de 0,11). Ou seja, sem relação com o voto. Os casos extremos, como Davinópolis (GO), com 2,5 eleitores por pessoa de 12 anos ou mais, merecem esclarecimento da Justiça Eleitoral. Script: [scripts/ele2026/eleitorado_populacao.py](../scripts/ele2026/eleitorado_populacao.py).

## 8. A probabilidade de Flávio ter sido o vencedor real

Atualização de 19/12/2026: o estudo de [cenários de inversão](cenarios-inversao-2026.md) cruza cada forma de fraude com o teste de integridade e simula votos criados.

Não existe um número honesto para essa probabilidade. Qualquer valor exigiria supor uma chance de fraude antes de olhar os dados, e o resultado seria só reflexo dessa suposição. O que os dados permitem é separar dois tipos de fraude:

1. **Fraude que deixa rastro nos dados publicados:** votos inseridos em seções escolhidas, mesários votando por ausentes, BUs trocados na totalização, arquivos adulterados depois da eleição. Todas as verificações deste projeto buscam isso e nenhuma encontrou:
   - imagem do BU, BU e RDV conferem entre si em todas as seções com esses arquivos, e o log em todas as seções de urna, menos 16, com causa descrita e RDV igual ao BU;
   - os arquivos assinados conferem com as assinaturas das urnas. Em 99.957 das 499.207 seções do 2º turno, a autoridade que certifica a urna estava vencida desde 18/07/2026. O TSE declarou que usá-la foi decisão deliberada. A conta das assinaturas fecha do mesmo jeito ([certificado vencido](ac-urna-vencida-2026.md));
   - os totais oficiais conferem com a soma dos BUs;
   - a variação entre turnos não tem a dispersão que uma troca concentrada de 2,2 milhões de votos, feita só no 2º turno, produziria;
   - nem a ordem de chegada, nem a biometria, nem o eleitorado inflado mostram efeito a favor de Lula.

   Para esse tipo, os testes teriam detectado uma fraude capaz de inverter o resultado se ela fosse desigual entre seções e feita só no 2º turno. O poder de detecção depende do formato: a inserção de votos sem digital é vista a partir de um ponto entre 200 mil e 600 mil votos se concentrada em 20% das seções, e não é vista nem com 2 milhões se for igual em todas. A tabela por formato está nos [limites de detecção](limites-deteccao-2026.md).
2. **Fraude que não deixa rastro estatístico:** um software adulterado que trocasse poucos votos por urna, de forma igual ou espalhada por boa parte das urnas nos dois turnos, e assinasse tudo de forma coerente. RDV, BU e log concordariam entre si e com a assinatura. Isso não pode ser descartado pelos dados; só pela verificação do software (código-fonte, compilação e lacração, hashes publicados) e pelos Testes de Integridade feitos no dia da eleição. Os limites dessa verificação estão em [cadeia de confiança](cadeia-de-confianca-2026.md) e no [alerta de falhas de controle](falhas-de-controle-2026.md). A geração de chaves e a compilação, por exemplo, ficam [fora dos testes públicos](testes-publicos-seguranca.md). Sobre os relatórios dos Testes de Integridade, o TSE mantém [página com relatórios dos dois turnos](https://www.tse.jus.br/eleicoes/eleicoes-2026-content/testes-de-integridade-relatorios-referentes-aos-1o-e-2o-turnos), [lidos por este projeto em 19/12/2026](teste-integridade-tcu-2026.md): ao menos 82 urnas com divergência no 1º turno e 38 no 2º, quase todas atribuídas a erro de digitação, e 4 sem explicação concluída.

Conclusão: a virada não é matematicamente impossível nem estatisticamente rara. Pela margem do 1º turno, a história das disputas brasileiras dá de 30% a 48% de chance de virada, conforme o modelo, nos que incluem presidente e governador (o de presidente e governador só com a margem dá 48%; com a fatia dos outros candidatos, 40%, com ajuste praticamente igual). A fatia dos votos disponíveis que Lula conquistou é alta, mas próxima da de 2022 e dentro do que acontece em disputas de governador. As fraudes que deixariam rastro não aparecem. A que não deixaria rastro depende da auditoria do software, que este projeto documenta mas não consegue fazer sozinho.

## Correções de 21/12/2026

| Onde | Antes | Agora | Motivo |
|---|---|---|---|
| Resumo, ganho acima do disponível | "Não nas seções com o mesmo eleitorado" | 11 seções, todas com o mesmo eleitorado nos dois turnos | A frase contrariava os dois estudos citados |
| Seção 6, descrição | troca aplicada "aos votos do 1º turno" | troca desfeita no 2º turno | O texto não descrevia o código, e o código somava uma fraude ao resultado já publicado. O sentido foi invertido: 50% das seções, 3,22 para 3,21; Nordeste, 3,54 para 4,22; todas, 2,61 para 2,58 |
| Seção 6, "seções acima de 4 desvios" | coluna publicada | retirada | A escala era recalculada em cada cenário, então a contagem podia cair com mais fraude (125 com 50% das seções, contra 664 observadas) |
| Seção 6, premissa | não declarada | vale só para troca no 2º turno | Uma troca igual nos dois turnos se cancela na variação |
| Biometria | cerca de 200 mil votos, sem condição | entre 200 mil e 600 mil, e só se concentrados em 20% das seções | A simulação testava um único formato, e com 200 mil o resultado ainda cabe no que o controle de 2022 mostra |
| Seção 7 | "aconteceu o contrário" (-0,24) | sem relação | A correlação vinha do porte do município |
| Conclusão | "perto de 50%" | de 30% a 48%, conforme o modelo | 50% era o maior dos modelos |
