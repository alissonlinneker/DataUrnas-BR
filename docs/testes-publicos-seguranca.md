# O que os testes públicos de segurança deixam de fora

Análise de 19/12/2026 dos editais e relatórios do Teste Público de Segurança (TPS, chamado em 2025 de Teste Público de Segurança dos Sistemas Eleitorais). Fontes: 25 documentos das edições de 2016 a 2025/26, lidos em cópias do Internet Archive. Os que servem de prova estão [guardados no projeto](fontes-oficiais/README.md#teste-público-de-segurança). Auditoria independente, não orientação jurídica.

## Resposta curta

1. **O TSE exclui dos testes a geração de chaves criptográficas.** A exclusão está escrita nos seis editais de 2016, 2017, 2019, 2021, 2023 e 2025.
2. **A comissão avaliadora recomendou ampliar o teste com oito itens excluídos, entre eles a geração de chaves, e o TSE não atendeu.** A recomendação é de 2019. O relatório de 2021 registra: "O TSE não atendeu esta recomendação". A justificativa publicada não trata das chaves.
3. **O ambiente de compilação também fica de fora** nos seis editais. É onde o código inspecionado vira o programa que vai para as urnas. O TSE declarou ter atendido, em 2019, outra recomendação sobre compilação ([detalhes](#a-recomendação-não-atendida)).
4. **Os modelos que usam o certificado vencido não entraram nos dois últimos testes.** O edital de 2023 lista as UE2020 e UE2022. O de 2025, só a UE2022. As UE2013 e UE2015 fizeram 199.942 boletins em 2026. Somando a UE2020, 600.909 boletins (60%) saíram de modelos fora do teste desta eleição. Esses modelos passaram por testes em anos anteriores, com software de outras eleições (tabela abaixo). É a [falha 14](falhas-de-controle-2026.md#14-o-teste-público-desta-eleição-usou-um-só-modelo-de-urna-alta).
5. **Nenhum dos 25 documentos trata da validade da AC URNA.** O vencimento de 18/07/2026 não aparece como item testado nem como risco.

**O que isso não prova:** que as chaves tenham sido mal usadas ou que o programa tenha sido trocado. Prova que os dois pontos mais sensíveis da cadeia não foram abertos ao teste público.

## Por que é grave

A chave criptográfica dá identidade à urna. A compilação transforma o código lido pelos fiscais no programa que roda no dia. Quem controlasse um desses pontos poderia produzir arquivos que passam em todas as conferências públicas (inferência técnica, não fato observado).

É também o ponto em que o controle falhou em 2026: a [AC URNA venceu em 18/07/2026](ac-urna-vencida-2026.md) e continuou em uso. Há 54 certificados de urna assinados por ela com data posterior a isso. O TSE afirma que o uso foi uma [decisão deliberada](fontes-oficiais/comunicados/fato-ou-boato-certificado-2026.html) e que não comprometeu os resultados.

## O que cada edital diz

| Edição | Geração de chaves | Ambiente de compilação | Totalização | Urna testada | Fonte |
|---|---|---|---|---|---|
| 2016 | excluída (IX) | excluído (XI) | excluída (IV) | UE2013 | [edital](fontes-oficiais/teste-publico/edital-teste-publico-2016.pdf) |
| 2017 | excluída (IX) | excluído (XI) | excluída (IV) | UE2015 | [edital](fontes-oficiais/teste-publico/edital-teste-publico-2017.pdf) |
| 2019 | excluída (IX) | excluído (XI) | excluída (IV) | UE2015 | [edital](fontes-oficiais/teste-publico/edital-teste-publico-2019.pdf) |
| 2021 | excluída (IX) | excluído (XI) | excluída (IV) | UE2015 | [edital](fontes-oficiais/teste-publico/edital-teste-publico-2021.pdf) |
| 2023 | excluída (IX) | excluído (XI) | excluída (IV) | UE2020 e UE2022 | [compêndio](fontes-oficiais/teste-publico/compendio-teste-publico-2023.pdf) |
| **2025 (eleição de 2026)** | excluída (1.6, i) | excluído (1.6, k) | excluída (1.6, d) | UE2022 | [edital](fontes-oficiais/teste-publico/edital-teste-publico-2025.pdf) |

**Não há edital separado de 2026.** O teste acontece no ano anterior à eleição: o edital de 2025 diz que os sistemas são "para uso nas eleições de 2026" (item 1.1), e a [página atual do TSE](https://www.tse.jus.br/eleicoes/tpu) aponta para ele.

O texto de 2025 é direto: "Não serão objetos do Teste Público de Segurança dos Sistemas Eleitorais 2025 [...] i. sistema de geração de chaves criptográficas; [...] k. ambiente de compilação dos sistemas". A alteração do código-fonte também fica de fora.

## A recomendação não atendida

A [comissão avaliadora de 2019](fontes-oficiais/teste-publico/relatorio-comissao-avaliadora-teste-publico-2019.pdf) recomendou "Ampliar o objeto de testes do TPS" com oito itens excluídos. Entre eles estão a totalização, os servidores, os bancos de dados e o "sistema de geração de chaves criptográficas". A compilação não estava na lista dela.

O [relatório da comissão de 2021](fontes-oficiais/teste-publico/relatorio-comissao-avaliadora-teste-publico-2021.pdf) publica a resposta. O documento não está mais no endereço original ([detalhes](fontes-oficiais/README.md#teste-público-de-segurança)):

> O TSE não atendeu esta recomendação.

A justificativa transcrita fala da biometria e da totalização ("facilmente auditável e reprodutível a partir do resultado publicado pela urna"). **Ela não diz nada sobre a geração de chaves.** Sobre a totalização, o argumento se confirma: este projeto refez a soma a partir dos boletins, e ela é igual à oficial.

**Sobre a compilação, o TSE declarou ter atendido outra recomendação.** O relatório de 2019 tem o item "5.10) Estudo de ataques via artefatos no processo de compilação", com o registro "O TSE atendeu esta recomendação". A resposta cita a previsão de analisar os binários produzidos, para conferir se correspondem ao código analisado, e a lacração dos compiladores, que são de código aberto. A Resolução TSE 23.673/2021 prevê que a compilação seja feita na cerimônia de lacração (art. 19) e que as entidades fiscalizadoras possam conferir a correspondência entre os binários e o código (art. 23). Isso ocorre dentro do TSE e só para essas entidades. O ambiente de compilação continuou fora do teste público nos editais seguintes.

## O que as próprias comissões escreveram

- **2017** (relatório da comissão avaliadora, lido em cópia do Internet Archive e ainda não guardado neste projeto): investigadores executaram código estranho na urna, por meio de bibliotecas sem assinatura.
- **2017, outro grupo:** obteve a chave usada pelo núcleo do sistema. A comissão descreveu a "possibilidade teórica de construção de programa que assine os produtos de uma urna (modelo anterior a 2009, sem MDS7), que provavelmente seria aceito pelo totalizador". Observou também que o ataque exigiria acesso em momentos específicos e que os verificadores poderiam identificar a adulteração.
- **2019:** um exame confiável deve usar sistema externo ao analisado, e "as rotinas de verificação hoje disponíveis na urna não obedecem tais princípios".
- **2023:** uma intervenção no carregador de inicialização, com acesso à semente usada para gerar chave, "deve ser analisada e corrigida".
- **2025/26:** "Não houve nenhuma proposta para verificar as barreiras de segurança". A comissão acrescenta que o evento "deve ser reavaliado quanto ao seu objetivo e o formato" ([relatório final](fontes-oficiais/teste-publico/relatorio-comissao-avaliadora-teste-publico-2025.pdf)).
- **2025, o plano sobre chaves:** o plano "Análise de Segurança do Módulo de Segurança Embarcado (MSE)", sobre "Geração e Uso de Chaves Privadas", aparece como "Não executado". Essa tabela não informa o motivo ([relatório da comissão reguladora](fontes-oficiais/teste-publico/relatorio-comissao-reguladora-teste-publico-2025.pdf), p. 5 do PDF), mas o [compêndio](https://www.tse.jus.br/eleicoes/eleicoes-2026-content/arquivos/compendio-teste-publico-de-seguranca-dos-sistemas-eleitorais-de-2025-teste-publico-da-urna) informa (p. 471): depois dos esclarecimentos dos técnicos do TSE, a investigadora "desistiu da execução do plano de teste por concluir que não era possível extrair as chaves privadas". Ou seja, houve desistência, não recusa do TSE, e a hipótese não foi testada na prática. Foram executados 29 dos 38 planos.

Os Testes de Confirmação existem para o TSE mostrar as correções das falhas apontadas. Este projeto não tem como conferi-las.

## O certificado vencido poderia ter sido percebido?

Sim. A data de vencimento está escrita no certificado da AC URNA desde a emissão, e as urnas UE2015 receberam em 2016 certificados que valiam até 2030, além da autoridade que os assinou.

O Teste de Confirmação de 2026 ocorreu de 13 a 15 de maio, dois meses antes do vencimento. Ele só reavaliou os achados de dezembro de 2025.

O TSE diz que a decisão foi tomada antes da eleição, mas não mostrou o ato nem a data ([regra por regra](regras-ac-urna-2026.md)). Essa data é um dos [pedidos feitos pela Lei de Acesso à Informação](pedidos-lai-tse-2026.md).

## O que o TSE precisa responder

- [ ] Por que a geração de chaves continua fora do teste, se a comissão pediu a inclusão em 2019?
- [ ] Quem gera, guarda e usa as chaves da AC URNA, com qual registro e qual auditoria externa?
- [ ] Algum teste externo avaliou o uso de autoridade vencida nas UE2013 e UE2015?
- [ ] Como uma entidade fiscalizadora confere que o programa compilado corresponde ao código inspecionado?

## Limites desta análise

- **2009:** o [edital](fontes-oficiais/teste-publico/edital-teste-publico-2009.pdf) não traz lista de exclusões. O escopo (art. 2º) cita geração de mídias, preparação, hardware, lacre físico e software de votação, sem mencionar chaves nem compilação. O lacre, que era testável em 2009, passou a ser excluído.
- **2012:** localizamos só portarias de comissões, não o edital nem o relatório.
- A busca por "AC URNA" e por validade de certificado foi feita no texto extraído dos PDFs. Trechos em imagem podem ter escapado.
- Os editais definem o que é teste público. Pode existir auditoria interna ou inspeção por entidades fiscalizadoras sobre chaves e compilação. Não localizamos relatório público dela.
