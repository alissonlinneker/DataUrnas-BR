# Liberação manual sem mesário identificado: amostra de 5.000 seções por turno

**Estado em 22/12/2026:** amostra ampliada, com script e resultado por seção no repositório. A contagem em todas as seções não foi feita.

## Resultado

Quando a digital do eleitor não é reconhecida, a urna confere um dado pessoal dele e pede a digital do mesário. Parte dessas liberações usa uma digital que a urna não liga a nenhum mesário registrado, e o voto é liberado mesmo assim.

| | 1º turno | 2º turno |
|---|---|---|
| Seções na amostra | 5.000 | 5.000 (as mesmas) |
| Liberações manuais na amostra | 82.654 | 85.402 |
| Sem mesário identificado | 32.307 | 27.345 |
| **Fração** | **39,1%** | **32,0%** |
| Intervalo de 95% | 37,9% a 40,3% | 31,0% a 33,1% |
| Total de liberações manuais nos boletins do Brasil | 8.342.249 | 8.632.488 |
| **Estimativa nacional** | **3,26 milhões** (3,16 a 3,36) | **2,76 milhões** (2,67 a 2,86) |

A estimativa aplica a fração ao total dos boletins. Não é contagem.

**Isso não é prova de voto falso.** O log mostra que a urna não identificou quem autorizou. Não mostra quem pôs o dedo no leitor.

## Correção dos números anteriores

| | Publicado antes | Agora |
|---|---|---|
| Fração, 1º turno | 35,9% (margem de 3,8) | 39,1% (margem de 1,2) |
| Fração, 2º turno | 31,8% (margem de 3,2) | 32,0% (margem de 1,1) |
| Estimativa, 1º turno | 3,2 milhões, depois 3,0 | 3,3 milhões |
| Estimativa, 2º turno | 2,8 milhões, depois 2,7 | 2,8 milhões |

- **A amostra antiga não estava errada.** O script novo refaz o mesmo sorteio de 500 seções e chega a 35,9% e 31,8%. Os valores novos cabem nas margens antigas.
- **A primeira estimativa, de 3,2 e 2,8 milhões, não saía da conta declarada.** A fração de 500 seções dava 3,0 e 2,7 milhões. Os valores novos ficam perto dos primeiros porque a fração mudou, não porque aquela conta estivesse certa.

## A definição foi conferida nos logs

A versão antiga contava por diferença: liberações por biografia no boletim menos as linhas "Mesário N habilitou o eleitor" do log, com corte em zero. A nova lê cada liberação e classifica pela mensagem que a antecede:

| Mensagem do log | 1º turno | 2º turno | Classe |
|---|---|---|---|
| "Mesário N habilitou o eleitor" | 50.347 | 58.057 | identificada |
| "Não encontrou digital coletada em nenhum dos arquivos, vai salvar a digital em novo arquivo" | 15.131 | 12.488 | não identificada, digital nova |
| "Digital coletada bate com uma digital gravada após o registro inicial de mesário. Não é possível associar a habilitação a um mesário" | 17.176 | 14.857 | não identificada, digital repetida |
| Nenhuma das três | 0 | 0 | |

- **A diferença corresponde às duas mensagens.** Pela conta antiga, a mesma amostra daria 39,1% e 32,0%. O corte em zero afeta 14 seções no 1º turno e nenhuma no 2º.
- **O log confere com o boletim.** O número de votos é igual nas 10.000 leituras. O de liberações manuais é igual em 4.951 e 4.994 seções. Nas outras, a diferença total é de 51 e 6 liberações.
- **Texto diferente por versão:** não há. Toda liberação manual da amostra tem uma das três mensagens.
- **Evento de outro dia:** só contam as linhas do dia da votação. O log do 2º turno traz também o 1º, e essas linhas ficam fora.
- **Urna substituída:** 24 e 15 seções tiveram votos em duas urnas. A fração nelas é parecida: 37,7% e 27,3%, com margens de 16 pontos.
- **Mesário ainda não registrado:** só 1.260 e 418 liberações ocorreram sem nenhum mesário registrado antes. São 3,9% e 1,5% das não identificadas.

## O que pode explicar

**A falta de registro do mesário explica pouco.** Mais de 92% das liberações não identificadas ocorreram em seções com quatro mesários ou mais registrados. Essas seções têm 93,3% de todas as liberações manuais, portanto a proporção é a mesma. Com quatro, a fração é de 38,4% e 31,6%, quase igual à média.

Sobram explicações que o log não separa:

- mesário que usou outro dedo, diferente do que registrou;
- leitura ruim da digital, por causa do leitor ou do dedo;
- digital de outra pessoa, por exemplo um auxiliar, ou o próprio eleitor.

**Digital repetida.** Em pouco mais da metade dos casos, a digital é a mesma que já tinha aparecido na seção sem dono conhecido.

**Muitas digitais novas na mesma seção.** Em 12 seções no 1º turno e 11 no 2º, houve 40 ou mais digitais que não bateram com nenhuma anterior. O máximo foi 94. Isso é compatível com leitor que não reconhece nada ou com pessoas diferentes a cada liberação. O TSE poderia esclarecer com as imagens das digitais (`wsqman.jez`), que a urna grava e que não são publicadas.

**Modelo da urna.** A UE2015 tem a fração maior entre os modelos mais usados: 44,2% e 36,8%, contra 36,9% a 37,7% e 30,3% a 31,0% nas UE2020 e UE2022.

## Relação com o voto e com o comparecimento

