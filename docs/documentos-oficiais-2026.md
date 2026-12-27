# O que documentos oficiais mostram sobre os controles da eleição de 2026

Levantamento de 22/12/2026 em contratos, estudos técnicos, relatórios e respostas de órgãos públicos. **Nenhum documento lido mostra voto, boletim ou soma alterados.** Eles mostram controles que falharam, ficaram sem registro público ou não podem ser conferidos de fora.

## 1. Os cofres das chaves das urnas ficaram 13 meses sem suporte

O TSE guarda em 12 equipamentos (HSM) as chaves privadas da autoridade que certifica as urnas, a AC-Urna.

- **O alerta, de 04/10/2024:** a não substituição ou reparo do equipamento defeituoso implica "maior risco de perda das chaves privadas da AC-Urna, com consequências catastróficas a ponto de impedir a atualização do software da urna para uso nas Eleições Gerais de 2026" ([demanda, SEI 2979893](https://pncp.gov.br/pncp-api/v1/orgaos/00509018000113/compras/2026/115/arquivos/2)).
- **A situação, em 10/04/2025:** "A garantia de tais equipamentos vigorou até 27 de dezembro de 2024. Desde então os equipamentos continuam operacionais, com alguma redundância, mas sem serviço de suporte" ([estudo técnico, SEI 3203003](https://pncp.gov.br/pncp-api/v1/orgaos/00509018000113/compras/2026/115/arquivos/3)).
- **A solução:** o [contrato TSE 4/2026](https://pncp.gov.br/app/contratos/00509018000113/2026/88), assinado entre 23 e 26/01/2026.
- **O mesmo estudo cita as urnas do certificado vencido:** diz que as chaves da AC-Urna para as UE2013 e UE2015 "também estão residentes nos mesmos equipamentos". A busca por "vencimento", "expira", "validade" e "18/07" nesse estudo não encontrou menção ao fim do certificado, que venceria 15 meses depois.

**O que prova:** a equipe responsável pela AC-Urna planejou a continuidade dela para 2026, com risco grave descrito por escrito, e houve 13 meses sem suporte. **O que não prova:** perda, cópia ou uso indevido de chave. O risco descrito é de ficar sem as chaves. Também não prova que perceberam o vencimento.

## 2. Sistemas adaptados na noite do 2º turno, sem registro público do que mudou

- **24/10/2026:** depois da conferência de véspera, o presidente do TSE disse que ela "atesta que nenhuma linha de programa foi alterada, omitida ou acrescentada" ([TSE](https://www.tse.jus.br/comunicacao/noticias/2026/Outubro/tse-verifica-os-sistemas-eleitorais-na-vespera-do-2o-turno-das-eleicoes-2026)).
- **25/10/2026:** a prorrogação da votação "exigiu adaptações nos sistemas e nas rotinas de apuração" ([TSE](https://www.tse.jus.br/comunicacao/noticias/2026/Outubro/presidente-do-tse-anuncia-reeleicao-de-lula-e-faz-balanco-do-2o-turno-das-eleicoes-2026)).
- **A norma:** mudança de programa depois da lacração deve ser autorizada por quem preside o TSE, divulgada no site e comunicada às entidades fiscalizadoras (Res. TSE 23.673/2021, art. 28). No dia da eleição, os procedimentos são aferidos pelas entidades presentes (art. 29, § 4º).

**O que prova:** o tribunal declara que mexeu em sistemas ou rotinas depois da conferência. **O que não prova:** troca de programa ou descumprimento da norma. Pode ter sido só pausa ou configuração. Não localizamos ata nem aviso, e o Diário da Justiça Eletrônico não abriu. A soma refeita por este projeto é igual à oficial.

## 3. O programa de divulgação travou no 1º turno e não está na lista de hashes

- **04/10/2026:** "uma contenção no processamento de dados paralisou um dos módulos dos sistemas utilizados para divulgar os resultados na internet". O TSE informou que uma "nova rotina técnica está em desenvolvimento para evitar interrupções" ([checagem de 06/10](https://www.justicaeleitoral.jus.br/fato-ou-boato/checagens/2026/e-falso-que-a-interrupcao-na-divulgacao-dos-resultados-tenha-fraudado-o-resultado-do-1o-turno-para-presidente)).
- As 32 listas oficiais de hashes que guardamos são de 01 e 02/09/2026, e nenhuma cita um módulo de divulgação.

**O que prova:** um programa usado na noite da eleição falhou, seria mudado e está fora da lista pública. **O que não prova:** que a nova rotina foi instalada, nem efeito no voto. Se foi, e se o programa era um dos lacrados, a mudança teria de ser divulgada no site (Res. TSE 23.673/2021, art. 28). Não localizamos aviso. A divulgação só exibe a soma, que refizemos a partir dos boletins.

## 4. A urna não identifica o mesário, segundo o próprio TSE

> "a urna verifica se o número informado é de um título eleitoral. Essa verificação não equivale a confirmar que a pessoa diante do equipamento é a titular daquela inscrição."

Fonte: [checagem de 23/11/2026](https://www.justicaeleitoral.jus.br/fato-ou-boato/checagens/2026/repeticao-de-titulo-em-logs-de-urnas-nao-comprova-existencia-de-mesarios-virtuais). O mesmo texto diz que a digital de quem não é eleitor da seção fica guardada e vai ao TSE, para eventual questionamento. Existe, portanto, um caminho para identificar, que não é público.

## 5. Pernambuco: liberados sem digital e sem assinatura no caderno

Quem vota sem a digital tem de assinar o caderno. É o único registro em papel dessa liberação. Em 13/11/2026, o TRE-PE respondeu a um pedido de outro auditor sobre seções escolhidas por ele no 1º turno ([resposta, com dados pessoais cobertos](https://github.com/Gabriel-Alexandre/investigacao-hipoteses-segundo-turno-2026/tree/main/dados/lai/tre-pe-2026-11-13)).

| Seção (Caruaru) | O que o cartório informou |
|---|---|
| 105/247 | De 24 liberados sem digital, 18 assinaram e **6 não assinaram** |
| 105/318 | Encontradas **4 assinaturas**. O boletim registra 36 liberados. O cartório ressalva que a contagem, sozinha, não confirma a correspondência |
| 105/356 | De 5 liberados, 5 assinaram |
| 106/321 | O cartório cita 29 liberados sem digital e diz que para "alguns" "não constam as devidas assinaturas". O boletim do 1º turno registra 25; 29 é o número do 2º |
| 106/325 | O cartório diz que "a grande maioria dos 14" liberados não teve a assinatura colhida. O boletim do 1º turno registra 11; 14 é o número do 2º |

**Ressalva (22/12/2026):** nas duas seções da zona 106, o número citado pelo cartório é o do 2º turno, embora a resposta trate do 1º. Pode ter havido mistura dos dois turnos, o que enfraquece essas duas linhas. Na 105/247, o cartório informou 24 e o boletim registra 25.

- **A explicação dos cartórios:** erro dos mesários, filas e confusão sobre quem deveria assinar. Em várias seções, quem votou com digital assinou sem precisar.
- **O problema de controle:** mais de um cartório escreveu que a contagem de assinaturas "não serve como um indicador de auditoria". Se o caderno não serve, essa liberação não tem controle fora da urna.
- **O que não prova:** voto no lugar de outra pessoa. Nas cinco seções com faltas examinadas (estas quatro e a 101/724, de Jaboatão, em que há 104 assinaturas para 108 eleitores que deveriam assinar, pela soma do boletim), o voto não pende para um lado só em relação às vizinhas do mesmo local. São poucas seções, escolhidas por já parecerem estranhas, e não representam o estado.
- **O que fecharia a questão:** conferência do caderno por amostra sorteada, em todos os estados.

## 6. Teste público de 2025: correções aceitas sem repetir o ataque

O TSE afirmou em 28/08/2026 que os investigadores "repetiram os procedimentos e confirmaram a eficácia das correções". O [compêndio oficial do teste](https://www.tse.jus.br/eleicoes/eleicoes-2026-content/arquivos/compendio-teste-publico-de-seguranca-dos-sistemas-eleitorais-de-2025-teste-publico-da-urna/@@display-file/file/compendio_seprevok_final__1_.pdf) registra outra coisa em parte dos casos:

- num achado, o investigador "não realizou nenhum tipo de teste propriamente dito": conferiu versões e código;
- em outro, "optou por não executar as mesmas etapas" e analisou a correção no código;
- no do Gedai-UE, sistema que prepara as urnas, a comissão considerou o caso resolvido "sem a realização de teste de confirmação". O relatório da USP, no mesmo compêndio, diz que as etapas foram refeitas. Os dois não coincidem.

**O que não prova:** falha aberta na eleição. O código foi examinado e as correções, aceitas. Nenhum investigador alterou voto.

## 7. A favor do TSE: a emissão tardia tem precedente

Entre 18/07 e 25/10, a AC URNA emitiu 60 certificados em 2022, 78 em 2024 e 53 em 2026, contando só urnas que votaram no 2º turno de 2026. O volume depois do vencimento não é maior que o de antes. O [contrato de manutenção](https://pncp.gov.br/app/contratos/00509018000113/2026/404) prevê troca de placa com novo número e revogação de certificados, o que combina com esse ritmo.

A ligação urna a urna não está provada. O contrato obriga a registrar cada troca, portanto deve existir um chamado para cada uma das 54 urnas. Se existir, a emissão fica explicada. Se faltar, passa a ser indício a investigar.

## O que pedir

Os textos estão nos [pedidos 8 e 9](pedidos-lai-tse-2026.md#pedido-8-registros-de-manutenção-chaves-e-mudanças-de-sistema).
