# O que o TSE diz sobre o certificado vencido, e o que os documentos do próprio TSE mostram

Em dezembro de 2026, o TSE publicou uma checagem no site e um post no X com este texto:

> "É mentira que data do certificado digital coloque em risco a segurança das eleições. Certificado da AC URNA v1 é uma camada adicional de segurança; vencimento não compromete resultados ou a segurança"

Fonte: [checagem na página Fato ou Boato](https://www.justicaeleitoral.jus.br/fato-ou-boato/checagens/2026/e-mentira-que-data-do-certificado-digital-coloque-em-risco-a-seguranca-das-eleicoes), listada com data de 18/12/2026, e post do perfil @TSEjusbr visto em 22/12/2026.

**Limite desta resposta:** lemos o post, o título e o resumo. O site recusou o acesso ao texto completo. Se ele trouxer documento, data ou explicação técnica, esta página será corrigida.

> **Quer entender o assunto do começo?** Veja a [explicação para leigos](certificado-vencido-explicado.md).

## Resposta curta

- **O post não nega o vencimento. Ele o admite:** fala em "vencimento" do certificado da AC URNA v1.
- **O TSE está certo num ponto:** vencer não muda a assinatura, e este projeto não encontrou voto, boletim ou soma alterados.
- **"Camada adicional" é incompleto.** Pelo manual do próprio TSE, é esse tipo de certificado que "permite a validação independente das assinaturas". Para quem está fora do tribunal, não há outra assinatura do arquivo que se possa conferir.
- **O post não responde às perguntas que importam:** quem autorizou, quando perceberam, por que não renovaram e qual regra de validação foi usada.

## Ponto a ponto

| O que o TSE diz | Avaliação | O que os documentos mostram |
|---|---|---|
| O certificado venceu | **Verdadeiro, admitido no próprio post** | Venceu em 18/07/2026, antes dos dois turnos |
| É "uma camada adicional de segurança" | **Incompleto** | O [manual do pacote de formatos de 2026](https://www.tse.jus.br/eleicoes/eleicoes-2026-content/arquivos/formato-arquivos-de-bu-rdv-e-assinatura-digital/@@download/file/formato-arquivos-de-bu-rdv-e-assinatura-digital.zip) descreve duas assinaturas. A de hardware traz "o certificado que permite a validação independente das assinaturas dos arquivos e das tuplas do BU". A de software traz só "a tag do conjunto de chaves", e a chave pública dela não é divulgada. Para o público, a de hardware é a única conferível |
| O vencimento "não compromete resultados" | **Compatível com o que conferimos, com um limite** | As assinaturas conferem e a soma é igual à oficial. Isso não prova qual programa rodou na urna, com certificado válido ou vencido |
| O vencimento não compromete "a segurança" | **Amplo demais** | A validade é um controle. Ela não barrou 98 boletins assinados com certificados de data posterior ao vencimento. Não há indício de uso indevido |

## O programa de conferência do TSE traz o certificado já vencido

O pacote oficial que ensina o público a validar os arquivos da urna tem arquivos de **11/09/2026, 55 dias depois do vencimento**. Nele:

- o arquivo `python/lib/mr_util.py` traz embutido o certificado da AC URNA, com validade até 18/07/2026;
- a função `valida_certificado` confere só a assinatura e **não compara nenhuma data**. Quem usa o programa não recebe aviso de vencimento.

SHA-256 do pacote lido: `b5ac413e81121d53de2bb1657af611f84a45fdc84388e9d9821872994bbfbafd`.

**O que isso prova:** o TSE distribuiu, antes da eleição, um programa com a autoridade vencida e sem checagem de validade. **O que não prova:** que o sistema interno do tribunal funcione do mesmo jeito, nem que alguém tenha notado a data.

## O que o TSE ainda não respondeu

1. Quem autorizou o uso depois do vencimento, em que data e com qual justificativa?
2. Quando a área técnica percebeu: antes ou depois da eleição?
3. Por que o certificado não foi renovado, se as urnas foram carregadas [ao menos 59 dias depois do vencimento](ac-urna-vencida-2026.md#o-uso-poderia-ter-sido-barrado)?
4. Qual regra de validação foi adotada na recepção dos boletins?
5. Por que foram emitidos 54 certificados de urna com data posterior ao vencimento?
6. As entidades fiscalizadoras foram avisadas na cerimônia de lacração?

O [Pedido 7](pedidos-lai-tse-2026.md#pedido-7-quem-soube-do-vencimento-e-quando) cobra esses documentos.

## O que não se deve afirmar

Repetir estes erros ajuda a desacreditar a pergunta legítima:

- **"O certificado vencido prova fraude."** Não prova.
- **"Todas as urnas estavam vencidas."** São as UE2013 e UE2015, um quinto dos boletins.
- **"O código foi compilado com certificado vencido."** Compilador não confere validade de certificado ([teste](certificado-vencido-explicado.md#etapa-por-etapa-deveria-ter-parado)). O que existe é outra ligação: na UE2015, um documento do TSE de 2021 mostra a AC URNA acima das chaves que conferem a partida e o sistema da urna, sem dizer se a validade é conferida ([detalhes](ac-urna-vencida-2026.md#o-certificado-vencido-e-o-software-da-urna)). Até 26/12/2026 este texto dizia não haver sinal disso, e estava errado.
- **"Os certificados foram criados depois do vencimento."** São 54 de 101.756. Além disso, 90,7% do total já aparecia em boletins de 2022.
- **"Ninguém estava na lacração."** Confea, Polícia Federal, CNMP, OAB, Defensoria Pública da União e Ministério Público Eleitoral assinaram os sistemas. O que falta saber é se foram avisados do vencimento.
- **"Mudaram o código para o vencido passar."** Não está provado. A função pública que valida o certificado é a mesma desde 2024.
- **"Foi de propósito."** [Não está provado](ac-urna-vencida-2026.md#o-tse-sabia-foi-de-propósito).