As seis perguntas foram gravadas no script, e no histórico do git, antes de baixar a amostra ampliada. A comparação é entre seções do mesmo município, com controle de modelo da urna e tamanho da seção. O município já inclui a UF. Ficam de fora as seções sozinhas no município: sobram cerca de 3.750 seções em 787 municípios.

Os valores são pontos percentuais para cada 10 pontos a mais de liberações sem mesário identificado. "Voto no 13" é 13 dividido por 13 mais 22. O valor p já está corrigido para seis testes (Holm).

| Pergunta | Efeito | Intervalo de 95% | p corrigido | Menor efeito visível |
|---|---|---|---|---|
| Voto no 13, 1º turno | +0,13 | +0,05 a +0,20 | **0,006** | 0,11 |
| Voto no 13, 2º turno | +0,07 | -0,03 a +0,16 | 0,62 | 0,14 |
| Mudança do voto no 13 entre os turnos | +0,01 | -0,01 a +0,03 | 0,62 | 0,03 |
| Comparecimento, 1º turno | -0,02 | -0,07 a +0,02 | 0,65 | 0,07 |
| Comparecimento, 2º turno | +0,05 | -0,01 a +0,11 | 0,44 | 0,08 |
| Mudança do comparecimento entre os turnos | -0,00 | -0,02 a +0,02 | 0,86 | 0,03 |

"Menor efeito visível" é o que a amostra detectaria em 80% das vezes, num teste isolado de 5%. Efeitos menores que esse podem existir sem aparecer aqui.

**Uma das seis relações aparece na amostra.** No 1º turno, seções com mais liberações sem mesário identificado votaram um pouco mais no 13. É pouco: 0,13 ponto a cada 10 pontos de diferença.

**O que indica que ela não vem de voto acrescentado:**

- **Ela não acompanha a mudança.** Quando a fração sobe ou desce entre os turnos na mesma seção, o voto não muda junto.
- **As liberações do 1º turno "preveem" o voto do 2º quase do mesmo tamanho** (+0,11, intervalo de 0,04 a 0,18). Uma liberação de 04/10 não cria voto em 25/10. Isso aponta para o perfil da seção, como o bairro. Esta conta foi feita depois de ver o resultado, então é só um indício.
- **O tamanho não bate.** Se toda liberação não identificada fosse voto falso para um candidato, cada uma a mais por 100 votantes mudaria a fatia dele em cerca de 0,5 ponto e aumentaria o comparecimento. O medido para o 13 foi +0,07 (de -0,04 a +0,18) no 1º turno e -0,04 (de -0,19 a +0,12) no 2º. O comparecimento é menor, não maior, nas seções com mais liberações manuais, com ou sem mesário identificado.

**O que isso não exclui:** casos isolados, ou um efeito menor que o limite da tabela. É comparação entre seções, não experimento.

## O que provaria e o que não provaria

- **Mostra** quantas liberações ficaram sem responsável identificado no log, com margem de cerca de 1 ponto.
- **Mostra** que o controle não barra a liberação quando a digital é desconhecida.
- **Não prova voto falso** e não identifica quem liberou nem o eleitor.
- **Não aponta todas as seções.** Só as sorteadas têm resultado.

## Método

- **Sorteio:** seções do Brasil com boletim decodificado e ao menos um voto, nos dois turnos (497.895). Semente 20261222. A amostra original usa as sementes 20261220 e 20261221 e 500 seções por turno. As duas ficam separadas e não são somadas.
- **Estimador:** razão entre liberações não identificadas e liberações manuais, com a seção como conglomerado.
- **Leitura:** só o log de cada seção sorteada, por HTTP Range dentro dos zips do TSE, com uma conexão. Nenhuma seção sorteada ficou sem log.
- **Dado pessoal:** o log traz o título dos mesários. Ele é lido na memória e não é gravado. O resultado só tem contagens.
- **Regressão:** mínimos quadrados com peso igual ao número de liberações manuais e erro agrupado por município. O resumo traz também as variantes com efeito de UF e por 100 votantes. Na variante com efeito de UF, que não separa os municípios, há ainda relação negativa com o comparecimento no 1º turno.

```bash
python scripts/ele2026/liberacao_manual_amostra.py coletar --amostra original
python scripts/ele2026/liberacao_manual_amostra.py coletar --amostra ampliada
python scripts/ele2026/liberacao_manual_amostra.py resumir
```

Resultados em `data/parquet/2026/liberacao_manual/`: `secoes_amostra.parquet` (uma linha por seção, turno e amostra) e `resumo.json` (estimativas, recortes e regressões).

## O que falta para contar em todas as seções

A leitura nacional de novembro baixou cada zip para a memória do servidor, processou e apagou ([método](pacote-nacional-imgbu-logs-2026.md#fonte-e-método)). Os resultados guardados contam só o total de liberações manuais.

| Item | Valor |
|---|---|
| Logs dos dois turnos | 143,8 GB, em 998.354 arquivos |
| Velocidade medida em 21/12, 1 conexão, arquivo fora do cache | 0,38 a 0,47 MB/s |
| Tempo com 1 conexão nessa velocidade | de 3,5 a 4,4 dias |
| Referência com 4 conexões e arquivos no cache do TSE | 40 minutos, a cerca de 90 MB/s ([zerésima](zeresima-2026.md)) |
| Disco | nenhum além do resultado por seção: os logs são lidos na memória |

Para o total do país, a amostra já basta. A contagem completa serviria para listar todas as seções com concentração alta e comparar seções do mesmo local de votação.
