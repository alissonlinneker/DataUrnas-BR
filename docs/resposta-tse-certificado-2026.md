# O que o TSE diz sobre o certificado vencido, e o que os documentos do próprio TSE mostram

Em dezembro de 2026, o TSE publicou uma checagem no site e um post no X com este texto:

> "É mentira que data do certificado digital coloque em risco a segurança das eleições. Certificado da AC URNA v1 é uma camada adicional de segurança; vencimento não compromete resultados ou a segurança"

Fonte: [checagem na página Fato ou Boato](https://www.justicaeleitoral.jus.br/fato-ou-boato/checagens/2026/e-mentira-que-data-do-certificado-digital-coloque-em-risco-a-seguranca-das-eleicoes), listada com data de 18/12/2026, e post do perfil @TSEjusbr visto em 22/12/2026.

**Atualização (26/12/2026):** a primeira versão desta página se baseava só no post, no título e no resumo, porque o site recusava o acesso. O [texto completo](fontes-oficiais/comunicados/fato-ou-boato-certificado-2026.html) foi lido e guardado, e esta página foi corrigida.

> **Quer entender o assunto do começo?** Veja a [explicação para leigos](certificado-vencido-explicado.md).

## Resposta curta

- **O post não nega o vencimento. Ele o admite:** fala em "vencimento" do certificado da AC URNA v1.
- **O TSE está certo num ponto:** vencer não muda a assinatura, e este projeto não encontrou voto, boletim ou soma alterados.
- **"Camada adicional" é incompleto.** Pelo manual do próprio TSE, é esse tipo de certificado que "permite a validação independente das assinaturas". Para quem está fora do tribunal, não há outra assinatura do arquivo que se possa conferir.
- **O texto completo assume a decisão:** o uso "foi uma decisão técnica deliberada do Tribunal", "divulgada antes do pleito". Não mostra o ato, a data nem onde foi divulgada.
- **A norma do próprio TSE pede outra coisa, e tem uma exceção.** Ela manda gerar novas chaves três meses antes do vencimento e, por exceção, permite usar o certificado vencido. O parecer que aprovou esse texto foi criado entre 27/08 e 03/09/2026, com o certificado já vencido ([como se sabe](regras-ac-urna-2026.md#o-parecer-foi-criado-depois-do-vencimento)).

## Ponto a ponto

| O que o TSE diz | Avaliação | O que os documentos mostram |
|---|---|---|
| O certificado venceu | **Verdadeiro, admitido no próprio post** | Venceu em 18/07/2026, antes dos dois turnos |
| É "uma camada adicional de segurança" | **Incompleto** | O [manual do pacote de formatos de 2026](https://www.tse.jus.br/eleicoes/eleicoes-2026-content/arquivos/formato-arquivos-de-bu-rdv-e-assinatura-digital/@@download/file/formato-arquivos-de-bu-rdv-e-assinatura-digital.zip) descreve duas assinaturas. A de hardware traz "o certificado que permite a validação independente das assinaturas dos arquivos e das tuplas do BU". A de software traz só "a tag do conjunto de chaves", e a chave pública dela não é divulgada. Para o público, a de hardware é a única conferível |
| O vencimento "não compromete resultados" | **Compatível com o que conferimos, com um limite** | As assinaturas conferem e a soma é igual à oficial. Isso não prova qual programa rodou na urna, com certificado válido ou vencido |
| "Decisão técnica deliberada", "divulgada antes do pleito" | **Assumida; divulgação não localizada** | Não achamos aviso nas resoluções nem nas notícias citadas por este projeto. O único documento anterior é um PDF com data de 03/10/2026 no servidor ([detalhes](regras-ac-urna-2026.md#divulgada-antes-do-pleito)) |
| "O TSE revalidou o uso do certificado, sem alterar sua data" | **Declarado, sem o ato** | A checagem não diz quando, por quem nem em que documento. É compatível com a resposta da Ouvidoria relatada pela imprensa, de que não houve renovação nem substituição |
| Trocar exigiria intervenção "urna a urna" | **Plausível; houve manuseio individual depois** | As urnas dessa autoridade passaram por carga individual depois do vencimento. Não sabemos se ela permitiria trocar o certificado |
| A troca "poderia comprometer" os testes feitos | **Não verificável** | Os testes internos não são públicos. O vencimento era conhecido desde 2011 |
| O tribunal "preservou as chaves criptográficas" | **Aparente descumprimento da própria norma** | O item 5.6 manda gerar novo par de chaves três meses antes do vencimento ([limites](regras-ac-urna-2026.md#troca-das-chaves)) |
| Certificados de urnas extraviadas "podem ser revogados" | **Verdadeiro** | A lista funciona para os três que tem. Sobre placas retiradas para manutenção, a norma prevê bloqueio, e a lista [não acompanha os reparos](falhas-de-controle-2026.md#16-a-lista-de-urnas-bloqueadas-quase-não-tem-itens-alta) |
| O vencimento não compromete "a segurança" | **Amplo demais** | A validade é um controle. Ela não barrou 98 boletins assinados com certificados de data posterior ao vencimento. Não há indício de uso indevido |

## O programa de conferência do TSE traz o certificado já vencido

O pacote oficial que ensina o público a validar os arquivos da urna tem arquivos de **11/09/2026, 55 dias depois do vencimento**. Nele:

- o arquivo `python/lib/mr_util.py` traz embutido o certificado da AC URNA, com validade até 18/07/2026;
- a função `valida_certificado` confere só a assinatura e **não compara nenhuma data**. Quem usa o programa não recebe aviso de vencimento.

SHA-256 do pacote lido: `b5ac413e81121d53de2bb1657af611f84a45fdc84388e9d9821872994bbfbafd`.

**O que isso prova:** o TSE distribuiu, antes da eleição, um programa com a autoridade vencida e sem checagem de validade. **O que não prova:** que o sistema interno do tribunal funcione do mesmo jeito, nem que alguém tenha notado a data.

## O que o TSE ainda não respondeu

1. Quem autorizou o uso depois do vencimento, e em que data? O documento cita o Parecer CTTI nº 388, que não é público e foi [criado depois do vencimento](regras-ac-urna-2026.md#o-parecer-foi-criado-depois-do-vencimento). Que regra autorizava os 18 certificados emitidos antes dele?
2. Onde a decisão foi divulgada antes da eleição, e a versão 1.0 da norma já tinha a exceção?
3. Por que o certificado não foi renovado, se as urnas foram carregadas [ao menos 59 dias depois do vencimento](ac-urna-vencida-2026.md#o-uso-poderia-ter-sido-barrado)?
4. Em que ato e em que data o TSE "revalidou o uso do certificado"? E a recepção dos boletins foi configurada para aceitar a "validade estendida e excepcional" do item 4.5.2 da norma?
5. Por que foram emitidos 54 certificados de urna com data posterior ao vencimento?
6. As entidades fiscalizadoras foram avisadas na cerimônia de lacração?

O [Pedido 7](pedidos-lai-tse-2026.md#pedido-7-quem-soube-do-vencimento-e-quando) e o [Pedido 11](pedidos-lai-tse-2026.md#pedido-11-regras-da-ac-urna-exceção-e-certificados-bloqueados) cobram esses documentos.

## O que não se deve afirmar

Repetir estes erros ajuda a desacreditar a pergunta legítima:

- **"O certificado vencido prova fraude."** Não prova.
- **"Todas as urnas estavam vencidas."** São as UE2013 e UE2015, um quinto dos boletins.
- **"O código foi compilado com certificado vencido."** Compilador não confere validade de certificado ([teste](certificado-vencido-explicado.md#etapa-por-etapa-deveria-ter-parado)). O que existe é outra ligação: na UE2015, um documento do TSE de 2021 mostra a AC URNA acima das chaves que conferem a partida e o sistema da urna, sem dizer se a validade é conferida ([detalhes](ac-urna-vencida-2026.md#o-certificado-vencido-e-o-software-da-urna)). Até 26/12/2026 este texto dizia não haver sinal disso, e estava errado.
- **"Os certificados foram criados depois do vencimento."** São 54 de 101.756. Além disso, 90,7% do total já aparecia em boletins de 2022.
- **"Ninguém estava na lacração."** Confea, Polícia Federal, CNMP, OAB, Defensoria Pública da União e Ministério Público Eleitoral assinaram os sistemas. O que falta saber é se foram avisados do vencimento.
- **"Mudaram o código para o vencido passar."** Não está provado. A função pública que valida o certificado é a mesma desde 2024.
- **"Foi de propósito para fraudar."** O uso foi deliberado, segundo o TSE. Intenção de alterar votos [não está provada](ac-urna-vencida-2026.md#o-tse-sabia-foi-de-propósito), e não há indício dela.
