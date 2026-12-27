# Pedido de esclarecimentos ao TSE: arquivos de urna dos dois turnos de 2026

**Assunto:** pedido de esclarecimento sobre a publicação de arquivos de urna e sobre certificados da cadeia de certificação das urnas, Eleições Gerais de 2026, Presidente, 1º turno (eleição 6257, pleito 3220) e 2º turno (eleição 6258, pleito 3221).

**Origem:** projeto DataUrnas-BR, auditoria independente dos arquivos públicos da urna eletrônica (<https://github.com/alissonlinneker/DataUrnas-BR>).

**Data de referência:** 15/10/2026, com acréscimos até 26/12/2026.

## 1. Contexto

Entre 13 e 14/10/2026, o projeto baixou do portal de resultados do TSE (`https://resultados.tse.jus.br/oficial/ele2026/arquivo-urna/3220/`) os arquivos de urna de todas as 499.207 seções instaladas e conferiu, seção a seção, o SHA-512 do Boletim de Urna (BU), do Registro Digital do Voto (RDV) e do log com o valor assinado pela urna no arquivo de assinatura (`-vota.vsc`), além da assinatura de hardware de cada urna.

O resultado foi integralmente coerente: 1.497.620 SHA-512 iguais ao valor assinado, nenhum divergente; 499.207 assinaturas válidas, nenhuma inválida; votos de cada BU assinado iguais aos do BU da coleta de resultados; soma dos BUs igual ao resultado oficial em todas as UFs e no exterior. Os detalhes estão no [relatório de integridade](relatorio-integridade-2026.md).

Os itens abaixo **não indicam divergência de conteúdo** em nenhum arquivo de resultado. Referem-se a arquivos listados ou assinados que não estavam disponíveis para download, a certificados da cadeia de certificação, a logs incompletos e ao Teste de Integridade. Os textos prontos para pedir essas informações estão em [pedidos ao TSE](pedidos-lai-tse-2026.md). Solicita-se esclarecimento para que a conferência pública possa ser completada.

Convenção dos endereços: cada seção tem um `aux.json` em `.../dados/<uf>/<município>/<zona>/<seção>/p003220-<uf>-m<município>-z<zona>-s<seção>-aux.json`; os arquivos ficam no subdiretório cujo nome é o campo `hash` desse `aux.json`.

## 2. RDV assinado pela urna e não publicado

| Campo | Valor |
|---|---|
| Seção | MA, Lagoa Grande do Maranhão (município 07846), zona 0074, seção 0228 |
| Arquivo | `o03220ma0784600740228-rdv.dat` |
| SHA-512 assinado no `.vsc` | `ef182803995b07a03896bc5c5e5d2be9fbe41721fbf30ff239f5a6c777a916de0de450c7f02f51705233b81a289f928ff8be71329de9ddfed80f217ea33f126d` |
| Token do conjunto | `61myyYeKY7IonxHc6++8r7RavxWF3yY0KkouBRSLERU=` |
| Status no `aux.json` | seção "Totalizada", conjunto "Totalizado", recebido em 04/10/2026 20:28:55 |

Endereços:

```
https://resultados.tse.jus.br/oficial/ele2026/arquivo-urna/3220/dados/ma/07846/0074/0228/p003220-ma-m07846-z0074-s0228-aux.json
https://resultados.tse.jus.br/oficial/ele2026/arquivo-urna/3220/dados/ma/07846/0074/0228/36316d797959654b5937496f6e784863362b2b387237526176785746337959304b6b6f754252534c4552553d/o03220ma0784600740228-rdv.dat
```

O arquivo de assinatura da seção traz o SHA-512 do `rdv.dat`, mas o `aux.json` lista apenas o log, o `.vsc` e o BU, e o endereço do RDV responde HTTP 404 (consulta de 14/10/2026). O BU e o log publicados conferem com os valores assinados, a assinatura da urna é válida e os votos do BU coincidem com os da totalização. É o único caso desse tipo entre as 499.207 seções.

**Pedidos:**

1. Informar se o RDV dessa seção foi recebido pelo TSE e por que não consta do `aux.json`.
2. Publicar o arquivo, caso disponível, para que o SHA-512 possa ser conferido com o valor assinado pela urna.

**Atualização de 04/11/2026, completada em 19/12/2026:** o zip do pacote oficial do MA 1º turno republicado em 03/11 traz esse `rdv.dat`. Ele não estava na versão de 07/10 do mesmo zip, guardada no Internet Archive. O SHA-512 é o assinado no `.vsc`, e a recontagem é igual ao BU nos 5 cargos ([ma-republicacao-2026.md](ma-republicacao-2026.md)). Continua sem resposta por que o arquivo não consta do `aux.json` do site de resultados.

## 3. Imagens do BU listadas e indisponíveis em seções com status "Recebida"

Em 2.658 seções, o `aux.json` lista a imagem do BU (`-imgbu.dat`) e o endereço do arquivo responde HTTP 404. Todas têm status de seção "Recebida" e status de conjunto "Recebido", com data de recebimento entre 05 e 07/10/2026, posterior à totalização oficial (05/10/2026 12:51:05). O BU, o RDV, o log e o `.vsc` dessas seções estão publicados e conferem com o que a urna assinou, e os votos delas estão contidos no resultado oficial.

| UF | Seções |
|---|---:|
| PA | 1.613 |
| PR | 500 |
| MA | 403 |
| BA | 135 |
| SP | 4 |
| RS | 2 |
| SC | 1 |
| **Total** | **2.658** |

Exemplo (Tambaú, SP, município 71676, zona 0116, seção 0112, recebida em 06/10/2026 18:06:30):

```
https://resultados.tse.jus.br/oficial/ele2026/arquivo-urna/3220/dados/sp/71676/0116/0112/p003220-sp-m71676-z0116-s0112-aux.json
https://resultados.tse.jus.br/oficial/ele2026/arquivo-urna/3220/dados/sp/71676/0116/0112/7534794c4958686541667a64674973447049436753397a4e377773796d415a4571673254686f48527174593d/o03220sp7167601160112-imgbu.dat
```

A relação completa, com UF, município, zona, seção, nome do arquivo, endereço da seção, status e data de recebimento informados no `aux.json`, está em `data/parquet/2026/integridade/ocorrencias_publicacao.jsonl` no repositório do projeto. Esse registro tem 2.677 entradas: além das 2.658 acima, 19 seções do PI (municípios 11770, 10685 e 12190) apresentaram a mesma situação e, em consulta de 14/10/2026, passaram a constar com status "Totalizada", `aux.json` gerado em 14/10/2026 e sem a imagem do BU na lista; em 3 delas a data de recebimento do conjunto também mudou. Em amostra de 20 seções das demais, o status continuava "Recebida" com a imagem listada.

Nessas seções o `aux.json` difere do das seções "Totalizada" também na forma: não traz o campo `idg` e usa `f = "O"` (maiúsculo). A análise completa está em [investigacao-secoes-recebidas-2026.md](investigacao-secoes-recebidas-2026.md).

**Atualização de 19/12/2026:** as imagens do BU de todas as seções do 1º turno estão no [pacote nacional](pacote-nacional-imgbu-logs-2026.md) e são iguais aos BUs. O pedido 4 vale para o site de resultados. No 2º turno, o reenvio de pacotes já totalizados foi observado em 1.341 seções, com o mesmo hash e o mesmo BU ([detalhes](pr-secoes-tardias-1t-2026.md)).

**Pedidos:**

1. Informar o hash e o conjunto de arquivos do pacote efetivamente usado na totalização dessas seções, com a data e a hora de recebimento.
2. Informar o motivo e o meio (transmissão ou mídia recuperada) do reenvio dos pacotes entre 05 e 07/10/2026 nessas zonas.
3. Esclarecer se o status "Recebida", com conjunto "Recebido", indica pacote não usado na totalização, e se haverá atualização para "Totalizada", como ocorreu nas 19 seções do PI em 14/10/2026.
4. Esclarecer por que a imagem do BU listada no `aux.json` responde HTTP 404 e se ela será publicada.
5. Esclarecer o significado dos campos `f` ("o" e "O") e `idg` (ausente nas seções "Recebida") do `aux.json`.
6. Avaliar a publicação do histórico de versões de cada seção (todos os hashes recebidos), já que o `aux.json` mostra apenas o mais recente.

## 4. Validade do certificado publicado da AC URNA

Os certificados de urna dos modelos UE2013 e UE2015 são emitidos pela AC URNA. O certificado dessa AC disponível publicamente (pacote oficial com a especificação dos arquivos de assinatura, `formato-arquivos-bu-rdv-ass-digital-v2.zip`) tem as seguintes características:

| Campo | Valor |
|---|---|
| Titular | AC URNA |
| Emissor | AC RAIZ UE |
| Número de série | 3 |
| Validade | 22/07/2011 a 18/07/2026 |
| SHA-256 do certificado (DER) | `dc20a4c3b8aef01794b80efe8e143e1fbf719707e00bb0d4ba8865191dc2731d` |

Esse certificado venceu antes da eleição (04/10/2026). Mesmo assim, a assinatura dos certificados de urna emitidos pela AC URNA confere com a chave pública dele, inclusive a de um dos 54 certificados de urna emitidos depois do vencimento: seção SP, Marília (município 66818), zona 0400, seção 0141, certificado emitido em 03/08/2026. Na amostra de 24.846 seções em que a cadeia foi validada, as 4.957 seções com urna UE2013 ou UE2015 têm certificado conferido pela AC URNA, cuja validade publicada não cobre o dia da eleição. Segundo reportagens de 16 e 17/12/2026, a Ouvidoria do TSE respondeu em 27/11/2026 que o certificado não foi renovado nem substituído e que não identificou comprometimento da autenticidade, da integridade ou da validação criptográfica dos arquivos. A hipótese de renovação não publicada, que constava aqui, foi retirada. Números dos dois turnos em [certificado vencido da AC URNA](ac-urna-vencida-2026.md).

**Pedidos:**

1. Publicar o ato que autorizou o uso do certificado vencido (a norma cita o Parecer CTTI nº 388), com data e responsável, e a versão anterior da norma ([regra por regra](regras-ac-urna-2026.md)).
2. Publicar o registro de emissão da AC URNA para todas as séries acima de 3452474, a última vista antes do vencimento (série, urna, data e motivo). Entre o primeiro e o último certificado tardio vistos há 946 séries, e só 54 aparecem em boletins.
3. Explicar por que a lista de certificados revogados da AC RAIZ UE está vencida desde 03/11/2024. O pedido anterior, de publicar os certificados das raízes, foi resolvido: eles estão na [página oficial](https://acurna.tse.jus.br/index.html), e a cadeia confere.
4. Preservar as urnas UE2013 e UE2015 usadas em 2026, a começar pelas que usaram os 54 certificados emitidos após o vencimento. É urgente: as entidades fiscalizadoras só podem pedir verificação das urnas até 07/01/2027 (Res. TSE 23.673/2021, art. 51), e o art. 272 da Resolução TSE 23.751/2026 mantém urnas e mídias lacradas só até 12/01/2027, com remoção permitida a partir de 13/01.
5. Publicar a lista de números de série das urnas descartadas e o laudo de destruição.

## 5. Certificado da urna diferente do número interno registrado na carga do BU

Em 14 seções, o CN do certificado que assina o `.vsc` não é igual ao número interno da urna registrado no BU, no campo `correspondenciaResultado.carga.numeroInternoUrna`. Em todas, o SHA-512 dos arquivos e a assinatura conferem com o certificado que acompanha o `.vsc`, e os votos coincidem com a totalização. A hipótese é que a urna que votou tenha sido outra que não aquela para a qual a carga foi gerada (troca de equipamento depois da carga).

| UF | Município | Zona | Seção | CN do certificado | Número interno na carga do BU |
|---|---|---|---|---|---|
| AL | Arapiraca (27057) | 0022 | 0581 | UEAO02072552 | 02073355 |
| BA | São Gonçalo dos Campos (38857) | 0108 | 0148 | ueao01672673 | 01768711 |
| ES | Guarapari (56472) | 0024 | 0100 | ueao01771857 | 01840092 |
| ES | Serra (56995) | 0053 | 0028 | ueao01656698 | 01677012 |
| ES | Vitória (57053) | 0001 | 0046 | UEAO02353044 | 02036425 |
| ES | Vitória (57053) | 0001 | 0413 | UEAO02036277 | 02036420 |
| MS | Sidrolândia (91570) | 0031 | 0007 | UEAO02152596 | 02150794 |
| PR | Corumbataí do Sul (75280) | 0133 | 0034 | UEAO02077196 | 02081583 |
| PR | Ivaiporã (76236) | 0093 | 0083 | UEAO02056331 | 02060632 |
| RN | Tibau do Sul (18813) | 0009 | 0144 | UEAO02052038 | 02348402 |
| SE | Aracaju (31054) | 0001 | 0346 | ueao01791133 | 01751434 |
| SE | Simão Dias (32417) | 0022 | 0133 | UEAO02273651 | 02044616 |
| SP | São Paulo (71072) | 0418 | 0073 | UEAO02276282 | 02001951 |
| SP | São Paulo (71072) | 0418 | 0418 | UEAO02403160 | 02087618 |

**Atualização de 19/12/2026.** A correspondência efetivada publicada pelo TSE registra as 14 como "BU gerado por RED em urna de seção" (RED: Recuperador de Dados), assim como as 3 seções do 2º turno na mesma situação (SP 64777/0393/0312, RJ 58696/0027/0139 e ES 57932/0009/0085). Nossa leitura é que os dados foram recuperados e assinados em outra urna. Nas 3 do 2º turno, o log confirma isso e mostra o problema que veio antes: falha de impressora em RJ e SP, e falha do próprio RED na urna original em RJ e ES ([detalhes](confronto-dados-abertos-2026.md#45-as-3-seções-com-certificado-diferente-da-carga)). Nas 14 do 1º turno, a leitura é inferência. Por isso o caso deixou de constar como falha no [alerta](falhas-de-controle-2026.md#item-retirado-da-lista).

**Pedido:** confirmar essa leitura para as 14 do 1º turno e informar o motivo de cada recuperação e onde esse registro é publicado (ata da mesa ou relatório da zona eleitoral).

## 6. Log de urna ausente ou trocado no pacote publicado

A contagem de votos no log de cada seção (eventos "O voto do eleitor foi computado" do dia da eleição) foi comparada com o comparecimento do BU nas 499.207 seções. Nas seções abaixo, o BU e o RDV conferem entre si e o SHA-512 do pacote confere com o valor assinado, mas o `-log.jez` publicado não traz o log da urna que recebeu parte dos votos. O resultado não é afetado; o que fica incompleto é a trilha de auditoria.

| UF | Município | Zona | Seção | Votos no log | Comparecimento no BU | Diferença | Observação |
|---|---|---|---|---:|---:|---:|---|
| BA | 39934 | 0183 | 0175 | 236 | 272 | -36 | o `.jez` aninhado (`024291180410202614245201ME.jez`) começa com o log da urna 02423907, que é da seção 0181 (100 votos); falta o log da manhã da urna original da 0175 (02424441), cerca de 136 votos |
| SP | 71072 | 0002 | 0035 | 232 | 247 | -15 | o `.jez` aninhado é o log da urna 02254720, que não recebeu votos; falta o log da urna que abriu a votação (MV 9F62BC72), com cerca de 15 votos até as 10h17 |
| RS | 89036 | 0083 | 0044 | 278 | 279 | -1 | a urna 01675257 copiou a mídia externa às 11h11 e foi usada como contingência, mas o log dela não está no pacote |

Em algumas seções o pacote traz o mesmo log mais de uma vez (cópia da memória interna e da mídia externa, ou a mesma mídia copiada por duas urnas de contingência); as contagens acima já descontam as cópias repetidas.

Na seção BA 39934/0183/0175, a urna original da seção passou a gravar, às 13h23, na mídia externa que trazia o log da seção vizinha 0181, com "Resultado da verificação da mídia externa estática : 1" (nas demais urnas o resultado é 0). A seção 0181 fecha com o próprio BU (263 votos) e não há sinal de voto cruzado entre as duas seções: a mídia de votação da 0175 acompanhou só as urnas da 0175.

Também se registra a seção RJ 58971/0087/0184: uma única urna reiniciou 17 vezes no dia, sem contingência, com 12 votos interrompidos; o log publicado soma 256 votos contra 258 no BU, e não permite identificar quais 2 eleitores concluíram o voto antes de um reinício.

No 2º turno, 7 seções têm a mesma situação ([lista](pacote-nacional-imgbu-logs-2026.md#destaques-divergências-primeiro)). A maior falta sem pedido próprio é a de BA 35653/0173/0235: 204 votos no log e 217 no BU, sem o trecho de 07:48 a 09:01.

**Pedido:** publicar ou disponibilizar os logs das urnas 02424441 (BA 39934/0183/0175) e 01833178 (BA 35653/0173/0235, 2º turno), da urna que abriu a votação em SP 71072/0002/0035 (1º turno) e em MA 08893/0047/0609 (2º turno), as duas únicas seções sem registro de zerésima no log publicado ([zeresima-2026.md](zeresima-2026.md)), e da urna 01675257 (RS 89036/0083/0044), e esclarecer como a mídia externa da seção 0181 passou a integrar o pacote da seção 0175.

### Erro na mídia de resultado do 2º turno

No dia do 2º turno, 497.702 das 499.178 seções com log registraram "Problema ao desmontar a MR", de nível ERRO. No dia do 1º, foi uma. Numa amostra nacional de 1.120 logs, o erro apareceu em 3.575 das 3.576 vezes em que a urna leu essa mídia. Em 212 seções, 206 com UE2015 e 6 com UE2013, o programa de votação falhou ao abrir junto com esse erro; todas votaram e encerraram depois. O arquivo `turno2.jez`, que a urna lê dessa mídia, não tem hash publicado ([falha 15](falhas-de-controle-2026.md#15-a-mídia-que-ativou-o-2º-turno-não-tem-hash-público-e-deu-erro-em-quase-todas-as-urnas-alta)).

**Pedido:** informar a causa do erro e do bloqueio, o conteúdo e o hash do `turno2.jez` ([Pedido 10](pedidos-lai-tse-2026.md#pedido-10-mídia-do-2º-turno-e-modelos-de-urna-no-teste-público)).

## 7. Teste de Integridade: horário de encerramento e resultado urna a urna

O art. 69 da Res. TSE 23.673/2021 manda encerrar a votação do Teste de Integridade às 17 horas, e o art. 66-J (incluído pela Res. TSE 23.758/2026) veda o fornecimento da imagem do BU, do RDV e dos logs das urnas do teste. Nas seções reais do 2º turno, 75% das urnas encerraram a partir de 17:01:00 de Brasília. Circulou em 29/10 a 05/11/2026 a alegação de que uma rotina agiria só em urnas encerradas depois desse minuto, fora do alcance do teste. A conferência com os BUs não encontrou diferença entre seções do mesmo local encerradas antes e depois das 17:01 ([encerramento-minuto-t2-2026.md](encerramento-minuto-t2-2026.md)), mas um auditor externo não consegue conferir as urnas do teste.

**Atualização de 19/12/2026.** Os 54 relatórios do TCU sobre o teste foram publicados e lidos ([análise](teste-integridade-tcu-2026.md)):

- Parte das urnas do teste fechou depois das 17h: até 17:56 no PA, no 1º turno. Na PB, no 2º turno, a votação do teste foi até as 19h. Uma rotina ativada depois das 17h teria, portanto, chance de aparecer no teste.
- Houve divergência em ao menos 82 urnas no 1º turno e 38 no 2º, de 648 por turno. Quase todas foram atribuídas a erro de digitação.
- Quatro ficaram sem explicação concluída: AP 4/68, AP 6/134 e RR 4/25 (1º turno) e PA 73/807 (2º turno).
- Nenhum relatório atribui divergência a defeito ou adulteração da urna.
- O TSE tem até 23/01/2027 para publicar o relatório consolidado (Res. TSE 23.673/2021, art. 66, § 3º).

**Pedidos:**

1. Publicar, para cada urna do teste, nos dois turnos, o horário de encerramento registrado pela urna, o resultado do BU e o resultado esperado das cédulas.
2. Publicar as atas e os vídeos das quatro divergências sem conclusão.
3. Nas próximas eleições, encerrar de propósito parte das urnas do teste em horários espalhados, como acontece nas seções.

## 8. Como reproduzir

Os dados e o código que fundamentam este documento estão no repositório do projeto. O catálogo com MD5, SHA-256 e SHA-512 de cada um dos 1.999.485 arquivos baixados está nos anexos da versão [v0.2.1](https://github.com/alissonlinneker/DataUrnas-BR/releases/tag/v0.2.1), com `SHA256SUMS` para conferência. O [relatório de integridade](relatorio-integridade-2026.md) descreve o passo a passo para conferir qualquer seção com ferramentas comuns (`curl` e `shasum`).
