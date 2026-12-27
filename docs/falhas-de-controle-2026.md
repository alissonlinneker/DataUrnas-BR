# Alerta: falhas de controle na eleição de 2026

> **Prazo para agir: 07/01/2027.** É o último dia para as entidades fiscalizadoras, entre elas o Ministério Público, pedirem verificação das urnas (Res. TSE 23.673/2021, art. 51). Os lacres são obrigatórios até 12/01/2027 e podem ser removidos a partir de 13/01. **[O que fazer](#o-que-fazer)**

Atualizado em 27/12/2026. Auditoria independente de arquivos públicos. O autor não é advogado e este texto não é orientação jurídica.

**O que está provado:** há pontos da cadeia eletrônica em que uma manipulação não seria percebida por quem só tem os dados públicos, e há controles que falharam ou não foram explicados.

**O que não está provado:** que alguém tenha usado essas falhas. Nenhum teste deste projeto encontrou voto, boletim ou soma alterados. Quem citar este documento deve citar as duas frases.

A gravidade é uma avaliação deste projeto. **Crítica:** impede detectar uma adulteração na origem. **Alta:** enfraquece ou retira um controle que deveria detectar. **Média:** dificulta a conferência, com outras provas disponíveis.

| # | Falha | Gravidade | Situação |
|---|---|---|---|
| 1 | Os dados públicos não permitem provar qual software rodou em cada urna | **Crítica** | Provado |
| 2 | Não existe recontagem do voto independente do software | **Crítica** | Provado |
| 3 | Autoridade certificadora vencida continuou valendo, por decisão do TSE | **Alta** | Provado |
| 4 | Não há registro público do que essa autoridade emitiu | **Alta** | Nenhum registro localizado |
| 5 | Geração de chaves e compilação excluídas dos testes públicos | **Crítica** | Provado nos editais lidos |
| 6 | Voto liberado sem mesário identificado no log | **Alta** | Provado em amostra de logs; total estimado |
| 7 | Teste de integridade com divergências sem explicação e arquivos vedados | **Alta** | Provado nos relatórios do TCU |
| 8 | Urnas destruídas sem lista pública de números de série | **Alta** | Nenhuma lista localizada |
| 9 | Hashes oficiais do software sem assinatura digital e com lacunas | **Média** | Provado |
| 10 | Pacotes de resultados trocados sem aviso | **Média** | Provado |
| 11 | Biometria que aceitou a digital errada no teste oficial | **Alta** | Provado nos relatórios do TCU |
| 12 | Liberados sem digital que não assinaram o caderno | **Alta** | Informado por cartórios de Pernambuco |
| 13 | Sistemas adaptados na noite do 2º turno, sem registro público do que mudou | **Média** | Declarado pelo TSE; nenhum registro localizado |
| 14 | Teste público desta eleição feito só com a UE2022; os modelos do certificado vencido ficaram fora | **Alta** | Provado no edital |
| 15 | Mídia que ativou o 2º turno sem hash público, com erro sem explicação em 497.702 seções | **Alta** | Provado nos logs; causa desconhecida |
| 16 | Lista de certificados bloqueados com três itens, diante de 1.412 reparos de placa-mãe | **Alta** | Os dois números estão provados; o motivo é desconhecido |

**Por que a lista cresceu.** Eram 10 falhas até 22/12/2026, quando três que estavam dentro da 6 e da 9 passaram a ser contadas em separado, como 11, 12 e 13. Em 26/12/2026 entraram a 14, que estava resumida dentro da 5, e a 15, que é nova. No mesmo dia entrou a 16, com documentos do TSE obtidos à noite. Os números antigos não mudaram.

## Alcance: quantos boletins dependem de cada controle

"Depende" quer dizer que a confiança naquele boletim passa por um controle que falhou ou que o público não pode examinar. **Não quer dizer que o boletim foi alterado.** Nenhum foi encontrado alterado.

| Ponto | Boletins de 2026, nos dois turnos | Uma alteração ali apareceria para o público? |
|---|---:|---|
| Software da urna e sua compilação (falhas 1, 2 e 5) | **998.414 (100%)** | **Não**, se feita antes da assinatura e igual em todas as urnas, ou espalhada por metade delas nos dois turnos |
| Geração das chaves que identificam as urnas (falha 5) | **998.414 (100%)** | **Não**: uma chave gerada ou copiada indevidamente assina como a verdadeira |
| Urnas de modelos fora do teste público desta eleição, que só usou a UE2022 (falha 14) | 600.909 (60%) | Não se aplica: mede o que deixou de ser testado |
| Autoridade certificadora vencida (falha 3) | 199.942 (20%) | Não pela assinatura, que continua conferindo. Para 90,7% dos certificados, há prova de que já existiam em 2022 |
| Certificado de urna com data posterior ao vencimento (falhas 3 e 4) | 98 | A data aparece no certificado; o motivo não é público |
| Totalização no TSE, também fora dos testes públicos | 998.414 entram na soma | **Sim**: a soma dos boletins foi refeita por este projeto e é igual à oficial |

Em votos, os boletins da autoridade vencida somam 25.272.120 comparecimentos no 1º turno e 26.020.681 no 2º. No 2º turno são 13.140.473 votos para o 13 e 12.026.599 para o 22. Sem nenhum deles, o 13 ainda ficaria à frente por 3.316.317 votos.

**Por que o primeiro ponto é o mais grave.** A margem do 2º turno foi de 4.430.191 votos. Trocar 2.215.096 votos de lado a anularia, uma média de 4,4 votos por seção. Uma troca pequena e igual em todo o país, feita dentro da urna, não seria distinguida pelos testes estatísticos deste projeto. Também não seria uma troca espalhada por metade das seções e feita nos dois turnos ([limites de detecção](limites-deteccao-2026.md)). É uma conta sobre o limite da conferência, **não um indício de que isso ocorreu**, e vale para qualquer lado. As [simulações dos cenários de inversão](cenarios-inversao-2026.md) mostram quais formas os dados descartam e qual não dá para descartar.

**O que seria preciso para explorar isso:** acesso ao ambiente de compilação, às chaves ou à preparação das urnas, sem que inspeção do código, lacração, verificações por amostragem e teste de integridade percebessem. É um risco de quem está dentro do processo, não de quem está na internet.

**O que não está sob o mesmo risco:** boletim trocado depois de sair da urna. A assinatura, o boletim impresso na seção e as cópias guardadas por este projeto permitem detectar.

Como refazer a conta: `scripts/ele2026/alcance_falhas.py`, resultado em `data/parquet/2026/t2/ac_urna_vencida/alcance.json`. O script lê arquivos derivados que ficam fora do git, por serem grandes ([como gerá-los](certificados-2turno-2026.md)); num clone limpo, só o resultado está disponível.

**Como elas se somam:** as falhas 1, 2, 3 e 5 tratam do mesmo ponto. O público não pode examinar a geração das chaves nem a compilação, não pode provar qual programa rodou e não tem um registro do voto feito fora desse programa. Se algo fosse alterado ali, as conferências públicas não mostrariam.

## 1. Os dados públicos não permitem provar qual software rodou (crítica)

- **Fato:** o arquivo de assinatura prova que uma urna certificada gerou o boletim. Não traz nenhuma medida do programa que estava rodando. O log registra o nome de cada pacote e "SUCESSO", nunca o hash.
- **Fato:** a assinatura de software usa chave com o mesmo identificador em todas as urnas e não tem chave pública divulgada. Quem só tem os arquivos publicados não consegue conferi-la.
- **Fato: no dia da votação, urnas recusaram a assinatura de programas.** Foram 22 casos nos dois turnos. Em 6 deles, o recusado foi o próprio programa de votação. Em 5 desses 6, a urna mandou fazer nova carga ou ser trocada, foi só religada e recebeu a votação. O log não mostra carga nova nem diz se a segunda conferência passou. Religar é o primeiro passo da norma (Res. TSE 23.751/2026, art. 147), e a causa pode ser erro de leitura da memória: não é prova de programa trocado. **[Seção por seção](hash-software-urna-2026.md#recusas-de-programa-em-todo-o-país)**
- **O que ainda é possível:** depois da eleição, as entidades fiscalizadoras podem pedir a verificação dos sistemas instalados nas urnas, com os logs e a reimpressão do boletim (Res. TSE 23.673/2021, arts. 51 e 52). O prazo acaba em **07/01/2027**, e o cidadão não está entre os legitimados. Essa verificação mostra o que está instalado na urna, por isso depende de os aparelhos e as mídias serem preservados.
- **O que já existe em papel:** na preparação, ao menos uma urna de cada mídia de carga emite o hash dos programas instalados, e o relatório vai anexado à ata, que fica com o juízo eleitoral (Res. TSE 23.751/2026, arts. 102 e 105). Cópia da ata deve ficar disponível no local, "para conhecimento geral". Comparar esses relatórios com a lista oficial é uma conferência possível, por amostra. Este projeto não obteve nenhum.
- **Consequência:** um programa adulterado na origem geraria boletim, registro de votos e log coerentes e assinados. Se a alteração fosse igual em todas as urnas, nenhuma comparação entre urnas a detectaria.
- **O que existe contra isso:** inspeção do código dentro do TSE, cerimônia de lacração, testes por amostragem e o boletim impresso. As entidades fiscalizadoras também podem usar programa próprio de verificação, homologado pelo TSE (arts. 15 e 78 da mesma resolução).
- **Correção possível:** atestado assinado pela urna com a medida do software em execução, compilação reproduzível e chave pública divulgada.
- **Prova:** [hash do software](hash-software-urna-2026.md), [cadeia de confiança](cadeia-de-confianca-2026.md).

## 2. Não existe recontagem independente do voto (crítica)

- **Fato:** o boletim e o Registro Digital do Voto (RDV) são gerados pelo mesmo software, na mesma urna. Recontar o RDV prova que os dois arquivos concordam. Não prova que eles registram o que o eleitor digitou.
- **Fato:** não há registro do voto conferido pelo eleitor fora desse software. O voto impresso do art. 59-A da Lei 9.504/1997 foi declarado inconstitucional pelo STF na ADI 5889.
- **Consequência:** um erro ou uma alteração no momento de gravar o voto apareceria igual no boletim, no RDV e na soma. Nenhuma recontagem posterior corrigiria.
- **O que já foi verificado:** este projeto recontou o RDV de todas as seções com voto nos dois turnos, e ele é igual ao boletim.
- **O que o boletim impresso resolve:** comparar o papel afixado na seção com o arquivo publicado detecta troca **depois** da urna, não dentro dela.
- **Prova:** [RDV x BU x log](rdv-log-2026.md).

## 3. Autoridade certificadora vencida continuou valendo (alta)

- **Fato:** o certificado da AC URNA venceu em 18/07/2026. Dele dependem 199.942 boletins nos dois turnos, um quinto do total.
- **Fato:** 54 certificados de urna têm data de emissão posterior ao vencimento. Eles foram usados em 98 boletins, que foram totalizados.
- **Fato:** o vencimento era previsível. Todos os certificados dessa autoridade usados no 2º turno passam da validade dela, a começar pelo mais antigo, de julho de 2013. O mesmo desenho aparece em 2.248 certificados da AC UE2020, que vence em 2037.
- **Fato: o uso foi deliberado, segundo o TSE.** A [checagem oficial de 18/12/2026](fontes-oficiais/comunicados/fato-ou-boato-certificado-2026.html) diz que "foi uma decisão técnica deliberada do Tribunal", "divulgada antes do pleito", e que o TSE "revalidou o uso do certificado, sem alterar sua data". [Não localizamos essa divulgação](regras-ac-urna-2026.md#divulgada-antes-do-pleito).
- **Fato: a norma do TSE manda gerar novas chaves antes do vencimento.** A [norma da AC URNA](fontes-oficiais/autoridades-certificadoras/DPC-PC-ACURNA.pdf), item 5.6, fixa três meses antes, o que daria 18/04/2026. O TSE diz que preservou as antigas. Só temos a versão 1.1, mas a norma da raiz, de 2016, já tinha a mesma regra.
- **Fato: a norma tem uma exceção** que permite usar o certificado vencido enquanto houver urnas que dependam dele (item 6.3.2). O arquivo foi criado em 03/09/2026, 47 dias após o vencimento, e tem data de 03/10/2026 no servidor, véspera do 1º turno. **A norma irmã, de 2016, tem o mesmo texto sem a exceção.** É indício de que ela foi acrescentada depois, não prova ([comparação](regras-ac-urna-2026.md#a-exceção)).
- **O que os números mostram: o parecer que aprovou esse texto foi criado com o certificado já vencido,** entre 27/08 e 03/09/2026, pela ordem da numeração no sistema de processos do TSE. Antes dele, a autoridade vencida já tinha emitido ao menos 18 dos 54 certificados tardios ([tabela e limites](regras-ac-urna-2026.md#o-parecer-foi-criado-depois-do-vencimento)).
- **Fato: a chave seguiu em uso.** Além dos 54 certificados, a lista de bloqueio foi assinada com ela em 27/09/2026. O item 6.3.2 limita a chave privada ao período de validade.
- **Fato: a lista de bloqueio da autoridade-raiz estava vencida** desde 03/11/2024, 700 dias antes do 1º turno. É ela que diria se a AC URNA foi bloqueada ([detalhes](regras-ac-urna-2026.md#a-lista-da-autoridade-raiz-estava-vencida)).
- **O que a Ouvidoria disse, segundo a imprensa:** ela confirmou que o certificado não foi renovado nem substituído e que foi usado em caráter excepcional. Afirmou também que não identificou comprometimento da autenticidade, da integridade ou da validação criptográfica dos arquivos. A resposta não trouxe documentação técnica adicional, segundo o [Aliados Brasil](https://www.aliadosbrasiloficial.com.br/noticia/tse-admite-uso-de-certificado-digital-vencido-nas-eleicoes-de-2026-auditoria-aponta-quase-200-mil-registros). Este projeto não teve acesso ao e-mail original e conferiu que as assinaturas são válidas.
- **Quantos boletins falham depende da regra.** Se toda a cadeia precisa estar válida na conferência (RFC 5280), falham os 199.942. Se basta a autoridade estar válida quando emitiu o certificado da urna (modelo de cadeia), falham 98. A norma do TSE segue, na prática, o modelo de cadeia ([item 6.3.2](regras-ac-urna-2026.md#o-que-a-norma-diz-sobre-conferir-assinaturas)). Por ela, os 98 só valem com a exceção.
- **O que reduz a preocupação:** 90,7% dos certificados dessa autoridade vistos em 2026 já estavam em boletins de 2022, com o mesmo SHA-256. Eles não foram criados depois do vencimento.
- **Fato: as urnas foram preparadas depois do vencimento.** As urnas dessa autoridade usadas no 2º turno (99.929, em 99.957 seções) receberam carga entre 15/09 e 25/10/2026, ao menos 59 dias depois. A lacração dos sistemas foi 48 dias depois. Nenhum registro público lido traz aviso de vencimento ([linha do tempo](ac-urna-vencida-2026.md#o-uso-poderia-ter-sido-barrado)).
- **Fato: a data e o plano de uso eram conhecidos.** O TSE distribuiu esse certificado em 2024, com a data dentro. No mês seguinte, um estudo técnico do tribunal previu as UE2013 e UE2015 em 2026 e não tratou do vencimento.
- **O que não se sabe:** quando a decisão foi assinada e por quem, se as entidades fiscalizadoras foram avisadas e por que as chaves não foram trocadas. **Deliberado não quer dizer fraudulento:** não encontramos indício de intenção de alterar votos ([o que se sabe](ac-urna-vencida-2026.md#o-tse-sabia-foi-de-propósito)).
- **Consequência:** a validade da autoridade não funcionou como barreira para os 98 boletins. Quem controla a chave de uma autoridade poderia criar a identidade de uma urna que passa na conferência da cadeia (inferência técnica, não fato observado). Isso vale para qualquer autoridade, vencida ou não, e o risco já existia antes do vencimento. Não há indício de uso indevido.
- **A manifestação pública do TSE:** o tribunal publicou que o certificado "é uma camada adicional de segurança; vencimento não compromete resultados ou a segurança". A checagem admite o vencimento e a decisão, mas não traz o ato, a data nem o autor. O manual do próprio TSE diz que é esse tipo de certificado que "permite a validação independente das assinaturas" ([resposta ponto a ponto](resposta-tse-certificado-2026.md)).
- **Fato: o programa oficial de conferência saiu com a autoridade já vencida.** O pacote que o TSE oferece ao público, com arquivos de 11/09/2026, traz embutido o certificado vencido e não confere a data.
- **Fato: a guarda das chaves teve risco grave.** Os 12 equipamentos que guardam as chaves da AC-Urna ficaram sem suporte de 28/12/2024 a 26/01/2026. O TSE tinha alertado por escrito para "consequências catastróficas" se elas se perdessem. Não há sinal de perda ou uso indevido ([documentos oficiais](documentos-oficiais-2026.md)).
- **A favor do TSE:** a AC URNA emitiu volume parecido no mesmo período de 2022 e de 2024, compatível com rotina de manutenção.
- **Limite:** os arquivos não têm carimbo de tempo de terceiro. A data de emissão é a declarada pela autoridade, e a hora da assinatura vem do relógio da urna.
- **Prova:** [regra por regra](regras-ac-urna-2026.md), [certificado vencido da AC URNA](ac-urna-vencida-2026.md) e [explicação para leigos, com teste para repetir](certificado-vencido-explicado.md).

## 4. Sem registro público do que a autoridade emitiu (alta)

- **Fato:** entre o primeiro e o último certificado tardio vistos há 946 números de série. Só 54 aparecem em boletins. Os outros 892 são lacunas de numeração sem registro público. Não são certificados que alguém tenha visto: números podem ter sido pulados.
- **Fato:** a lista de certificados bloqueados e os certificados das raízes são públicos e foram obtidos em 26/12/2026 ([fontes oficiais](fontes-oficiais/README.md)). O registro do que foi emitido, não.
- **Contexto:** nas autoridades válidas, a maior parte dos números de série do mesmo período também não aparece em boletins. O padrão pode ser rotina, mas só o registro de emissão esclarece.

## 5. Geração de chaves e compilação fora dos testes públicos (crítica)

- **Fato:** os editais do Teste Público de Segurança de 2016, 2017, 2019, 2021, 2023 e 2025 excluem, por escrito, o "sistema de geração de chaves criptográficas" e o "ambiente de compilação dos sistemas".
- **Fato:** a comissão avaliadora de 2019 recomendou incluir oito itens excluídos, entre eles a geração de chaves. O relatório de 2021 registra: "O TSE não atendeu esta recomendação". A justificativa publicada não trata das chaves.
- **Fato:** sobre a compilação, o relatório de 2019 registra que o TSE atendeu outra recomendação, a de estudar ataques nessa etapa. Ele cita a análise dos binários produzidos e a lacração dos compiladores. O ambiente continuou fora do teste público.
- **Fato:** no teste de 2025, parte das correções foi aceita sem repetir o ataque, segundo o compêndio oficial ([documentos oficiais](documentos-oficiais-2026.md#6-teste-público-de-2025-correções-aceitas-sem-repetir-o-ataque)).
- **Fato:** o edital de 2025 é o da eleição de 2026. O item 1.1 fala em sistemas "para uso nas eleições de 2026". O teste foi em dezembro de 2025 e a confirmação, em maio de 2026.
- **Alcance:** a compilação e as chaves estão por trás dos 998.414 boletins dos dois turnos. Os modelos de urna que ficaram fora do teste estão na [falha 14](#14-o-teste-público-desta-eleição-usou-um-só-modelo-de-urna-alta).
- **Consequência:** o público não pôde testar, em nenhuma das edições que lemos, os pontos que sustentam a confiança nas assinaturas e no programa. Uma adulteração ali não seria percebida pelos arquivos públicos.
- **O que existe contra isso:** inspeção do código pelas entidades fiscalizadoras, compilação na cerimônia de lacração, aberta a elas, e verificações por amostragem. São controles feitos dentro do TSE ou por ele organizados.
- **Por que passou de alta para crítica:** a falha ajuda a impedir a detecção de uma adulteração na origem, que é o critério desta lista.
- **Prova:** [o que os testes públicos deixam de fora](testes-publicos-seguranca.md).

<a id="6-biometria-que-aceita-digital-errada-e-liberação-sem-responsável-alta"></a>
<a id="6-biometria-que-aceitou-digital-errada-no-teste-e-liberação-sem-mesário-identificado-alta"></a>

## 6. Voto liberado sem mesário identificado no log (alta)

Quando a digital do eleitor não é reconhecida, a urna aceita um dado pessoal dele e pede a digital do mesário.

- **Fato:** se essa digital não é de mesário registrado, a urna libera o voto mesmo assim. O log escreve "Não encontrou digital coletada em nenhum dos arquivos, vai salvar a digital em novo arquivo" ou "Não é possível associar a habilitação a um mesário".
- **Fato (amostra de 5.000 seções por turno):** isso ocorreu em 39,1% das liberações manuais do 1º turno (margem de 1,2 ponto) e em 32,0% das do 2º (margem de 1,1).
- **Estimativa, não contagem:** cerca de 3,3 milhões de liberações no 1º turno (de 3,2 a 3,4) e 2,8 milhões no 2º (de 2,7 a 2,9). É a fração da amostra aplicada ao total de liberações manuais dos boletins do Brasil: 8.342.249 e 8.632.488.
- **Correção de 22/12/2026:** a versão anterior usava 500 seções por turno e dizia 35,9% e 31,8%, com 3,0 e 2,7 milhões. O script novo refaz aquele sorteio e chega aos mesmos valores. A amostra maior tem margem menor.
- **Consequência:** nesses casos, o log não permite saber qual mesário autorizou o voto. O controle não barra a liberação nem mostra no log quem a fez.
- **Fato: o TSE confirma o limite.** "A urna verifica se o número informado é de um título eleitoral. Essa verificação não equivale a confirmar que a pessoa diante do equipamento é a titular daquela inscrição."
- **O que isso não significa:** não é prova de voto falso. O log não diz de quem era a digital. Falta de registro do mesário explica pouco: mais de 92% desses casos ocorreram em seções com quatro mesários ou mais registrados. Pode ser outro dedo do mesário, leitura ruim ou digital de outra pessoa.
- **Relação com o voto:** no 1º turno, seções com mais liberações desse tipo votaram um pouco mais no 13 (0,13 ponto a cada 10 pontos de diferença). No 2º turno, na mudança entre os turnos e no comparecimento, a amostra não mostra relação. O padrão aponta para o perfil da seção, não para voto acrescentado, mas não exclui casos isolados ([amostra](liberacao-manual-nacional-2026.md#relação-com-o-voto-e-com-o-comparecimento)).
- **Prova:** mensagens do log público de cada seção, [amostra com script e resultado](liberacao-manual-nacional-2026.md) e [biometria](biometria-1t-2t-2026.md).

## 7. Teste de integridade com divergências sem explicação (alta)

- **Fato:** os relatórios do TCU registram divergência em ao menos 82 urnas no 1º turno e 38 no 2º, de 648 por turno. Quase todas foram atribuídas a erro de digitação, muitas com vídeo.
- **Fato:** quatro ficaram sem explicação concluída: AP 4/68, AP 6/134, RR 4/25 e PA 73/807. Nas três primeiras, faltou a gravação em vídeo.
- **Fato:** a norma veda fornecer a imagem do boletim, o registro de votos e os logs das urnas do teste (art. 66-J da Res. TSE 23.673/2021). A vedação é nova: foi incluída em 2026 pela Res. 23.758.
- **Consequência:** ninguém de fora pode reconferir o teste, nem mesmo nos casos em que a comissão não chegou a uma conclusão.
- **O que ainda pode esclarecer:** o TSE tem até 90 dias depois do 2º turno, isto é, até 23/01/2027, para publicar o relatório consolidado (art. 66, § 3º). E questionamento por escrito sobre o resultado da auditoria obriga a guardar o material até a decisão final (art. 72, § 4º). Não verificamos quem é aceito como autor desse questionamento.
- **O que isso não significa:** nenhum relatório atribui divergência a defeito ou adulteração da urna.
- **Correção:** a versão anterior dizia que uma rotina ativada depois das 17h não seria vista no teste. Os relatórios mostram urnas do teste fechadas até 17:56 no PA e votação até 19h na PB. Nas urnas reais, também não encontramos diferença de voto associada ao horário dentro do mesmo local (+0,03 ponto, IC 95% de -0,01 a +0,07).
- **Prova:** [leitura dos 54 relatórios](teste-integridade-tcu-2026.md), [encerramento x voto](encerramento-minuto-t2-2026.md).

## 8. Urnas destruídas sem lista pública (alta)

- **Segundo a imprensa e a Justiça Eleitoral:** urnas dos modelos 2010 e 2011 foram trituradas em Guarulhos (SP) entre 9 e 13/11/2026. O recolhimento começou em fevereiro de 2026, antes da eleição. Segundo o TSE, servidores do tribunal acompanham o descarte, e as urnas usadas em 2026 seguem lacradas.
- **Fato:** procuramos e não localizamos lista de números de série nem laudo. O relatório conclusivo da empresa é devido no término dos trabalhos, previsto para março de 2027, portanto a falta dele hoje não é descumprimento.
- **Fato:** nenhum boletim de 2026 saiu de urna desses modelos.
- **Consequência:** a afirmação de que só esses modelos foram destruídos não pode, por enquanto, ser conferida pelo público.
- **Prova:** [urnas destruídas](ac-urna-vencida-2026.md#as-urnas-destruídas).

## 9. Hashes oficiais sem assinatura e com lacunas (média)

- **Fato:** as listas de hashes do software foram publicadas em páginas sem assinatura digital. Há arquivos verificados na carga das urnas que não estão nas listas pelo nome.
- **Fato: a norma manda assinar esse arquivo.** "O arquivo com os resumos digitais será assinado digitalmente" por quem preside o TSE e por quem responde pela área de tecnologia, e a cópia deve ser publicada no site (Res. TSE 23.673/2021, arts. 24, parágrafo único, e 25). O que o público recebeu não traz a assinatura. Isso não prova que ela não foi feita: falta publicá-la.
- **Fato:** o programa que divulga os resultados na internet travou no 1º turno e teria "nova rotina técnica". Ele não aparece nas 32 listas oficiais de hashes.
- **Prova:** [hash do software](hash-software-urna-2026.md).

## 10. Pacotes de resultados trocados sem aviso (média)

Houve duas trocas, e não encontramos aviso de nenhuma:

- **22/10/2026, pacotes do 1º turno.** Nas 22 UFs em que foi possível comparar com a versão de 07/10, entraram as imagens dos boletins e, no MA, um registro de votos (RDV) que faltava. Esse RDV pode ter entrado só em 03/11. Boletins, logs e assinaturas são iguais. SP não pôde ser comparado, e de BA, GO, MG, RJ e RN não há cópia antiga.
- **03/11/2026, três pacotes** (MG e MA no 1º turno, SP no 2º). Em MG saiu a imagem do boletim de uma urna. Em SP, o log e a assinatura de uma seção foram regravados com o mesmo conteúdo que a urna assinou. No MA, nenhum arquivo de urna mudou em relação a outubro.

**O que já foi verificado:**

- Nenhum voto mudou. Os boletins dos três pacotes conferem com a assinatura das urnas e com a leitura feita antes da troca.
- Depois de 05/11 não houve mudança: em 19/12/2026, 1.996.828 arquivos servidos pelo TSE foram comparados, por tamanho e CRC-32, com o manifesto daquela data, com 0 diferenças. Como o manifesto é posterior às trocas, essa conta não serve para examiná-las.

**Prova:** [reconferência de dezembro](reconferencia-dezembro-2026.md), [pacote nacional](pacote-nacional-imgbu-logs-2026.md), [republicação do MA](ma-republicacao-2026.md), [acervo](acervo-bu-2026.md).

## 11. Biometria que aceitou a digital errada no teste oficial (alta)

- **Fato:** no teste de integridade, a urna liberou o voto com a digital de quem operava o teste, como se fosse a do eleitor, em SC, MA, DF e CE. O relatório do DF registra: "O sistema reconheceu a impressão digital do mesário como se fosse a do eleitor".
- **O que não se sabe:** com que frequência isso ocorreu na eleição real. Não localizamos a taxa de erro do leitor.
- **O que isso não significa:** não é prova de voto no lugar de outra pessoa na eleição. São casos do teste.
- **Prova:** [relatórios do TCU](teste-integridade-tcu-2026.md#a-digital-errada-liberou-o-voto).

## 12. Liberados sem digital que não assinaram o caderno (alta)

- **Fato: o controle em papel também falhou onde foi examinado.** Em seções de Caruaru (PE), cartórios informaram liberados sem digital que não assinaram o caderno. No caso mais claro, a seção 105/247 no 1º turno, foram 6 de 24. Os cartórios atribuem a erro dos mesários.
- **Limite:** são poucas seções, escolhidas por já parecerem estranhas. Em duas delas, da zona 106, o número citado pelo cartório é o do 2º turno, e a comparação precisa ser refeita. A dimensão no país é desconhecida.
- **O que isso não significa:** falta de assinatura não prova voto falso. Mostra que, ali, nem a biometria nem o papel confirmam quem votou.
- **Prova:** [documentos oficiais](documentos-oficiais-2026.md#5-pernambuco-liberados-sem-digital-e-sem-assinatura-no-caderno).

## 13. Sistemas adaptados na noite do 2º turno sem registro público (média)

- **Fato:** o TSE declarou "adaptações nos sistemas e nas rotinas de apuração" na noite de 25/10, um dia depois da conferência pública. Não localizamos ata nem aviso do que mudou. Se houve mudança de programa, a norma manda divulgá-la no site e comunicá-la às entidades fiscalizadoras (Res. TSE 23.673/2021, art. 28).
- **O que isso não significa:** pode ter sido só pausa ou configuração. A soma refeita por este projeto é igual à oficial.
- **Prova:** [documentos oficiais](documentos-oficiais-2026.md#2-sistemas-adaptados-na-noite-do-2º-turno-sem-registro-público-do-que-mudou).

## 14. O teste público desta eleição usou um só modelo de urna (alta)

- **Fato:** o [edital de 2025](https://web.archive.org/web/20250815123619/https://www.tse.jus.br/eleicoes/arquivos/edital-2025/@@display-file/file/Edital-2025.pdf), que vale para a eleição de 2026, lista como objeto do teste só a "Urna modelo UE2022, com seus respectivos firmwares e mídias eletrônicas" (item 1.4, f).
- **Fato:** o [TSE informou em agosto de 2026](https://www.tse.jus.br/comunicacao/noticias/2026/Agosto/veja-os-modelos-de-urna-que-serao-utilizados-nas-eleicoes-gerais-2026) ter 563.910 urnas em uso: 217.145 UE2022, 222.323 UE2020, 95.065 UE2015 e 29.377 UE2013. Só 39% são do modelo testado.
- **Fato:** as UE2013 e UE2015 (124.442 urnas, 22%) também ficaram fora do teste de 2023. São elas que dependem da autoridade certificadora vencida (falha 3) e fizeram 199.942 boletins em 2026.
- **Fato: a parte que muda de um modelo para outro não estava no teste.** Pelas listas oficiais de hash, o programa de votação é o mesmo arquivo nos quatro modelos. A camada que controla o equipamento é diferente. O módulo `msd.ko` e a biblioteca `libapihwilmsd.so` só existem nas UE2013 e UE2015.
- **Fato: a norma permite testar o equipamento.** O art. 2º da Res. TSE 23.444/2015 inclui no objeto do teste "o hardware da urna e seus softwares embarcados". Não encontramos nela a obrigação de oferecer todos os modelos.
- **Fato: testes antigos usaram outro software.** A UE2013 foi testada em 2016 e a UE2015, em 2017, 2019 e 2021. A versão da urna era 8.26 em 2022 e 10.23 em 2026.
- **O que o TSE diz:** o modelo UE2022 é "tecnicamente quase idêntico à UE2020", e "os recursos são os mesmos em todas as versões do aparelho". Isso reduz o peso da ausência da UE2020, mas não trata das diferenças das UE2013 e UE2015.
- **Consequência:** o teste público desta eleição não permitiu atacar o equipamento das UE2013 e UE2015.
- **Não localizamos** explicação do TSE para a escolha de um só modelo.
- **Correção possível:** exigir em norma que todo modelo usado na eleição esteja no teste.
- **Prova:** [o que os testes públicos deixam de fora](testes-publicos-seguranca.md), com o edital de cada ano, e as [listas oficiais de hash](https://www.tse.jus.br/eleicoes/urna-eletronica/seguranca-da-urna/hash/resumos-digitais-hashes-das-eleicoes-2026-1o-e-2o-turnos).

## 15. A mídia que ativou o 2º turno não tem hash público e deu erro em quase todas as urnas (alta)

- **Fato:** para o 2º turno, a norma manda inserir uma nova mídia de resultado (MR) na urna usada no 1º (Res. TSE 23.751/2026, art. 108). A urna instala dela um pacote de dados, o `turno2.jez`. Mensagens de erro do log mostram isso, como "Descompactação dos dados de 2º turno da MR para a MI" (a memória interna).
- **Fato: o log registra a ativação, mas não o que foi instalado.** Em 314 logs completos, todos trazem a série da mídia, o computador e a hora em que ela foi gerada e "Urna transitada para 2º Turno". Nenhum cita o `turno2.jez`, o hash dele nem o resultado da conferência da assinatura. As conferências seguintes continuam citando pelo nome só os dados do 1º turno. Em 75 logs de 2022 já era assim.
- **Fato: o pacote não tem hash publicado.** As [32 listas oficiais de 2026](https://www.tse.jus.br/eleicoes/urna-eletronica/seguranca-da-urna/hash/resumos-digitais-hashes-das-eleicoes-2026-1o-e-2o-turnos) trazem programas e chaves. Elas não incluem arquivos de dados, nem os do 1º turno. Não localizamos descrição do conteúdo do `turno2.jez` nem de quem o assina. Em [vídeo oficial de 2025](https://www.youtube.com/watch?v=RKPlIo__9tY) (aos 11 minutos), o chefe da área que faz o software diz que são assinados "todos os arquivos de dados que entram na urna".
- **Fato: erro sem explicação.** No dia do 2º turno, 497.702 das 499.178 seções com log registraram "Problema ao desmontar a MR". No dia do 1º, foi uma. O [manual de logs do TSE](https://www.tse.jus.br/eleicoes/eleicoes-2026-content/arquivos/log-do-ecossistema) define ERRO como "situações de exceção" e não traz essa mensagem.
- **Fato: o erro acompanha a leitura da mídia.** Em 1.120 logs de 2026, sorteados nas 27 UFs e no exterior, a urna leu essa mídia em 3.576 aberturas do programa de votação e registrou o erro em 3.575. Das 1.471 seções sem nenhuma linha de erro no dia 25/10, 1.462 já o tinham registrado antes, na preparação; a maioria só não reabriu o programa no dia. Apenas 9 não o têm em nenhum dia. Não é defeito de algumas urnas: é comportamento do sistema com essa mídia.
- **Fato: não ocorria em 2022.** Em 1.120 logs do 2º turno de 2022, sorteados nas 27 UFs e no exterior, a urna também leu essa mídia e nenhum traz o erro. Outra auditoria independente, o [Lab Transparência](https://site.urnas2026.here.now/), informa ter lido todos os logs disponíveis daquele turno: zero em 471.983 seções.
- **Fato: em 212 seções o programa de votação falhou ao abrir.** O log mostra "Falha na execução do aplicativo" junto com a falha ao desmontar a mídia. No momento da falha, todas usavam UE2015 (206) ou UE2013 (6), que são 20% das urnas do 2º turno. Nas UE2020 e UE2022, nenhum caso. A mesma urna abriu ao ser religada, na mediana 6 minutos e meio depois, e as 212 votaram e encerraram.
- **Fato: nas 212 seções, o erro tem sempre o mesmo código, 19.** O log traz "DesmontarMRSemDesabilitar():190:7242 - Falha ao desmontar mídia de resultado (19)". São 219 registros, 212 no dia da votação e 7 na preparação, e nenhum traz outro número.
- **Fato: a mesma função existe no simulador de votação do TSE.** O tribunal declarou ter reutilizado nele "parte do código-fonte do software da urna" ([Estadão/TecMundo](https://www.estadao.com.br/tecmundo/ciberseguranca/simulador-de-votacao-exibe-codigo-do-app-da-urna-eletronica-tse-afirma-intencao/), 08/10/2026). No [arquivo publicado](https://www.justicaeleitoral.jus.br/simulador-votacao/) (`vota_web_wasm.wasm`, SHA-256 `8579ef8d…1007e2`, conferido em 27/12/2026), a função manda um pedido a outro programa da urna, o INIT, e só gera esse erro quando a resposta não é zero. O número entre parênteses é a resposta recebida. Ou seja, o INIT respondeu 19 em todas as 212. A leitura partiu do índice de funções do projeto independente [UrnaDecomp](https://github.com/macabeus/UrnaDecomp).
- **O que isso não resolve:** no Linux, 19 é o erro "dispositivo inexistente", mas o INIT não está no simulador, e não há como confirmar que ele usa essa tabela. A mensagem das outras seções, "Problema ao desmontar a MR", vem de um programa que também não está lá e não traz código. O simulador não é o programa lacrado nas urnas.
- **Fato: o sistema que grava a mídia também não guarda o hash.** Os logs do GEDAI, nas 4.360 estações do pacote de 25/10, registram 19.323 lotes de mídia de resultado gerados para o 2º turno, em 3.286 estações. Nenhuma linha traz o hash da mídia ou do `turno2.jez`. A geração do lote não registra a série da mídia nova: ela só aparece quando uma mídia já usada é sobrescrita (11.531 linhas) ou no aplicativo ADH. Na mídia de votação, a série é registrada. Houve 20 falhas de cópia de arquivos do 2º turno para a mídia (`turno2.vsc` e `turno2.jez`), em 13 UFs.
- **Fato: a mídia recusada foi aceita minutos depois.** No dia da votação, em Camapuã (MS) e em duas seções de São Paulo (SP), a urna recusou a assinatura do `turno2.jez` e mandou inserir uma nova mídia de resultado. Nas três, a mesma mídia, com o mesmo número de série, foi aceita de 3 a 14 minutos depois, e a votação abriu. O log não registra o motivo da recusa nem o resultado da segunda conferência** ([lista](hash-software-urna-2026.md#recusas-de-programa-em-todo-o-país)).
- **Fato: a conferência por amostragem não alcança essa mídia.** No Teste de Autenticidade, a MR é retirada antes da verificação e recolocada depois (Res. TSE 23.673/2021, arts. 78 e 79). A ata de preparação registra a quantidade de mídias por tipo e não exige hash nem número de série delas. Ela traz em anexo os relatórios de hash das urnas verificadas e o "Extrato de 2º Turno" emitido por cada urna (Res. TSE 23.751/2026, arts. 105, § 2º, e 108, § 2º). Não vimos esses anexos.
- **Fato: a urna aceitou um pendrive comum como mídia de resultado.** No teste público de 2025, um investigador usou "um pendrive comum" no lugar da MR. Segundo o [compêndio do TSE](https://www.tse.jus.br/eleicoes/eleicoes-2026-content/arquivos/compendio-teste-publico-de-seguranca-dos-sistemas-eleitorais-de-2025-teste-publico-da-urna) (p. 486), "a urna não acusou erro em seu autoteste, gravou os dados da eleição e imprimiu o BU normalmente", e os dados foram enviados. O teste foi registrado como "sem achado", porque o objetivo era quebrar o sigilo do voto, o que não ocorreu. Foi na UE2022 e não tratou da ativação do 2º turno.
- **O que o TSE diz:** a [checagem oficial sobre essas mídias](https://www.justicaeleitoral.jus.br/fato-ou-boato/checagens/2026/e-falso-que-uso-de-midias-e-computadores-na-transmissao-dos-resultados-permita-manipular-votos) as descreve como transporte dos resultados. Ela não menciona que, no 2º turno, a mídia também leva dados para dentro da urna.
- **O que existe contra isso:** a urna confere a assinatura do pacote. Em Vespasiano, Bambuí e Montes Claros (MG), 73 urnas recusaram a mídia, que foi trocada. A gravação e a preparação seguem as mesmas formalidades públicas do 1º turno (Res. TSE 23.751/2026, art. 107).
- **Consequência:** quem só tem os dados públicos não consegue saber o que o pacote continha nem conferir se era o esperado.
- **O que falta saber:** a causa do erro, e por que os 212 bloqueios ficaram só nos dois modelos mais antigos.
- **Correção possível:** publicar o hash de cada `turno2.jez`, registrar no log o nome, o hash e a conferência do pacote, publicar a série de cada mídia gerada e explicar o erro.
- **Prova:** [lista das 212 seções](../data/parquet/2026/t2/midia_resultado/bloqueios.csv), [contagem nacional das mensagens](pacote-nacional-imgbu-logs-2026.md) e o script `scripts/ele2026/midia_resultado_t2.py`, que refaz a lista e as amostras de 2022 e de 2026. A contagem do GEDAI está em `scripts/ele2026/gedai_midia_resultado.py` ([resumos](../data/parquet/2026/t2/midia_resultado/)). A leitura dos 314 logs completos e das 73 recusas foi única, sem script publicado.

## 16. A lista de urnas bloqueadas quase não tem itens (alta)

- **Fato: a norma prevê o bloqueio.** O certificado da urna é revogado "por retirada das placa-mãe da urna eletrônica para manutenção", com pedido em até 5 dias úteis ([declaração da AC URNA](fontes-oficiais/autoridades-certificadoras/DPC-PC-ACURNA.pdf), itens 4.9.1 e 4.9.4). O item 3.4 é mais brando: a revogação "poderá ser feita". O contrato de manutenção de 2026 também trata das informações "necessárias à revogação de certificados digitais" (item 5.1.7.2).
- **Fato: houve muitos reparos.** O TSE registrou 1.412 reparos de placa-mãe em laboratório, de janeiro de 2022 a outubro de 2024: 1.037 em UE2013 e 375 em UE2015 ([termo de referência](fontes-oficiais/contratos/pregao-90005-2026-termo-de-referencia.pdf), Anexo IX).
- **Fato: a lista tem três bloqueios,** todos de 16/05/2025. As listas das UE2020 e UE2022 estão vazias.
- **Fato: houve certificados novos em 2026 e nenhum bloqueio novo.** Entre as urnas do 2º turno, 90 (30 UE2013 e 60 UE2015) têm certificado emitido em 2026, 85 deles antes da lista de 27/09/2026. O último bloqueio é de 16/05/2025. A norma diz que, fora da fábrica, a urna gera chaves "em procedimentos de revogação e regeração de chaves" (item 4.3.1, p. 15). Que cada certificado novo corresponda a uma placa retirada é inferência: só o registro de emissão confirma.
- **O que o TSE diz:** certificados de equipamentos extraviados "podem ser revogados", e a urna aceita "não pode constar da lista de equipamentos bloqueados" ([checagem](fontes-oficiais/comunicados/fato-ou-boato-certificado-2026.html)).
- **O que confere:** nenhum dos três certificados bloqueados foi usado em 2026. Nenhum número de urna aparece com dois certificados entre 2022 e 2026.
- **Consequência:** a lista só protege contra o que está nela. Uma placa fora de controle com certificado não bloqueado poderia, em tese, assinar arquivos como uma urna legítima. É inferência técnica, sem indício de que tenha ocorrido, e a totalização só aceita urna associada à seção.
- **O que falta saber:** quantas placas distintas são (o número é de reparos), quantas exigiam bloqueio, quantas voltaram à mesma urna e se a regra já valia em 2022. Só temos a versão 1.1 do documento.
- **Correção possível:** publicar o total de placas retiradas, de bloqueios pedidos e todas as listas emitidas.
- **Prova:** [regra por regra](regras-ac-urna-2026.md#placas-mãe-reparadas-e-certificados-bloqueados) e o script `scripts/ele2026/conferir_regras_ac.py`.

## Item retirado da lista

A versão anterior citava como falha três seções assinadas por urna diferente da registrada. São 17 (14 no 1º turno e 3 no 2º), e a correspondência oficial explica todas como "BU gerado por RED em urna de seção": o Recuperador de Dados emitiu o boletim em outra urna. As assinaturas são válidas. **Não é consequência do certificado vencido:** em 12 das 17, a autoridade da urna que assinou estava válida. Continua faltando publicar o motivo de cada recuperação ([confronto](confronto-dados-abertos-2026.md)).

## O que o TSE diz sobre criptografia pós-quântica

O TSE divulgou em dezembro de 2026 que as urnas "já utilizam criptografia pós-quântica" ([rádio](https://www.tse.jus.br/comunicacao/radio/2026/Dezembro/urnas-eletronicas-ja-utilizam-criptografia-pos-quantica-para-reforcar-a-seguranca-digital), [notícia](https://www.tse.jus.br/comunicacao/noticias/2026/Dezembro/como-a-tecnologia-quantica-ajuda-a-proteger-as-eleicoes-brasileiras)). A notícia, de 14/12/2026, foi lida na íntegra em 19/12/2026. A página do rádio foi lida só no resumo.

| Afirmação | Avaliação | Evidência |
|---|---|---|
| As urnas já usam criptografia pós-quântica | **Verdadeira, mas incompleta** | A assinatura de software segue o formato da família Dilithium, nível 5 (Dilithium5 ou ML-DSA-87), em 636 de 636 assinaturas testadas, contra 0 de 200.000 sequências aleatórias |
| O uso começou em 2022 | **Compatível com os arquivos** | 24 de 24 assinaturas de 2022 das amostras do projeto têm o mesmo formato. A norma final do ML-DSA é de agosto de 2024, portanto as de 2022 seguem uma versão anterior dessa família |
| É usada "em diferentes etapas do processo eleitoral", inclusive nos dados biométricos | **Não verificável por completo** | Só a assinatura nos arquivos publicados pode ser examinada |
| "Ajuda a verificar se os programas utilizados nos equipamentos são autênticos" | **Não verificável por quem está de fora** | A chave pública não é divulgada, e os arquivos não trazem medida do programa em execução |
| "Até o momento, não houve ataque bem-sucedido contra a biblioteca durante o TPS" | **Incompleta** | A geração das chaves é [excluída do teste](testes-publicos-seguranca.md). A notícia não informa isso |

**O que a divulgação não deixa claro:**

1. **A identidade da urna não é pós-quântica.** A assinatura feita com a chave própria de cada urna usa curvas elípticas (ECDSA P-521 ou Ed521) em todas as 499.207 seções do 2º turno. É essa assinatura que o público consegue conferir.
2. **Técnicos do TSE já descreveram isso.** Em artigo de 2025, escrevem que o módulo das urnas antigas tem "restrições severas de armazenamento, o que inviabiliza a inclusão de novos algoritmos", e que o módulo mais recente "possui margem para uma atualização de firmware" que inclua o algoritmo pós-quântico ([Monteiro et al., SBSeg 2025](https://doi.org/10.5753/sbseg_estendido.2025.14089)). Os arquivos de 2026 mostram que a assinatura das urnas continuou sem ele.
3. **A parte pós-quântica não pode ser conferida.** Sem a chave pública, só se reconhece o formato. Não se sabe se as assinaturas são válidas.
4. **Ela não resolve as falhas acima.** Criptografia pós-quântica protege contra computadores quânticos futuros. Não prova qual software rodou nem corrige uma autoridade vencida.

5. **A notícia não cita o certificado vencido.** Ela foi publicada 17 dias depois de a Ouvidoria, segundo a imprensa, confirmar o uso da AC URNA vencida e dizer que não identificou comprometimento dos arquivos.

Não encontramos, na notícia, afirmação sobre esse tema que os arquivos provem ser falsa. O problema é de omissão.

## O que fazer

1. **Até 07/01/2027:** as entidades fiscalizadoras podem pedir a verificação das urnas, com fatos, indícios e plano de trabalho (Res. TSE 23.673/2021, art. 51).
2. **O quanto antes:** qualquer cidadão pode enviar a [representação ao Ministério Público Eleitoral](pedidos-lai-tse-2026.md#representação-ao-ministério-público-eleitoral-verificação-e-preservação-das-urnas), que é uma dessas entidades.
3. **Até 12/01/2027:** os lacres são obrigatórios, exceto nas urnas que deram defeito no dia e foram substituídas, que podem ir para manutenção "a qualquer tempo" (Res. TSE 23.751/2026, art. 272, § 1º). É também o último dia para as entidades fiscalizadoras pedirem cópias, com cadeia de custódia, dos logs do GEDAI, da recepção e do banco da totalização (Res. TSE 23.673/2021, arts. 46 e 48). A partir de 13/01 podem ser removidos, e as mídias, formatadas, salvo se o conteúdo for objeto de processo judicial. Já o descarte de cópias de segurança e a desinstalação dos sistemas também ficam suspensos por procedimento administrativo sobre a votação (Res. TSE 23.673/2021, art. 82).

O [checklist](ac-urna-vencida-2026.md#checklist-o-que-precisa-ser-preservado-e-respondido) lista o que precisa ser preservado e publicado.

## Correções de 21 a 26/12/2026

- Falha 3 (26/12/2026): o projeto dizia não estar provado que o uso do certificado vencido foi deliberado. O TSE afirma que foi, em checagem de 18/12 cujo texto completo só conseguimos abrir em 26/12. Entram também as regras da AC URNA ([regra por regra](regras-ac-urna-2026.md)).
- Entra a falha 16 (26/12/2026), sobre a lista de certificados bloqueados.
- Entram as falhas 14 e 15 (26/12/2026). O trecho sobre os modelos de urna sai da falha 5 e vai para a 14.
- Certificado vencido (26/12/2026): o projeto dizia não haver sinal de ligação entre a AC URNA e o software da urna. Estava errado: na UE2015, ela está acima das chaves que conferem a partida e o sistema ([detalhes](ac-urna-vencida-2026.md#o-certificado-vencido-e-o-software-da-urna)).
- A lista passa de 10 para 13 falhas (22/12/2026), sem achado novo: as falhas 6 e 9 reuniam problemas diferentes, agora separados nas falhas 11, 12 e 13. As correções abaixo usam a numeração anterior.
- O prazo passa a ser 07/01/2027. A versão anterior citava só 12/01/2027, data dos lacres.
- Entram a posição do TSE relatada pela imprensa, os dois modelos de validação e a prova de que 90,7% dos certificados da AC URNA já existiam em 2022.
- Os 892 números de série são descritos como lacunas de numeração.
- A falha 10 passa a citar também a troca de 22/10. A versão anterior usava como prova a comparação com o manifesto de 05/11, que é posterior às trocas.
- A falha 1 cita a verificação dos arts. 51 e 52, e a falha 5, o que o TSE declarou sobre a compilação.
- Falha 6: a estimativa passa de 3,2 e 2,8 milhões para 3,0 e 2,7 milhões. Os valores anteriores não correspondiam à fração publicada da amostra.
- Falha 6 (22/12/2026): amostra de 5.000 seções por turno, com script e resultado no repositório. A estimativa passa a 3,3 e 2,8 milhões. Sai a frase de que não havia efeito a favor de nenhum candidato, porque a amostra maior mostra uma relação pequena com o voto no 13 no 1º turno.
- Falha 3 (22/12/2026): entram a data de carga das urnas, posterior ao vencimento, o estudo técnico de 2024 e a checagem publicada pela Justiça Eleitoral em 18/12, que a versão anterior não conhecia.
- Falhas 3, 5, 6 e 9 (22/12/2026): entram documentos oficiais sobre os cofres de chaves, o teste público, a identificação do mesário, o caderno em Pernambuco e as mudanças de sistema entre os turnos.
- Falha 12 (22/12/2026, numeração nova): entra a ressalva de que, em duas seções de Caruaru, o número citado pelo cartório é o do 2º turno. O caso mais claro passa a ser o da seção 105/247.
- Falha 3 (22/12/2026): a carga depois do vencimento vale também para as urnas de todas as 99.985 seções do 1º turno ligadas a essa autoridade ([detalhes](ac-urna-vencida-2026.md)). O documento detalhado citava 98.025.
