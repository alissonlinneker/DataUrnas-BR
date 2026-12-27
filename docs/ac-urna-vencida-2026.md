# Certificado vencido da AC URNA e urnas trituradas

> **Não é da área técnica?** Comece pela [explicação para leigos](certificado-vencido-explicado.md).

> **Prazo para agir: 07/01/2027.** É o último dia para as entidades fiscalizadoras, entre elas o Ministério Público, pedirem verificação das urnas (Res. TSE 23.673/2021, art. 51). Os lacres são obrigatórios até 12/01/2027 e podem ser removidos a partir de 13/01. Ver o [checklist](#checklist-o-que-precisa-ser-preservado-e-respondido).

Análise de 18/12/2026, revista em 26/12/2026, motivada por duas reportagens de 16 e 17/12/2026 ([Aliados Brasil](https://www.aliadosbrasiloficial.com.br/noticia/tse-admite-uso-de-certificado-digital-vencido-nas-eleicoes-de-2026-auditoria-aponta-quase-200-mil-registros) e [Nuvo News](https://www.nuvonews.com.br/noticia/apos-investigacao-independente-tse-reconhece-que-manteve-certificado-digital-de-urnas-vencido)). Segundo elas, a Ouvidoria do TSE respondeu em 27/11/2026 que o certificado da AC URNA, vencido em 18/07/2026, não foi renovado nem substituído e foi usado em caráter excepcional.

**A posição do TSE.** Segundo as mesmas reportagens, o tribunal afirmou que não identificou comprometimento da autenticidade, da integridade ou da validação criptográfica dos arquivos. O Aliados Brasil registra que a resposta não trouxe documentação técnica adicional. O que este projeto conferiu é compatível com parte dessa afirmação: as assinaturas dos arquivos são válidas.

**O TSE também se manifestou em público.** A [checagem de 18/12/2026](fontes-oficiais/comunicados/fato-ou-boato-certificado-2026.html) afirma que o uso após o vencimento "foi uma decisão técnica deliberada do Tribunal", "deliberada e divulgada antes do pleito". Não traz o ato, a data nem o autor. Até 26/12/2026 só tínhamos lido o título e o resumo. A [resposta ponto a ponto](resposta-tse-certificado-2026.md) compara essa posição com os documentos, e [regra por regra](regras-ac-urna-2026.md) mostra o que a norma da AC URNA mandava fazer.

**Sobre o e-mail da Ouvidoria, a fonte é a imprensa.** Este projeto não teve acesso ao original. As conclusões abaixo saem dos arquivos assinados pelas urnas, não das reportagens.

## Resposta curta

1. **O vencimento está nos arquivos, e a gestão desse certificado cabe ao TSE.** Um em cada cinco boletins de 2026 depende de uma autoridade certificadora vencida. São 199.942 boletins nos dois turnos.
2. **O peso disso depende da regra de validação.** Se toda a cadeia precisa estar válida na hora da conferência, os 199.942 falham. Se basta a autoridade estar válida quando emitiu o certificado da urna, falham só 98 ([os dois modelos](#os-dois-modelos-de-validação)). A norma do TSE segue, na prática, a segunda regra ([item 6.3.2](regras-ac-urna-2026.md#o-que-a-norma-diz-sobre-conferir-assinaturas)).
3. **Ela enfraquece um controle, mas não há sinal de uso indevido.** De cada 10 certificados da AC URNA vistos em 2026, 9 já estavam em boletins de 2022, antes do vencimento. Nenhuma urna aparece com dois certificados, e não foi detectada mudança de voto entre os turnos nos locais comparáveis.
4. **Há uma pergunta para o TSE.** Entre o primeiro e o último certificado tardio vistos há 946 números de série, e só 54 aparecem em boletins. Os outros 892 são lacunas de numeração: podem ser certificados não usados ou números que nunca foram emitidos.
5. **As urnas trituradas, segundo a imprensa, são dos modelos 2010 e 2011.** Nenhuma urna desses modelos aparece nos boletins de 2026. Não localizamos lista pública de números de série que permita confirmar quais aparelhos foram destruídos.
6. **As urnas dessa autoridade foram preparadas depois do vencimento.** No 2º turno, as 99.929 (em 99.957 seções) receberam carga entre 15/09 e 25/10/2026, ao menos 59 dias depois. Houve oportunidade de tratar o caso, e nenhum registro público mostra aviso ([linha do tempo](#o-uso-poderia-ter-sido-barrado)).
7. **O uso foi deliberado, segundo o próprio TSE.** A norma do tribunal manda gerar novas chaves três meses antes do vencimento e tem uma exceção que permite usar o certificado vencido. O parecer que aprovou esse texto foi criado de 40 a 47 dias depois do vencimento ([como se sabe](regras-ac-urna-2026.md#o-parecer-foi-criado-depois-do-vencimento), [o que se sabe](#o-tse-sabia-foi-de-propósito)).
8. **Nada disso prova fraude, e nada disso prova que não houve.** Os dados públicos não permitem verificar o software que rodou em cada urna.

## Correção de um texto anterior deste projeto

O projeto apontou o vencimento em outubro, mas escreveu que a explicação "mais provável" era um certificado renovado, com a mesma chave, que não tinha sido publicado. Segundo a resposta noticiada, não houve renovação. O projeto não tem como verificar isso de forma independente, mas retirou a hipótese dos documentos, porque ela nunca teve prova.

## O certificado vencido

| Medida | Valor |
|---|---:|
| Boletins do 1º turno ligados à AC URNA (UE2013 e UE2015) | 99.985 |
| Boletins do 2º turno | 99.957 |
| Total nos dois turnos | 199.942 |
| Certificados de urna distintos | 101.756 |
| Certificados com data de emissão posterior ao vencimento | 54 |
| Boletins assinados com eles, nos dois turnos | 98 |

A data de emissão é a declarada no próprio certificado pela autoridade que o assinou. Nenhum terceiro a confirma.

O relatório do Observatório citado nas reportagens chegou a 199.884 registros, 101.754 certificados, 54 emitidos após o vencimento e 98 ocorrências. Os dois últimos números são iguais aos nossos e os dois primeiros diferem em 58 e 2. Uma das reportagens cita o DataUrnas-BR como fonte, portanto as duas contagens não devem ser tratadas como totalmente independentes.

O vencimento era previsível. Todos os certificados da AC URNA usados no 2º turno passam da validade dela, a começar pelo mais antigo, de julho de 2013, que vale até 08/04/2027. As UE2015 receberam em 2016 certificados que valem até 2030.

O mesmo desenho existe em uma autoridade que ainda está válida: 2.248 certificados da AC UE2020 vistos no 2º turno vencem depois dela (01/07/2037). Na AC UE2022 não há nenhum.

### O que o vencimento muda

A assinatura matemática continua conferindo: vencer não altera a chave. O que se perde é a garantia de procedimento. Aqui os boletins foram aceitos e totalizados. Logo, ou a validade da autoridade não foi exigida, ou o sistema só a exige no momento da emissão. Neste segundo caso, os 98 boletins com certificado tardio também deveriam ter sido recusados.

Inferência técnica, não fato observado: quem controla a chave de uma autoridade certificadora consegue criar a identidade de uma urna que passa na conferência da cadeia. Isso vale para qualquer autoridade, vencida ou não, e o risco já existia antes de 18/07/2026. Não há indício de uso indevido. O que o vencimento retira é a data-limite de uso da chave.

### Os dois modelos de validação

As normas técnicas reconhecem mais de uma forma de tratar a validade de uma cadeia. O resultado muda muito entre elas:

| Modelo | O que exige | Boletins de 2026 que falham |
|---|---|---:|
| Da RFC 5280 (também chamado de "shell") | Todos os certificados da cadeia válidos no momento da conferência | 199.942 |
| De cadeia ("chain") | A autoridade válida quando emitiu o certificado da urna | 98, dos 54 certificados tardios |

Fontes: [RFC 5280, seção 6.1.3](https://www.rfc-editor.org/rfc/rfc5280.txt) e [ETSI EN 319 102-1](https://www.etsi.org/deliver/etsi_en/319100_319199/31910201/01.03.01_60/en_31910201v010301p.pdf), que define os dois termos.

- **No modelo de cadeia, os outros 199.844 boletins passam.** Certificados de 5.000 dias, que já nasciam com prazo além do da autoridade, são compatíveis com esse modelo. A norma da AC URNA confirma: a chave pública confere, "por tempo indeterminado", assinaturas feitas durante a validade ([item 6.3.2](regras-ac-urna-2026.md#o-que-a-norma-diz-sobre-conferir-assinaturas)).
- **Os 98 falham nos dois modelos.** São o ponto mais forte desta análise.
- **Falta um carimbo de tempo de terceiro.** A hora da assinatura vem do relógio da urna, e a data de emissão vem da autoridade. Sem carimbo independente, o arquivo sozinho não prova quando foi assinado. A coleta com data feita por este projeto cobre parte disso.

### Testes feitos

| Pergunta | Resultado |
|---|---|
| Os certificados já existiam antes do vencimento? | Em 9 de cada 10 casos, sim: o mesmo certificado, com o mesmo SHA-256, já estava em arquivo de urna de 2022 (tabela abaixo) |
| Há incoerência entre número de série e data de emissão? | Não. Nos 99.929 certificados do 2º turno, o número de série e a data seguem a mesma ordem, com 0 inversões |
| Alguma urna aparece com dois certificados da AC URNA entre o 1º e o 2º turno? | 0 |
| Os 54 certificados tardios decidiram algo? | Não. No 2º turno são 53 seções, com 7.878 votos para o 13 e 5.580 para o 22 |
| Os certificados tardios surgiram entre os turnos? | Só 2 dos 53 foram emitidos depois do 1º turno. Outros 44 já tinham sido usados no 1º turno, e 7 foram emitidos antes dele mas só aparecem no 2º |
| Essas 54 urnas tinham sido usadas em 2022? | Nenhuma aparece nos boletins de 2022, e isso é o esperado: nos dados, cada número de urna tem um só certificado, e nenhum dos emitidos a partir de novembro de 2022, em qualquer autoridade, aparece em 2022 |

**O melhor controle contra data falsa: os boletins de 2022.** Um certificado que já estava em arquivo de 2022 não pode ter sido criado depois de 18/07/2026.

| AC URNA em 2026 | Já vistos em 2022 | Total | % |
|---|---:|---:|---:|
| Certificados distintos | 92.307 | 101.756 | 90,7% |
| Boletins do 1º turno | 90.787 | 99.985 | 90,8% |
| Boletins do 2º turno | 90.722 | 99.957 | 90,8% |

Sobram 9.235 boletins do 2º turno sem essa prova: 8.967 com certificado datado de antes de 02/10/2022, 215 entre essa data e o vencimento e 53 depois dele. A prova vale se os pacotes de 2022 que o projeto usou não foram trocados antes do download. Ela trata da idade do certificado e não exclui cópia da chave de uma urna.

**O teste da ordem é mais fraco.** Ele usa dados escritos pela própria autoridade e não detecta data falsa coerente com a série. Não cobre 1.732 certificados vistos só no 1º turno, cuja data não foi guardada; outros 95 têm data e, incluídos, mantêm 0 inversões. A AC UE2020, que é válida, tem 89.423 certificados com data anterior à de algum com número menor, causados por 10 quedas entre números vizinhos. Portanto, uma inversão também não provaria fraude.

**Correções de 21/12/2026.** A versão anterior dizia que o motivo de as 54 urnas não aparecerem em 2022 não era conhecido e dava 1.827 certificados sem data. Também comparava as 0 inversões da AC URNA, contadas de um jeito, com 10 da AC UE2020, contadas de outro. As contas acima usam a mesma medida.

**Reconferência em 18/12/2026:** os arquivos das 53 seções foram baixados de novo do TSE. Os 53 boletins e as 53 assinaturas são idênticos, byte a byte (SHA-512), aos coletados em outubro. Nas 53, o certificado da urna foi assinado pela chave da AC URNA vencida e as assinaturas conferem.

### Os 892 números de série sem registro público

São lacunas de numeração, não certificados que alguém tenha visto. Entre o primeiro e o último certificado com data posterior ao vencimento (20/07 e 19/10/2026) há 946 números de série, e 54 aparecem em boletins. Nas autoridades válidas, no mesmo período, a proporção também é baixa:

| Autoridade | Faixa de séries | Vistos em boletins | % |
|---|---:|---:|---:|
| AC URNA (vencida) | 946 | 54, nos dois turnos | 5,7% |
| AC UE2020 | 867 | 64, só 2º turno | 7,4% |
| AC UE2022 | 1.327 | 151, só 2º turno | 11,4% |

Logo, a maior parte dos números não aparecer em boletins parece rotina (reserva, treinamento, teste e manutenção são explicações possíveis, não confirmadas). Quantos certificados foram de fato emitidos não se sabe: séries podem ter sido puladas, e outras 106, logo antes da faixa, têm data desconhecida (entre 17 e 20/07). Só o registro de emissão do TSE esclarece.

### As urnas da autoridade vencida votam diferente?

Comparação entre seções do **mesmo local de votação**, percentual do 13 entre os dois candidatos, sempre com as mesmas 1.281 seções de 113 locais:

| Medida | AC vencida menos AC válida | IC 95% |
|---|---:|---:|
| 2º turno de 2022 | +0,44 ponto | -0,17 a +1,08 |
| 1º turno de 2026 | +0,66 ponto | +0,10 a +1,25 |
| 2º turno de 2026 | +0,53 ponto | 0,00 a +1,10 |
| Mudança do 1º para o 2º turno | -0,13 ponto | -0,42 a +0,17 |
| Mudança de 2022 para 2026 | +0,09 ponto | -0,35 a +0,53 |

Há uma diferença pequena e sensível à amostra. Não foi detectada mudança entre os turnos nem desde 2022, mas os intervalos admitem cerca de meio ponto. **O teste não identifica a causa e não representa o país:** poucos locais misturam os dois tipos de urna, e quase todos são de SP.

Duas contas que não dependem desse teste (votos do 2º turno, sem o exterior):

- Para inverter o resultado só com essas urnas, seria preciso ter desviado 8,88 pontos percentuais, em média, em todas elas.
- Sem contar nenhum voto delas, o 13 ainda fica à frente por 3.316.317 votos.

## O uso poderia ter sido barrado?

**Sim, em mais de um momento.** O certificado venceu em 18/07/2026, às 18h59 de Brasília. Tudo o que importa para a eleição veio depois.

| Data | O que ocorreu | Dias após o vencimento |
|---|---|---:|
| 18/07/2026 | A AC URNA vence | 0 |
| 20/07/2026 | Primeiro dos 54 certificados de urna com data posterior ao vencimento. Até 03/08 foram ao menos 18 | 2 |
| 31/08 a 04/09/2026 | [Compilação](https://www.tse.jus.br/comunicacao/noticias/2026/Agosto/comeca-hoje-31-cerimonia-de-compilacao-assinatura-digital-e-lacracao-dos-sistemas-das-eleicoes-2026) e [lacração](https://www.tse.jus.br/comunicacao/noticias/2026/Setembro/sistemas-das-eleicoes-gerais-de-2026-sao-assinados-digitalmente-e-lacrados-pelo-tse) dos sistemas | 44 a 48 |
| **27/08 a 03/09/2026** | **[Criação do Parecer CTTI nº 388](regras-ac-urna-2026.md#o-parecer-foi-criado-depois-do-vencimento), que aprovou a norma com a exceção** | **40 a 47** |
| **03/09/2026** | **Criação do PDF com a [exceção para o certificado vencido](regras-ac-urna-2026.md#a-exceção)** | **47** |
| **15/09 a 25/10/2026** | **Carga das 99.929 urnas dessa autoridade usadas em 99.957 seções do 2º turno. Todas depois do vencimento** | **59 a 99** |
| 27/09/2026 | A chave vencida assina a [lista de certificados bloqueados](regras-ac-urna-2026.md#a-chave-vencida-continuou-assinando) | 71 |
| 03/10/2026 | Data do PDF da exceção no servidor do TSE | 77 |
| 04/10/2026 | 1º turno: 99.985 boletins dessa autoridade | 78 |
| 25/10/2026 | 2º turno: 99.957 boletins dessa autoridade | 99 |

- **2º turno:** a data de carga está no próprio boletim assinado, nas 99.957 seções.
- **1º turno:** a correspondência efetivada, publicada pelo TSE, dá a data de carga das 99.985 seções: de 15/09 a 04/10/2026, todas depois do vencimento.
- **Nenhum registro público mostra aviso.** Lemos 18,7 milhões de linhas dos sistemas de preparação das 28 UFs e os logs de 183 urnas do 2º turno (leitura única, sem script publicado). Não há mensagem sobre certificado vencido, cadeia ou revogação, nem nas urnas das autoridades válidas. Silêncio no log não prova que a checagem não existe: emissão, recepção e totalização não têm log público.
- **O programa de conferência que o TSE oferece ao público também não confere a data.** O pacote de formatos com arquivos de 11/09/2026, 55 dias depois do vencimento, traz embutido o certificado vencido, e a função `valida_certificado` verifica só a assinatura ([detalhes](resposta-tse-certificado-2026.md#o-programa-de-conferência-do-tse-traz-o-certificado-já-vencido)). É indício, não prova, de como funciona o sistema interno.

<a id="o-certificado-vencido-e-o-software-da-urna"></a>
**Na UE2015, a AC URNA está acima das chaves que conferem o software.** A apresentação [Hardware da UE2015](https://www.justicaeleitoral.jus.br/tps/arquivos/2021/apresentacao-7-tps-2021-cotel-urna-eletronica.pdf), feita pelo TSE no teste público de 2021, mostra a AC URNA como emissora dos certificados "Inicializador" e "Oficial" (slide 13). A chave "Inicializador" serve para conferir o programa de partida (BIOS). No uso oficial, a chave "Oficial" serve para conferir o carregador e o sistema da urna (slides 16 a 18). As conferências são feitas com o módulo de segurança (MSD), e, se a assinatura não for válida, a partida é interrompida (slides 21 a 23). O documento não diz se a data de validade é conferida, e as urnas ligaram normalmente depois do vencimento. Ele é de 2021 e trata da UE2015. A [norma da AC URNA](fontes-oficiais/autoridades-certificadoras/DPC-PC-ACURNA.pdf), em PDF de 03/09/2026, confirma o vínculo para os modelos de 2009 a 2015: ela prevê certificados "emitidos especialmente para encadeamento de segurança de software das urnas eletrônicas" (itens 1.1, 3.4, 4.1.2 e 4.3.2). A norma não detalha o uso na partida da UE2013. A emissão deles deve ser comunicada ao Diretor-Geral "por meio de documento protocolizado", que pode ser pedido.

**Correção (26/12/2026).** Até esta data o projeto dizia: "Não encontramos sinal de que ela assine o software, que usa outra chave". Estava errado, pelo documento acima.

**O vencimento não impede compilar o código.** Em teste de 22/12/2026, um programa com o certificado vencido dentro foi compilado com todos os avisos ligados, sem nenhum aviso ([etapa por etapa](certificado-vencido-explicado.md#etapa-por-etapa-deveria-ter-parado)).

**O programa público de conferência já não olhava a data em 2024.** A função `valida_certificado` é idêntica, byte a byte, na versão de 2024 e na de 2026. Isso pesa contra a hipótese de mudança feita às pressas para aceitar o certificado vencido. Vale para o programa público, não para o sistema interno, que não conhecemos.

### Dava para renovar?

**No plano matemático, sim, sem trocar chave nem certificado das urnas.** Em laboratório, com uma autoridade de teste de mesmo formato, um certificado renovado com a mesma chave fez as assinaturas antigas voltarem a passar na conferência. Se fosse preciso gravar o certificado novo nas urnas, isso caberia na carga, que ocorreu depois do vencimento.

- **Detalhe prático:** o certificado da urna aponta para o número de série 3 da autoridade. Com um número novo, o OpenSSL recusa e o Java aceita. Conferimos um certificado real de cada modelo.
- **O que a norma previa:** a da autoridade-raiz marca "Não se aplica" para a reemissão "por troca do prazo de validade" ([itens 4.6 e 4.7](fontes-oficiais/autoridades-certificadoras/DPC-PC-ACRAIZUE.pdf), p. 16 e 17). O caminho escrito era gerar chaves novas (item 5.6). O certificado da raiz é público e vale até 17/07/2028.
- **Limite:** o validador do TSE não é público. Não sabemos se havia outro impedimento.
- **Substituir essas urnas não era simples:** eram 99.957 seções no 2º turno, contra [48.815 urnas de contingência](https://www.tse.jus.br/eleicoes/eleicoes-2026-content/boletim-de-urna-2o-turno/18-00/relatorio_quadro_geral_quantitativos) no país. Isso não prova que a falta de urnas motivou o uso.

## O TSE sabia? Foi de propósito?

| Pergunta | Resposta | Prova |
|---|---|---|
| O TSE tinha a data? | **Provado** | Está no certificado que a cadeia do próprio TSE emitiu em 2011 e que o tribunal distribuiu em 25/09/2024, no pacote de formatos |
| O uso dessas urnas em 2026 estava planejado? | **Provado** | Estudo técnico do Pregão 90005/2026, de 29 e 30/10/2024: "optou-se por estender sua utilização até o pleito de 2026" (UE2013), e as UE2015 têm "previsão de última utilização nas Eleições 2026" ([contratação no PNCP](https://pncp.gov.br/api/consulta/v1/orgaos/00509018000113/compras/2026/107)) |
| Esse estudo tratou do vencimento? | **Provado que não** | O texto não cita certificado digital, criptografia nem a AC URNA |
| Alguém percebeu antes da eleição? | **Sim, segundo o TSE** | A [checagem de 18/12/2026](fontes-oficiais/comunicados/fato-ou-boato-certificado-2026.html) afirma que a decisão foi "divulgada antes do pleito". O arquivo com a exceção foi criado em 03/09/2026 ([detalhes](regras-ac-urna-2026.md#a-exceção)) |
| Houve decisão formal antes da eleição? | **Declarada, sem o ato** | A declaração da AC URNA cita o "Parecer CTTI nº 388 (3756469)", sem data. O parecer não é público |
| E antes do vencimento? | **Não é o que os números indicam** | O parecer foi criado entre 27/08 e 03/09/2026, pela [ordem dos números no sistema do TSE](regras-ac-urna-2026.md#o-parecer-foi-criado-depois-do-vencimento). O certificado venceu em 18/07 |
| O uso foi deliberado? | **Sim, segundo o TSE** | "Foi uma decisão técnica deliberada do Tribunal" |
| Houve intenção de alterar votos? | **Não provado, e sem nenhum indício encontrado** | Decidir usar um certificado vencido não é o mesmo que fraudar |

**O que se pode afirmar:** o TSE tinha a data e o plano de uso quase dois anos antes, não publicou chaves novas nem certificado renovado e afirma ter decidido usar o vencido. Não localizamos a divulgação que o tribunal diz ter feito. É uma exceção assumida, sem o ato que a aprovou. Não é prova de fraude.

**O que ainda falta:** o parecer, com data e autoria, e a versão anterior do documento. O parecer que aprovou a versão 1.1 é [posterior ao vencimento](regras-ac-urna-2026.md#o-parecer-foi-criado-depois-do-vencimento). Se a versão 1.0 já tinha a exceção, a decisão foi planejada. Se não tinha, a regra foi mudada com o certificado já vencido. O [Pedido 11](pedidos-lai-tse-2026.md#pedido-11-regras-da-ac-urna-exceção-e-certificados-bloqueados) pede os dois.

**Correção (26/12/2026).** Até esta data o projeto respondia que não estava provado que alguém tivesse percebido o vencimento nem que o uso fosse deliberado. O TSE afirma que foi, no texto completo da checagem.

## A eleição poderia ter ocorrido assim?

Não somos advogados. Isto é leitura de texto legal, não parecer.

- **Norma que proibisse ou autorizasse:** as Resoluções 23.673, 23.751, 23.760 e 23.763, esta lida em 26/12/2026, não tratam da validade do certificado da urna. A regra está em norma interna, a [declaração da AC URNA](regras-ac-urna-2026.md), que limita a chave ao período de validade e, por exceção, permite usar o certificado vencido.
- **Contraste:** a mesma Res. 23.673 (art. 22, § 1º) manda conferir a validade do certificado das **entidades fiscalizadoras**. Sobre o da urna, silencia.
- **Boa prática:** contrariada nos 54 certificados emitidos depois do vencimento, que falham nos dois modelos de validação.
- **Nulidade:** certificado vencido não aparece nas hipóteses dos arts. 220 a 222 do [Código Eleitoral](https://www2.camara.leg.br/legin/fed/lei/1960-1969/lei-4737-15-julho-1965-356297-normaatualizada-pl.html), e o art. 219 exige demonstração de prejuízo. O art. 224 só prevê nova eleição se a nulidade atingir mais da metade dos votos; os boletins dessa autoridade são cerca de 20% do comparecimento. Não encontramos decisão do TSE sobre certificado vencido.
- **O que não depende de anular votos:** pedir documentos, verificar e preservar as urnas e apurar responsabilidade administrativa.

## As urnas destruídas

As duas reportagens que motivaram esta análise não falam de destruição de urnas. O recolhimento das urnas antigas começou em fevereiro de 2026, antes da eleição. Segundo o TSE, as usadas em 2026 seguem lacradas e servidores do tribunal acompanham o descarte. Outras reportagens registram, entre 9 e 13/11/2026, uma etapa de **trituração** em Guarulhos (SP) de urnas dos modelos 2010 e 2011 ([Jornal Mais Bragança](https://jornalmaisbraganca.com.br/2026/11/17/justica-eleitoral-inicia-descarte-de-urnas-eletronicas-antigas-em-guarulhos/), [Aos Fatos](https://www.aosfatos.org/noticias/tse-urnas-eleicoes-2026/)). Nenhuma fonte encontrada menciona queima ou incineração. Os projetos básicos dos contratos não foram lidos, portanto isso não prova que não houve.

Quantidades e datas abaixo vêm da Justiça Eleitoral, diretamente ou pela imprensa. São citadas como alegação, não como prova.

| Lote | Quantidade | Quando |
|---|---|---|
| UE2009 | 195.227 | recolhidas até outubro de 2024 ([CNJ](https://www.cnj.jus.br/justica-eleitoral-destina-mais-de-195-mil-urnas-eletronica-para-descarte-ambientalmente-correto/)) |
| UE2010 e UE2011 | 146.950 previstas ([Fato ou Boato](https://www.justicaeleitoral.jus.br/fato-ou-boato/checagens/2026/e-falso-que-urnas-usadas-nas-eleicoes-2026-estejam-sendo-destruidas), lido em 19/12/2026: 129.413 já recolhidas) | recolhimento desde fevereiro de 2026, conclusão prevista para março de 2027 |

O que os arquivos assinados permitem checar sem depender do TSE:

| Modelo | Urnas distintas vistas em 2022 | Vistas de novo em 2026 |
|---|---:|---:|
| UE2009 | 50.358 | 0 |
| UE2010 | 97.299 | 0 |
| UE2011 | 28.364 | 0 |
| UE2013 | 26.006 | 11.304 |
| UE2015 | 87.496 | 81.003 |
| UE2020 | 194.679 | 173.353 |

- **Para 2026:** nenhum boletim dos dois turnos saiu de urna 2009, 2010 ou 2011. Se só esses modelos foram triturados, nenhuma urna que recebeu voto em 2026 foi destruída.
- **Para 2022:** as urnas UE2010 e UE2011 fizeram 120.683 boletins do 2º turno, 25,6% do total. Os arquivos públicos delas existem e as 120.683 assinaturas conferem. Com a destruição pode se perder a chance de perícia do aparelho, se a memória ainda guardasse dados de 2022, o que não foi verificado.
- **O que não dá para confirmar:** quais aparelhos entraram na trituradora. Não foi encontrada lista pública de números de série ou de patrimônio, nem laudo, nem notícia de fiscal de fora da Justiça Eleitoral. Segundo o Jornal Mais Bragança, a empresa deve entregar um relatório conclusivo no término dos trabalhos, previsto para março de 2027. A falta de laudo hoje, portanto, não é descumprimento.

**Teste de coerência nos estados com número publicado.** Se a quantidade entregue fosse menor que a de urnas do modelo vistas nos boletins de 2022, faltariam aparelhos. Não faltam:

| Estado | Modelo | Entregues, segundo o TRE | Vistas em boletins de 2022 |
|---|---|---:|---:|
| TO (13/03/2026) | UE2010 | 997 | 903 |
| TO (13/03/2026) | UE2011 | 349 | 321 |
| PI (27 e 28/04/2026) | UE2010 | 2.127 | 1.788 |
| PI (27 e 28/04/2026) | UE2011 | 912 | 801 |

Esses dois lotes foram entregues antes da eleição de 2026. Os números dos TREs ([TO](https://www.tre-to.jus.br/comunicacao/noticias/2026/Marco/tre-to-encaminha-mais-de-1-3-mil-urnas-eletronicas-para-descarte-ecologico), [PI](https://www.tre-pi.jus.br/comunicacao/noticias/2026/Abril/tribunal-destina-mais-de-3-mil-urnas-para-descarte-ambientalmente-correto)) foram lidos no índice de busca, porque as páginas recusaram o acesso. O teste vale só para quantidade, não para identidade dos aparelhos.

**O que provaria destruição de prova de 2026:** o número de uma urna usada em 2026 na lista das destruídas. Este projeto tem o número de todas as urnas que geraram boletim. A lista das 218.542 urnas vistas em 2022 e ausentes dos boletins de 2026 está em `data/parquet/2026/t2/ac_urna_vencida/urnas_2022_ausentes_2026.csv.gz`. Ausente não quer dizer destruída: a urna pode ter ficado de reserva.

### O próximo descarte que importa

As UE2013 usadas em 2026 dependem da autoridade vencida. O termo de referência do [Pregão TSE 90005/2026](https://pncp.gov.br/pncp-api/v1/orgaos/00509018000113/compras/2026/107/arquivos/1), item 3.3.2.1, diz: "As urnas modelo UE2013 serão excluídas do contrato no mês de dezembro de 2026". É saída do contrato de manutenção, não ordem de destruição. Mas indica fim de uso do modelo que assinou 11.921 boletins no 1º turno e 12.455 no 2º, e torna a preservação delas urgente.

## Os boletins mudaram depois da eleição?

Varredura de 19/12/2026 contra o que o TSE serve hoje:

| Conferência | Arquivos | Diferentes, ausentes ou novos |
|---|---:|---:|
| Pacotes de hoje x manifesto publicado em 05/11 (tamanho e CRC-32 de cada boletim e de cada assinatura, 56 pacotes) | 1.996.828 | 0 |
| Boletins do 2º turno: manifesto de novembro x coleta de 25 e 26/10 (SHA-512) | 499.207 | 0 |

Uma releitura byte a byte, que baixa cada boletim e cada assinatura de novo e refaz o SHA-512, terminou em 22/12/2026 nos dois turnos: 1.996.828 arquivos, sem nenhuma diferença. Os detalhes ficam na [reconferência, seção 6](reconferencia-dezembro-2026.md#6-releitura-byte-a-byte-dos-boletins). O [acervo](acervo-bu-2026.md) guarda o SHA-512 de cada boletim, portanto qualquer troca futura pode ser provada.

**Limite:** isso prova que o arquivo não mudou depois da coleta. Não prova o que aconteceu dentro da urna antes de o boletim ser gerado.

## O que ainda poderia ser manipulado sem aparecer aqui

1. **O software da urna.** Um programa alterado geraria boletim, registro de votos e log coerentes e assinados. A assinatura de software não pode ser conferida por fora: o TSE não divulga a chave pública.
2. **A chave da autoridade certificadora.** Não localizamos registro público das emissões feitas com ela depois de 18/07/2026.
3. **A revogação.** As listas foram obtidas em 26/12/2026. A da AC URNA tem só três bloqueios, diante de 1.412 reparos de placa-mãe, e a da autoridade-raiz está vencida desde 03/11/2024 ([detalhes](regras-ac-urna-2026.md#placas-mãe-reparadas-e-certificados-bloqueados)). Nenhum certificado bloqueado foi usado em 2026.
4. **A raiz da cadeia.** Resolvido em 26/12/2026: os certificados da AC RAIZ UE e da AC URNA v2 foram obtidos, e a cadeia [confere até a raiz](regras-ac-urna-2026.md#o-que-confere).

A verificação mais forte que não depende do TSE continua sendo comparar o boletim impresso na porta da seção com o arquivo publicado. As 98 ocorrências com certificado tardio são boas candidatas para começar.

## Checklist: o que precisa ser preservado e respondido

> Este projeto é uma auditoria independente de dados públicos. O autor não é advogado, e nada aqui é orientação jurídica. A lista está aberta para que partidos, entidades fiscalizadoras, Ministério Público, advogados, jornalistas e cidadãos decidam o que fazer com ela.

**Prazo para agir: 07/01/2027.**

| Data | O que acontece | Fonte |
|---|---|---|
| **07/01/2027** | Último dia para as entidades fiscalizadoras pedirem verificação dos sistemas depois da eleição, com fatos, indícios e plano de trabalho | [Res. 23.673/2021](https://web.archive.org/web/20261220142126/https://www.tse.jus.br/legislacao/compilada/res/2021/resolucao-no-23-673-14-de-dezembro-de-2021), art. 51; [calendário, Res. 23.760/2026](https://web.archive.org/web/20261210193208/https://www.tse.jus.br/legislacao/compilada/res/2026/resolucao-no-23-760-de-2-de-marco-de-2026) |
| 12/01/2027 | Último dia dos lacres obrigatórios nas urnas e nas mídias de carga e de votação. **Exceção:** a urna que deu defeito no dia e foi substituída pode ir para manutenção "a qualquer tempo" (art. 272, § 1º). É também o último dia para as entidades pedirem relatórios e cópias de arquivos com cadeia de custódia | Res. 23.751/2026, art. 272; Res. 23.673/2021, art. 48; [Justiça Eleitoral](https://www.justicaeleitoral.jus.br/fato-ou-boato/checagens/2026/e-falso-que-urnas-usadas-nas-eleicoes-2026-estejam-sendo-destruidas) |
| 13/01/2027 | Os lacres podem ser removidos e as mídias, formatadas, se o conteúdo não for objeto de processo **judicial** | Calendário, Res. 23.760/2026 |
| 13/01/2027 | Cópias de segurança e meios de armazenamento podem ser descartados, e os sistemas, desinstalados, se não houver **procedimento administrativo** nem processo judicial sobre a votação | Calendário, Res. 23.760/2026; Res. 23.673/2021, art. 82 |

**Quem pode pedir a verificação** (Res. 23.673/2021, art. 6º): partidos, federações e coligações, OAB, Ministério Público, Defensoria Pública, Congresso Nacional, CGU, Polícia Federal, SBC, Confea, CNJ, CNMP, TCU e outras entidades e universidades habilitadas pela norma. **O cidadão não está na lista.** O caminho dele é provocar uma dessas entidades a tempo, por exemplo com a [representação ao Ministério Público Eleitoral](pedidos-lai-tse-2026.md#representação-ao-ministério-público-eleitoral-verificação-e-preservação-das-urnas).

**Cuidado antes de questionar o sistema em juízo ou perante a Justiça Eleitoral.** O art. 85-A da mesma resolução exige indícios substanciais atestados por profissional habilitado e prevê multa por atuação temerária ou má-fé. Procure orientação profissional.

**Preservar**

- [ ] As urnas UE2013 e UE2015 usadas em 2026, começando pelas 54 cujo certificado tem data posterior ao vencimento. O termo de referência do Pregão TSE 90005/2026 prevê a saída das UE2013 do contrato de manutenção em dezembro de 2026.
- [ ] As memórias e mídias dessas urnas, e os registros do sistema que emitiu os certificados.
- [ ] As mídias de resultado do 2º turno, começando pelas das [212 seções em que o programa de votação falhou ao abrir](falhas-de-controle-2026.md#15-a-mídia-que-ativou-o-2º-turno-não-tem-hash-público-e-deu-erro-em-quase-todas-as-urnas-alta). A partir de 13/01/2027 elas podem ser formatadas.
- [ ] As urnas UE2010 e UE2011 ainda não trituradas, até a conferência por entidade externa.

**Publicar**

- [ ] O ato que autorizou o uso da AC URNA vencida: data, responsável e justificativa técnica.
- [ ] O ato pelo qual o TSE diz que "revalidou o uso do certificado", e a configuração da recepção: ela aceita a "validade estendida e excepcional" do item 4.5.2 da norma? Foi por ela que os 98 boletins com certificado tardio passaram?
- [ ] A data em que o TSE identificou o vencimento, e o Parecer CTTI nº 388, com data e autoria.
- [ ] A versão 1.0 da declaração da AC URNA e o histórico de modificações.
- [ ] O total de placas-mãe retiradas desde 2022 e os bloqueios de certificado pedidos.
- [ ] Os alertas, chamados e processos internos sobre o vencimento, e a informação dada às entidades fiscalizadoras na cerimônia de lacração, 48 dias depois dele.
- [ ] A razão de a geração de chaves e a compilação ficarem [fora dos testes públicos](testes-publicos-seguranca.md), apesar da recomendação da comissão avaliadora.
- [ ] O registro de emissão da AC URNA para todas as séries acima de 3452474: série, urna, data, operador e motivo.
- [ ] O motivo de cada uma das 54 emissões com data posterior ao vencimento.
- [x] A lista de certificados bloqueados e os certificados das raízes. Públicos e guardados em [fontes oficiais](fontes-oficiais/README.md) em 26/12/2026.
- [ ] A lista de números de série e de patrimônio das urnas destruídas, por modelo, estado e data.
- [ ] Os projetos básicos e os laudos de destruição dos contratos TSE 52/2023 e 53/2025, incluindo o tratamento das memórias.
- [ ] A explicação para a diferença de cerca de 5,9 mil urnas UE2010 e UE2011 entre as compradas (152.835) e as previstas para descarte (146.950).

**O que qualquer pessoa pode fazer**

- [ ] Enviar a [representação ao Ministério Público Eleitoral](pedidos-lai-tse-2026.md#representação-ao-ministério-público-eleitoral-verificação-e-preservação-das-urnas) o quanto antes. O pedido de verificação só pode ser feito até 07/01/2027.
- [ ] Comparar fotos de boletins impressos, afixados na seção, com o arquivo publicado. É o teste mais forte que não depende do TSE.
- [ ] Pedir os itens acima pela Lei de Acesso à Informação e publicar a resposta. Os [textos prontos](pedidos-lai-tse-2026.md) estão neste repositório. Um pedido com parte desses pontos foi enviado em 19/12/2026, antes de os itens mais recentes entrarem na lista.

## Como reproduzir

Estes comandos leem arquivos derivados que ficam fora do git, por serem grandes ([certificados](certificados-2turno-2026.md) e [dados abertos](confronto-dados-abertos-2026.md) explicam como gerá-los). Num clone limpo, só o resultado está disponível.

```sh
uv run --no-project --with duckdb --with pandas --with numpy --with pytz \
  python scripts/ele2026/ac_urna_vencida.py
```

A tabela dos certificados já vistos em 2022 e a medida de inversões por autoridade saem desta consulta, no DuckDB, a partir da raiz do repositório:

```sql
CREATE MACRO emissor(x) AS regexp_extract(x, 'CN=([^,]+)', 1);
CREATE TABLE t1 AS SELECT cert_sha256 h FROM 'data/parquet/2026/integridade/secoes.parquet'
  WHERE emissor(cert_issuer) = 'AC URNA';
CREATE TABLE t2 AS SELECT emissor AS ac, cert_sha256 h, ('0x' || serial)::UBIGINT s, not_before::TIMESTAMP nb
  FROM 'data/parquet/2026/t2/certificados/secoes.parquet';
CREATE TABLE v22 AS SELECT DISTINCT cert_sha256 h FROM 'data/parquet/2022/integridade/secoes.parquet'
  WHERE cert_sha256 IS NOT NULL;

SELECT 'boletins 1T' k, count(*) FILTER (h IN (FROM v22)) em_2022, count(*) total FROM t1
UNION ALL SELECT 'boletins 2T', count(*) FILTER (h IN (FROM v22)), count(*) FROM t2 WHERE ac = 'AC URNA'
UNION ALL SELECT 'certificados', count(*) FILTER (h IN (FROM v22)), count(*)
  FROM (SELECT h FROM t1 UNION SELECT h FROM t2 WHERE ac = 'AC URNA');

SELECT ac, count(*) FILTER (nb < maximo) abaixo_do_maximo, count(*) FILTER (nb < anterior) quedas_vizinhas
FROM (SELECT *, max(nb) OVER (PARTITION BY ac ORDER BY s ROWS UNBOUNDED PRECEDING) maximo,
             lag(nb) OVER (PARTITION BY ac ORDER BY s) anterior
      FROM (SELECT DISTINCT ac, s, nb FROM t2)) GROUP BY ac;
```

Saída do script: `data/parquet/2026/t2/ac_urna_vencida/resumo.json`. Lista das 53 seções do 2º turno: [certificados do 2º turno](certificados-2turno-2026.md#ac-urna-com-certificado-publicado-vencido). A seção do 1º turno que completa os 54 é PE 24198/0056/0102.
