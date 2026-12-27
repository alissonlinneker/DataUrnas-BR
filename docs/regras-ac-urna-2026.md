# O TSE seguiu as próprias regras da AC URNA?

> **Prazo para agir: 07/01/2027.** É o último dia para as entidades fiscalizadoras pedirem verificação das urnas (Res. TSE 23.673/2021, art. 51).

Análise de 26/12/2026. Todas as regras citadas aqui são do próprio TSE. Os documentos estão guardados, sem alteração, em [fontes oficiais](fontes-oficiais/README.md).

> **Não é da área técnica?** Uma autoridade certificadora (AC) é o cartório digital que reconhece as urnas. A AC URNA reconhece as UE2013 e UE2015. O certificado dela venceu em 18/07/2026. A [explicação para leigos](certificado-vencido-explicado.md) começa do zero.

## Resposta curta

1. **O uso do certificado vencido foi deliberado, segundo o TSE.** A [checagem oficial de 18/12/2026](fontes-oficiais/comunicados/fato-ou-boato-certificado-2026.html) diz: "foi uma decisão técnica deliberada do Tribunal".
2. **A norma da AC URNA manda gerar novas chaves três meses antes do vencimento,** o que daria 18/04/2026. O TSE diz que preservou as antigas.
3. **A mesma norma tem uma exceção que permite usar o certificado vencido.** Há indício forte de que ela foi acrescentada depois: a norma irmã, de 2016, tem o mesmo texto **sem** a exceção, e o arquivo que a traz foi criado em 03/09/2026, 47 dias após o vencimento.
   - **Novo em 27/12/2026: o parecer que aprovou esse texto nasceu com o certificado já vencido,** entre 27/08 e 03/09/2026 ([como se sabe](#o-parecer-foi-criado-depois-do-vencimento)). Antes disso, a autoridade vencida já tinha emitido ao menos 18 certificados de urna.
4. **A chave continuou assinando depois de vencida.** A norma diz que ela é usada "apenas durante o período de validade".
5. **A lista de certificados bloqueados tem três itens.** De 2022 a outubro de 2024, o TSE registrou 1.412 reparos de placa-mãe nesses modelos, e a norma prevê bloquear o certificado quando a placa sai para manutenção.
6. **Nada disso prova fraude.** As assinaturas conferem até a raiz e nenhum certificado bloqueado foi usado em 2026. O que está provado é que regras escritas pelo TSE não combinam com o que os arquivos dele mostram.

## Regra por regra

O documento é a [Declaração de Práticas de Certificação e Política de Certificados da AC URNA v1, versão 1.1](fontes-oficiais/autoridades-certificadoras/DPC-PC-ACURNA.pdf) (DPC). O rodapé informa a aprovação pelo "Parecer CTTI nº 388 (3756469)", sem data. [O número permite delimitar quando ele foi criado](#o-parecer-foi-criado-depois-do-vencimento). As páginas são as numeradas no rodapé.

| Item | O que a regra diz | O que os arquivos mostram | Situação |
|---|---|---|---|
| [5.6, p. 25](#troca-das-chaves) | "Um novo par de chaves para a AC URNA deve ser gerado três meses antes da data de expiração de seu certificado" | O TSE diz que a decisão "preservou as chaves criptográficas". A página oficial oferece só o certificado vencido | **Aparente descumprimento** |
| [6.3.2, p. 29](#a-chave-vencida-continuou-assinando) | "A chave privada da AC URNA é utilizada apenas durante o período de validade do certificado correspondente" | 54 certificados de urna e uma lista de bloqueio assinados depois do vencimento | **Contrariada na letra** |
| [6.3.2, p. 30](#o-que-a-norma-diz-sobre-conferir-assinaturas) | A chave pública vale "por tempo indeterminado, para verificação de assinaturas geradas durante o período de validade" | Cobre 199.844 dos 199.942 boletins. Ficam fora os 98 com certificado tardio | **Favorece o TSE, menos nos 98** |
| [6.3.2, p. 30](#a-exceção) | "Excepcionalmente [...] o certificado digital da AC URNA poderá continuar sendo considerado válido", "desde que os modelos de urnas eletrônicas que dependam desse certificado continuem em uso operacional" | O certificado foi usado nos dois turnos | **Permite o uso, em texto aprovado depois do vencimento** |
| [4.5.2, p. 17](#a-exceção) | Os sistemas devem "reconhecer a validade estendida e excepcional" do certificado | É regra interna, dirigida aos equipamentos da Justiça Eleitoral (item 1.3.4) | **Não exige aviso ao público** |
| [4.9.1, p. 19](#placas-mãe-reparadas-e-certificados-bloqueados) | O certificado é revogado "por retirada das placa-mãe da urna eletrônica para manutenção" | 1.412 reparos de placa-mãe e 3 certificados bloqueados | **Diferença sem explicação** |
| 5.7, p. 25 e 26 | Procedimentos se a chave for comprometida | "A serem definidos" | **Não definidos nesta norma.** As das autoridades mais novas citam um plano de acesso restrito |
| 8.1, p. 34 | A AC é auditada "em intervalos de, no máximo, 12 meses" | Os relatórios são informação restrita (item 9.3.1) | **Não verificável pelo público** |

## Troca das chaves

- **Fato:** o certificado venceu em 18/07/2026. Três meses antes é 18/04/2026.
- **Fato: não houve renovação publicada.** A [página oficial das autoridades](fontes-oficiais/autoridades-certificadoras/pagina-autoridade-certificadora-tse.html) oferece o mesmo certificado, vencido. A raiz que o emitiu [vale até 17/07/2028](fontes-oficiais/autoridades-certificadoras/acraizue.crt) e, portanto, ainda podia emitir outro.
- **A regra é antiga.** O item 5.6 aparece, com o mesmo texto, na [norma da AC RAIZ UE](fontes-oficiais/autoridades-certificadoras/DPC-PC-ACRAIZUE.pdf) (versão 1.0, PDF de 14/04/2016, p. 25), feita com o mesmo modelo. É indício de que já valia para a AC URNA. A prova seria a versão 1.0 da norma da AC URNA, que não localizamos.
- **Limites:** a regra manda **gerar** novas chaves, não diz quando deixar de usar as antigas. O TSE pode ter gerado chaves e não as ter usado, ou considerar que a AC URNA v2, criada em 2021 para outros modelos, cumpre esse papel. Os documentos não dizem.

## A exceção

### O que está provado

- O texto está nos itens 4.5.2 e 6.3.2 da versão 1.1.
- O PDF foi criado em **03/09/2026, às 12h56**, segundo a data gravada nele. São 47 dias depois do vencimento, dentro da [semana de lacração dos sistemas](https://www.tse.jus.br/comunicacao/noticias/2026/Agosto/comeca-hoje-31-cerimonia-de-compilacao-assinatura-digital-e-lacracao-dos-sistemas-das-eleicoes-2026), de 31/08 a 04/09.
- O servidor informa que o arquivo é de **03/10/2026, às 18h13 de Brasília**. O 1º turno foi no dia seguinte.
- Dos 53 certificados tardios vistos no 2º turno, **25 foram emitidos antes de esse PDF ser criado**, e 18 deles antes de o parecer existir.

### A norma irmã, de 2016, não tem a exceção

A norma da raiz e a da AC URNA têm a mesma estrutura, o mesmo autor nos metadados ("OTAVIO") e, em grande parte, o mesmo texto. Comparamos as duas:

| Trecho | AC RAIZ UE, versão 1.0 (2016) | AC URNA, versão 1.1 (2026) |
|---|---|---|
| Novas chaves três meses antes (5.6) | Tem | Tem, igual |
| Chave privada só durante a validade (6.3.2) | Tem | Tem, igual |
| Chave pública por tempo indeterminado (6.3.2) | Tem | Tem, igual |
| **Certificado pode valer depois de vencer (6.3.2)** | **Não tem** | **Tem** |
| **Sistemas devem aceitar a "validade estendida e excepcional" (4.5.2)** | **Não tem** | **Tem** |

**O que isso indica:** que a exceção foi acrescentada na versão 1.1. **O que não prova:** a raiz ainda não venceu, e a versão 1.0 da AC URNA pode já ter o trecho. O próprio documento diz que o Comitê Técnico da ICP-URNA mantém "o histórico de suas modificações" (item 1.5.1). Esse histórico resolve a dúvida.

### O parecer foi criado depois do vencimento

O TSE não informa a data do Parecer CTTI nº 388, que aprovou o texto em vigor. A norma dá, porém, o número dele no SEI, o sistema de processos do tribunal: **3756469**. Esse número é "sequencial gerado automaticamente" para cada documento, na definição da [Instrução Normativa ME/SE nº 23/2022](https://www.normasbrasil.com.br/norma/instrucao-normativa-23-2022_431519.html), do Ministério da Economia, que usa o mesmo sistema. Documentos do TSE com números próximos mostram quando ele surgiu:

| Número SEI | Documento do TSE | Data que consta nele |
|---:|---|---|
| 3689574 | [Portaria 433](fontes-oficiais/numeracao-sei/portaria-tse-433-2026-sei-3689574-3689592.pdf) | Assinada em 15/07/2026, às 10h50 |
| | **Vencimento da AC URNA** | **18/07/2026, às 18h59** |
| 3699702 | [Portaria 452](fontes-oficiais/numeracao-sei/portaria-tse-452-2026-sei-3699702.pdf) | Assinada em 22/07/2026, às 15h41 |
| 3723332 | [Portaria 499](fontes-oficiais/numeracao-sei/portaria-tse-499-2026-sei-3723332.pdf) | Assinada em 07/08/2026, às 17h31 |
| 3750964 | [Anexos da Resolução 23.775](fontes-oficiais/numeracao-sei/anexos-resolucao-23775-2026-sei-3750964.pdf), aprovada em 20/08/2026 | **Arquivo gerado em 27/08/2026, às 17h07** |
| 3753180 | [Portaria 567](fontes-oficiais/numeracao-sei/portaria-tse-567-2026-sei-3753180.pdf) | Assinada em 31/08/2026, às 17h24 |
| **3756469** | **Parecer CTTI nº 388** | **Não informada** |
| | Norma da AC URNA que já cita o parecer | PDF gerado em 03/09/2026, às 12h56 |
| 3779624 | [Portaria 619](fontes-oficiais/numeracao-sei/portaria-tse-619-2026-sei-3779624.pdf) | Assinada em 15/09/2026, às 15h55 |

**Conclusão:** o parecer foi criado **entre 27/08 e 03/09/2026, de 40 a 47 dias depois do vencimento**. Ele tem número maior que o de um arquivo gerado em 27/08 e já aparece em um PDF de 03/09. A lacração dos sistemas foi de 31/08 a 04/09.

**O que isso muda:**

- **O texto que permite usar o certificado vencido foi aprovado quando ele já estava vencido.** O TSE tinha a data de vencimento desde 2011.
- **A autoridade vencida emitiu certificados antes dessa aprovação.** Pelo menos **18 dos 54** certificados tardios têm data de 20/07, 27/07 ou 03/08/2026. Falta o TSE dizer que regra autorizava essas emissões.

**A favor do TSE:** o parecer já é citado em um PDF de 03/09/2026, um mês antes do 1º turno.

**Limites:**

- A data é a da criação do documento no sistema. A assinatura do parecer pode ter ocorrido depois.
- A delimitação supõe que o número segue a ordem de criação e que o arquivo do documento 3750964 não foi trocado mais tarde. Lemos os números de 37 atos do TSE assinados de 26/06 a 16/12/2026: em 34, número e data de assinatura crescem juntos. Os outros 3 (3727349, 3744840 e 3876311) foram assinados depois de atos com número maior, o que é compatível com um documento criado antes e assinado mais tarde.
- O parecer aprovou a versão 1.1. Se a versão 1.0 já tinha a exceção, a regra é mais antiga que ele. O TSE não publicou a versão 1.0.

### As normas novas são mais exigentes

As normas das outras quatro autoridades são todas "versão 1.0", em PDF gerado em 24/11/2026, depois da eleição. A data pode ser só a da conversão do arquivo. Nas quatro ([AC RAIZ UE v2](fontes-oficiais/autoridades-certificadoras/DPC-PC-ACRAIZUEV2.pdf), [AC URNA v2](fontes-oficiais/autoridades-certificadoras/DPC-PC-ACURNAV2.pdf), [AC UE2020](fontes-oficiais/autoridades-certificadoras/DPC-PC-ACUE2020.pdf) e [AC UE2022](fontes-oficiais/autoridades-certificadoras/DPC-PC-ACUE2022.pdf)), a exceção só vale "por **deliberação formal** e por **prazo determinado**" (item 6.3.2). A norma da autoridade que venceu não tem essas duas exigências.

Duas regras novas da AC UE2020 e da AC UE2022 tratam do que falhou na AC URNA. A troca de chaves nunca pode ocorrer "após a data em que o período restante de validade se torne inferior ao dos certificados que ainda precise emitir" (item 5.6, p. 24). E o "descarte ou desfazimento da urna eletrônica" passa a ser motivo de bloqueio (item 4.9.1, p. 17). A norma da AC URNA não tem nenhuma das duas.

## O que a norma diz sobre conferir assinaturas

Até 26/12/2026 o projeto dizia não conhecer a regra de validação do TSE. Ela está no item 6.3.2: a chave pública pode conferir, "por tempo indeterminado", assinaturas feitas **durante a validade** do certificado. É, na prática, o [modelo de cadeia](ac-urna-vencida-2026.md#os-dois-modelos-de-validação).

- **199.844 boletins** passam por essa regra, sem precisar de exceção: o certificado da urna foi assinado antes do vencimento.
- **98 boletins** não passam: usam os 54 certificados assinados depois. Só a exceção os cobre.

## "Divulgada antes do pleito"

A checagem afirma que a decisão foi "deliberada e divulgada antes do pleito". Procuramos esse aviso e não o localizamos:

- as Resoluções TSE [23.673/2021](fontes-oficiais/normas/resolucao-tse-23673-2021.html), [23.751/2026](fontes-oficiais/normas/resolucao-tse-23751-2026.html), [23.760/2026](fontes-oficiais/normas/resolucao-tse-23760-2026.html) e [23.763/2026](fontes-oficiais/normas/resolucao-tse-23763-2026.html) não citam a AC URNA nem a validade do certificado da urna;
- as notícias do TSE sobre inspeção, compilação, lacração e verificação dos sistemas citadas por este projeto também não.

**A explicação possível:** o TSE pode considerar que a divulgação foi colocar a norma no repositório da AC URNA. O item 9.12.2 diz que versões novas são noticiadas ali. Os certificados dessa página têm data de 02/10/2026 no servidor, e a norma, de 03/10. Contra essa leitura: o item 2.4 diz que as informações do repositório "são privativas do Comitê Técnico da ICP-URNA", o 2.2 lista a norma "em intranet", e a página, na versão de 24/11/2026 que guardamos, não informa versão, data nem mudança alguma.

**As justificativas do TSE:**

| O que o TSE diz | O que os documentos mostram |
|---|---|
| O tribunal "revalidou o uso do certificado, sem alterar sua data" | A norma prevê a exceção, mas não descreve um ato de revalidação. O único ato citado nela é o Parecer CTTI nº 388, sem data, não publicado e [criado depois do vencimento](#o-parecer-foi-criado-depois-do-vencimento) |
| A infraestrutura é "interna e fechada", "independente da ICP-Brasil" | Verdadeiro. Por isso a regra que vale é a do próprio TSE, e é com ela que este texto compara |
| Trocar o certificado exigiria intervenção "urna a urna" | As urnas dessa autoridade usadas no 2º turno passaram por carga individual entre 15/09 e 25/10/2026. Não sabemos se a carga permitiria trocar o certificado da autoridade. A norma prevê substituir certificados nas urnas (itens 4.5.2 e 6.1.4) |
| A troca "poderia comprometer os diversos testes" feitos nos equipamentos | Os testes internos não são públicos. O vencimento era conhecido desde 2011, e o uso em 2026 estava [previsto desde 2024](ac-urna-vencida-2026.md#o-tse-sabia-foi-de-propósito) |

A política de segurança da informação admite falta de "aderência aos controles de segurança" quando "justificada e aprovada pela unidade gestora de riscos, ou pela Comissão de Segurança da Informação, ou quando prevista em normativo específico" (Res. 23.763/2026, art. 24, § 3º). Se ela se aplica a este caso, existe um ato de aprovação a mostrar.

## A chave vencida continuou assinando

A [lista de certificados bloqueados da AC URNA](fontes-oficiais/autoridades-certificadoras/acurna.crl) foi assinada em **27/09/2026**, 71 dias depois do vencimento. A assinatura confere. O mesmo vale para os [54 certificados de urna emitidos depois do vencimento](ac-urna-vencida-2026.md#o-certificado-vencido).

O item 6.3.2 limita a **chave privada** ao período de validade. A exceção fala em o **certificado** continuar válido e "ser utilizado". O TSE pode alegar que uma coisa inclui a outra, e que sem lista nova não haveria como conferir bloqueios. O texto não diz isso.

## A lista da autoridade-raiz estava vencida

A [lista da AC RAIZ UE](fontes-oficiais/autoridades-certificadoras/acraizue.crl), que diz se a própria AC URNA foi bloqueada, é de 04/10/2024 e valia até **03/11/2024**. No 1º turno de 2026, estava vencida havia 700 dias. É a que o TSE ainda oferece.

Ela está vazia, e não há sinal de que a AC URNA tenha sido bloqueada. O problema é de controle: a norma manda consultar a lista antes de aceitar um certificado (item 4.5.2 da norma da raiz), e uma lista vencida não informa a situação atual.

As outras cinco listas valiam nos dois turnos. O prazo delas terminou em 26/12/2026, entre 18h36 e 18h44 de Brasília. Às 22h18 o servidor ainda entregava as mesmas.

## Placas-mãe reparadas e certificados bloqueados

**A regra:** o certificado é revogado "por retirada das placa-mãe da urna eletrônica para manutenção", com pedido em até 5 dias úteis (itens 4.9.1 e 4.9.4, p. 19). O item 3.4 (p. 14) usa um tom mais brando: a revogação "poderá ser feita por processo elaborado" pelo Comitê e pela CTTI. O [contrato de manutenção de 2026](fontes-oficiais/contratos/pregao-90005-2026-termo-de-referencia.pdf) também trata das informações "necessárias à revogação de certificados digitais", em processo a ser "acordado entre o TSE e Contratada" (item 5.1.7.2, p. 8).

**Os reparos,** no Anexo IX do termo de referência ("Reparos em laboratório 2022 a 2024", p. 35 a 37):

| Período | UE2013 | UE2015 |
|---|---:|---:|
| Jan a jun/2022 | 453 | 142 |
| Jul a dez/2022 | 109 | 58 |
| Jan a jun/2023 | 80 | 21 |
| Jul a dez/2023 | 110 | 61 |
| Jan a jun/2024 | 96 | 20 |
| Jul a out/2024 | 189 | 73 |
| **Total** | **1.037** | **375** |

**Os bloqueios:** a lista da AC URNA tem **três** certificados, todos bloqueados em 16/05/2025, em menos de dois minutos. As listas das AC UE2020 e AC UE2022 estão vazias.

**Certificados novos sem bloqueio novo:** entre as urnas do 2º turno, 90 (30 UE2013 e 60 UE2015) têm certificado emitido em 2026, 85 deles antes da lista de 27/09/2026. O último bloqueio é de 16/05/2025. A norma diz que, fora da fábrica, a urna gera chaves "em procedimentos de revogação e regeração de chaves" (item 4.3.1, p. 15). Que cada certificado novo corresponda a uma placa retirada é inferência: só o registro de emissão confirma.

**Por que importa:** o certificado identifica a urna. Uma placa fora de controle, com certificado que ninguém bloqueou, poderia, em tese, assinar arquivos como se fosse aquela urna. É inferência técnica. Não há indício de que tenha ocorrido, e a totalização só aceita urna associada à seção.

**O que não sabemos:**

- quantas placas distintas são: o número é de reparos;
- quantas saíram da urna, e quantas voltaram à mesma;
- se a regra de bloqueio já valia em 2022, porque só temos a versão 1.1;
- se houve bloqueios em listas anteriores. Os certificados dessas urnas valem até 5.000 dias e, em regra, seguem na lista até vencer.

## O que confere

- **A cadeia fecha até a raiz.** As seis autoridades têm certificado assinado por quem deveria, e as seis listas têm assinatura válida. Os certificados da AC RAIZ UE v2 e da AC URNA v2 têm o mesmo SHA-512 que o TSE publicou na lacração.
- **Nenhum certificado bloqueado foi usado em 2026.** Dois dos três tinham sido usados em 2022, antes do bloqueio.
- **Nenhum número de urna aparece com dois certificados,** entre 722.067 números vistos em 2022 e em 2026. São 265.660 os que aparecem nas duas eleições. O teste não enxerga troca de placa-mãe, porque a placa nova tem outro número.
- **As 32 listas oficiais de hash** publicadas em 04/09/2026 continuam idênticas às que este projeto guardou.

## Duas regras novas que os certificados em uso não seguem

As normas de 24/11/2026 são posteriores à emissão desses certificados. Mesmo assim, descrevem o que o parque atual não cumpre:

- **Número de série "aleatório, com pelo menos 64 bits de entropia"** (Tabela 4 das normas da AC UE2020 e da AC UE2022). Os números em uso nessas duas autoridades têm no máximo 21 bits e, em regra, crescem com a data.
- **Validade que não pode "ultrapassar a validade do certificado da AC UE2020"** (item 6.3.2). São 2.248 os certificados do 2º turno que passam dela.

## O que o TSE precisa publicar

O [Pedido 11](pedidos-lai-tse-2026.md#pedido-11-regras-da-ac-urna-exceção-e-certificados-bloqueados) traz o texto pronto.

1. O Parecer CTTI nº 388, com data de assinatura e autoria, e a regra que autorizava emitir certificados em 20/07, 27/07 e 03/08/2026, antes dele.
2. A versão 1.0 da norma da AC URNA e o histórico de modificações.
3. Onde e quando a decisão foi divulgada antes da eleição, e se as entidades fiscalizadoras foram avisadas.
4. Quantas placas-mãe saíram para manutenção desde 2022, quantos bloqueios foram pedidos e todas as listas emitidas.
5. Por que a lista da raiz não é renovada desde outubro de 2024.

## Como repetir

```bash
(cd docs/fontes-oficiais && shasum -a 256 -c SHA256SUMS)
python scripts/ele2026/conferir_regras_ac.py --sem-t2
```

O script confere a cadeia e as listas, cruza os certificados bloqueados com todas as urnas de 2022 e 2026 e conta as emissões depois do vencimento. Resultado: [`regras_ac.json`](../data/parquet/2026/t2/ac_urna_vencida/regras_ac.json). A tabela do 2º turno é gerada por `certificados_t2.py` e não está no repositório pelo tamanho. Com ela, rode sem a opção `--sem-t2`.
