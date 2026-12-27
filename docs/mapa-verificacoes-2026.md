# Mapa das verificações da eleição de 2026: o que foi feito e o que falta

Lista única de tudo o que uma auditoria independente da eleição presidencial de 2026 precisa conferir, com o estado de cada item neste projeto. Serve para quem quiser continuar o trabalho, repetir uma verificação ou cobrar dados do TSE.

Estados: **feito** (com documento e números), **falta** (possível com dados públicos, ainda não feito), **depende do TSE** (o dado não é público), **impossível hoje** (nenhum dado existente permite).

Atualizado em 26/12/2026.

> **Prazo: 07/01/2027.** É o último dia para as entidades fiscalizadoras pedirem verificação das urnas (Res. TSE 23.673/2021, art. 51). Os lacres são obrigatórios até 12/01/2027 e podem ser removidos a partir de 13/01.

## 1. Arquivos das urnas (BU, RDV, log, imagem do BU, assinaturas)

| Verificação | Estado | Resultado ou próximo passo | Documento |
|---|---|---|---|
| Assinatura de hardware de todos os arquivos de todas as seções, 2º turno | feito | 5.487.289 assinaturas, 0 inválidas | [certificados do 2º turno](certificados-2turno-2026.md) |
| Cadeia de certificados até a raiz | feito em 26/12 | até a AC intermediária: amostra de 5% no 1º turno e todas as 499.207 seções no 2º, sem falha; da intermediária à raiz: seis autoridades, sem falha | [certificados do 2º turno](certificados-2turno-2026.md), [regras da AC URNA](regras-ac-urna-2026.md#o-que-confere) |
| Certificados bloqueados x placas-mãe reparadas | feito em 26/12; motivo depende do TSE | três bloqueios, diante de 1.412 reparos em UE2013 e UE2015 de 2022 a outubro de 2024; nenhum bloqueado foi usado em 2026 | [regras da AC URNA](regras-ac-urna-2026.md#placas-mãe-reparadas-e-certificados-bloqueados) |
| Validade da AC URNA, emissora dos certificados das UE2013 e UE2015 | feito em 18/12 | vencida desde 18/07/2026 e usada em 199.942 boletins dos dois turnos; 54 certificados de urna com data posterior ao vencimento, em 98 boletins. Falham os 199.942 pela RFC 5280 e só os 98 pelo modelo de cadeia; a [norma do TSE](regras-ac-urna-2026.md) segue, na prática, o segundo, com exceção para o certificado vencido. 90,7% dos certificados já existiam em 2022 | [certificado vencido](ac-urna-vencida-2026.md) |
| Lista de revogação (LCR) das AC de urna e de totalização | feito em 26/12 | as listas das seis AC da urna foram obtidas e têm assinatura válida: três bloqueios na AC URNA, nenhum usado em 2026. A da raiz venceu em 03/11/2024. A da AC DIVULGACAO, de 06/11/2026, está no Internet Archive: assinatura válida e nenhum revogado | [regras da AC URNA](regras-ac-urna-2026.md), [reconferência](reconferencia-dezembro-2026.md) |
| Formato da assinatura de software (CEPESC) | feito em 19/12 | 636 de 636 assinaturas testadas seguem o formato da família Dilithium, nível 5 (Dilithium5 ou ML-DSA-87), contra 0 de 200.000 sequências aleatórias. Só o formato é reconhecido: sem a chave pública, nenhuma pode ser verificada | [hash do software](hash-software-urna-2026.md) |
| RDV x BU, voto a voto, todas as seções, dois turnos | feito | 0 divergências | [RDV x BU x log](rdv-log-2026.md) |
| Recontagem dos BUs com um segundo leitor, escrito do zero | feito em 19/12 | 998.414 BUs, 0 erro de estrutura, 0 diferença de voto para presidente por seção, município, UF e Brasil. Nos outros cargos, o voto por candidato não foi comparado com os totais oficiais | [reconferência](reconferencia-dezembro-2026.md) |
| Imagem do BU (`-imgbu.dat`, o texto do boletim impresso) x BU binário, todas as seções, dois turnos | feito em 04/11 | votos iguais em 499.176 pares no 1º turno e 499.178 no 2º; 9 seções de contingência com código de urna diferente e votos idênticos | [pacote nacional](pacote-nacional-imgbu-logs-2026.md) |
| Log eleitor a eleitor x BU, todas as seções | feito em 04/11 | votos no log = comparecimento em 499.167 seções (1º) e 499.171 (2º); em 16 falta o log de uma urna ou um trecho antes de um reinício, ou sobra o log de outra seção, todas com RDV igual ao BU | [RDV x BU x log](rdv-log-2026.md), [pacote nacional](pacote-nacional-imgbu-logs-2026.md) |
| Liberações sem biometria, sequências rápidas de votos e votos na última hora, todas as seções | feito em 04/11 | nenhum intervalo abaixo de 10 s; 1 sequência rápida só sem biometria no Brasil (6 votos); sem relação com o voto | [biometria](biometria-1t-2t-2026.md), [pacote nacional](pacote-nacional-imgbu-logs-2026.md) |
| Liberações manuais com digital que não é de mesário registrado | feito em 22/12, em amostra de 5.000 seções por turno | 39,1% das liberações manuais no 1º turno (margem de 1,2) e 32,0% no 2º (margem de 1,1): o log não mostra quem autorizou. Isso não é prova de voto falso. Relação pequena com o voto no 13 no 1º turno (0,13 ponto a cada 10), sem relação na mudança entre os turnos nem no comparecimento. Falta a contagem em todas as seções | [amostra](liberacao-manual-nacional-2026.md), [falhas de controle, item 6](falhas-de-controle-2026.md#6-voto-liberado-sem-mesário-identificado-no-log-alta) |
| Logs das seções assinadas mais de 1 hora depois da emissão do BU | feito em 19/12 | 184 seções do 2º turno, 0 voto ou habilitação depois da emissão; 142 estavam paradas na pergunta sobre a qualidade do BU impresso | [reconferência](reconferencia-dezembro-2026.md) |
| Relógio adiantado na zona 0053 de MT, 1º turno | feito | 78 seções com o relógio cerca de 1 hora adiantado; não altera a contagem de votos | [consistência dos BUs](auditoria-consistencia-bu-2026.md) |
| Pacote oficial do 2º turno x arquivos publicados na noite | feito | 998.356 de 998.356 idênticos | [verificações externas](verificacoes-externas-2turno-2026.md), seção 6 |
| Reconferência periódica dos arquivos publicados (troca no mesmo endereço) | feito até 27/10, em 03/11 e em 19/12 | 0 alterações, 0 remoções, 0 BU com segunda versão em 989.290 arquivos conferidos até 03/11; em 19/12, 1.996.828 arquivos iguais ao manifesto de 05/11 por tamanho e CRC-32 | [verificações externas](verificacoes-externas-2turno-2026.md), [certificado vencido](ac-urna-vencida-2026.md#os-boletins-mudaram-depois-da-eleição) |
| Releitura byte a byte dos BUs e das assinaturas, com novo SHA-512 | feito em 22/12 | 1.996.828 arquivos (998.414 por turno), 0 diferença, 0 ausente, 0 novo | [reconferência, seção 6](reconferencia-dezembro-2026.md#6-releitura-byte-a-byte-dos-boletins) |
| Pacotes do 1º turno: versão de 07/10 (Internet Archive) x versão atual | feito em 22 UFs; SP não pôde ser lido e 5 não têm cópia antiga | 246.537 BUs, com logs e assinaturas, iguais; a versão atual tem a mais as imagens do BU e, no MA, um RDV que faltava (entrou em 22/10 ou em 03/11) | [reconferência](reconferencia-dezembro-2026.md) |
| Coerência entre cargos no mesmo BU (Presidente x Governador no 2º turno; todos os cargos no 1º) | feito em 04/11 | 0 BUs com cargo que não fecha ou comparecimento diferente entre cargos em 787.986 BUs (1º turno de 2026, 2º turno de governador de 2026 e de 2022); voto dividido dentro da faixa de 2022 | [coerência entre cargos](coerencia-cargos-2026.md) |
| Zerésima de cada urna (relatório de zero votos antes da abertura) | feito em 04/11 | 998.354 logs: nenhum voto antes da zerésima; 2 seções sem zerésima no log publicado, ambas sem o log da urna que abriu a votação | [zerésima](zeresima-2026.md) |
| Pacote do MA 1º turno republicado em 03/11 | feito em 04/11 | nenhum arquivo de urna mudou (72.371 iguais ao catálogo de 13/10); o zip atual traz o RDV de MA 07846/0074/0228, que confere com a assinatura | [republicação do MA](ma-republicacao-2026.md) |
| `-hash.dat` e `-mr.ver` (assinados pela urna, não publicados) | depende do TSE | pedir publicação | [hash do software](hash-software-urna-2026.md) |

## 2. Software, carga e lacração

| Verificação | Estado | Resultado ou próximo passo | Documento |
|---|---|---|---|
| Programas verificados no log x lista oficial de hashes | feito na amostra de logs | todos na lista; divergências de nome e versão | [hash do software](hash-software-urna-2026.md) |
| Cargas das urnas x logs de preparação GEDAI | feito | 99,83% conferem; 862 sem log | [GEDAI do 2º turno](gedai-2turno-2026.md) |
| Assinatura dos logs de preparação GEDAI | feito em 21/12 | nos 18.201 logs dos 112 pacotes, o SHA-512 e a assinatura conferem com a chave que vem no próprio arquivo. O emissor não pôde ser verificado, portanto isso não prova quem criou a chave | [GEDAI do 2º turno](gedai-2turno-2026.md) |
| Correspondência efetivada (urna e carga de cada seção) x BU, dois turnos | feito em 19/12 | urna e carga iguais nas 499.207 seções de cada turno; 50 trocas sem marca de divergência no 2º turno e 17 no 1º; as 17 seções assinadas por outra urna constam como BU recuperado pelo RED | [dados abertos x BU](confronto-dados-abertos-2026.md), seção 4.7 |
| BU em planilha (BU na web, portal de dados abertos) x BU, dois turnos | feito; 2º turno em 19/12 | 0 divergência de voto. Faltam no produto só as seções sem nenhum voto | [dados abertos x BU](confronto-dados-abertos-2026.md), [reconferência](reconferencia-dezembro-2026.md) |
| Recursos do portal de dados abertos: disponibilidade e exclusões | feito em 19/12 | 1.465 recursos responderam; nenhum recurso excluído encontrado | [reconferência](reconferencia-dezembro-2026.md) |
| Lista de hashes assinada digitalmente | depende do TSE | publicada sem assinatura | [cadeia de confiança](cadeia-de-confianca-2026.md) |
| Hash do software em execução, assinado pela urna | impossível hoje | a urna não publica essa medição | [cadeia de confiança](cadeia-de-confianca-2026.md) |
| Compilação reproduzível (código inspecionado = binário lacrado) | impossível hoje | o TSE não publica ambiente nem passos | [cadeia de confiança](cadeia-de-confianca-2026.md) |
| O que os testes públicos de segurança deixam de fora | feito em 19/12 | geração de chaves e ambiente de compilação excluídos nos seis editais lidos, de 2016 a 2025. Em 2019 o TSE declarou ter atendido outra recomendação, a de analisar os binários compilados | [testes públicos](testes-publicos-seguranca.md) |
| Alcance de cada falha de controle, em boletins e votos | feito em 19/12 | 998.414 boletins dependem do software e das chaves; 600.909 saíram de modelos fora do teste público desta eleição; 199.942 dependem da autoridade vencida | [falhas de controle](falhas-de-controle-2026.md#alcance-quantos-boletins-dependem-de-cada-controle) |
| Relatórios das entidades que inspecionaram o código | depende do TSE e das entidades | nenhum publicado; 8 entidades inspecionaram | [verificações externas](verificacoes-externas-2turno-2026.md), seção 4 |
| Relatórios do Teste de Autenticidade (hashes emitidos por urnas sorteadas) | depende do TSE | não publicados por seção; pedir pela Lei de Acesso à Informação | [cadeia de confiança](cadeia-de-confianca-2026.md), [textos prontos](pedidos-lai-tse-2026.md) |
| **Relatórios do Teste de Integridade dos dois turnos** | feito em 19/12 | O TSE mantém [página com relatórios dos dois turnos](https://www.tse.jus.br/eleicoes/eleicoes-2026-content/testes-de-integridade-relatorios-referentes-aos-1o-e-2o-turnos). Este projeto leu os 54: ao menos 82 urnas com divergência no 1º turno e 38 no 2º, quase todas atribuídas a erro de digitação, e 4 sem explicação concluída. É a principal proteção contra adulteração igual em todas as urnas | [relatórios do TCU](teste-integridade-tcu-2026.md) |
| Conferência independente das urnas do Teste de Integridade | depende do TSE | a norma veda fornecer a imagem do boletim, o RDV e os logs dessas urnas (art. 66-J da Res. TSE 23.673/2021); faltam também as atas e os vídeos dos 4 casos sem conclusão. O relatório consolidado do TSE pode sair até 23/01/2027 (art. 66, § 3º) | [relatórios do TCU](teste-integridade-tcu-2026.md) |

## 3. Totalização e divulgação

| Verificação | Estado | Resultado ou próximo passo | Documento |
|---|---|---|---|
| Soma dos BUs = resultado oficial (Brasil, UF, município), dois turnos | feito | igual voto a voto | [consistência dos BUs](auditoria-consistencia-bu-2026.md) |
| Assinatura JWS dos resultados divulgados | feito | 11.572 válidas | [JWS da totalização](jws-totalizacao-2026.md) |
| Totais divulgados ao longo da noite nunca caíram | feito | 15.682 versões | [verificações externas](verificacoes-externas-2turno-2026.md) |
| Versões da noite do 2º turno refeitas pela soma dos BUs | feito em 19/12 | 12.775 versões guardadas, nenhuma contagem diminuiu. Das 9.365 com votos, 9.279 batem exatamente e 86 ficam dentro do intervalo das seções totalizadas no mesmo segundo | [reconferência](reconferencia-dezembro-2026.md) |
| Totais depois da noite da eleição | feito em 03/11 e em 19/12 | nenhuma versão nova do 2º turno desde 25/10 23:27:02; em 19/12, 23.144 arquivos dos dois turnos iguais byte a byte aos de outubro | [verificações externas](verificacoes-externas-2turno-2026.md), seção 6, e [reconferência](reconferencia-dezembro-2026.md) |
| Hora de emissão do BU x hora da própria totalização | feito | 7 BUs do 2º turno e 48 do 1º com emissão posterior; 45 dos 48 são de MT, onde havia urnas com o relógio adiantado | [reconferência](reconferencia-dezembro-2026.md) |
| Ordem de chegada das seções e cruzamentos da curva acumulada | feito | os "vales" de 2022 são efeito do desempate na ordenação (um por segundo); a virada tardia vem da ordem das seções | [ordem de envio](ordem-de-envio-viradas-2022-2026.md) |
| Últimas seções recebidas no 1º turno (PR, 07/10) | feito em 04/11 | já somadas no resultado oficial de 05/10; o horário de 07/10 é reenvio do mesmo pacote; o motivo do reenvio vai ao TSE | [seções tardias do PR](pr-secoes-tardias-1t-2026.md) |
| Horário de encerramento da urna x voto (alegação de rotina a partir de 17:01) | feito em 05/11 | degrau explicado pelo local: some dentro do mesmo local de votação, já existia no 1º turno e em 2022. Parte das urnas do Teste de Integridade também fechou depois das 17h (até 17:56 no PA, 1º turno) | [encerramento x voto](encerramento-minuto-t2-2026.md), [relatórios do TCU](teste-integridade-tcu-2026.md#o-horário-de-encerramento) |
| Voto por seção x horário de chegada (injeção tardia) | feito | curva reproduzida pela geografia de chegada; desvios de centésimos de ponto, que somam de 0,8% a 2,1% da margem, conforme o controle | [chegada dos BUs](chegada-bus-2026.md) |
| Histórico oficial da totalização, evento por evento ([1º turno](https://cdn.tse.jus.br/estatistica/sead/eleicoes/eleicoes2026/historicototalizacao/Historico_Totalizacao_Presidente_BR_1T_2026.zip) e [2º turno](https://cdn.tse.jus.br/estatistica/sead/eleicoes/eleicoes2026/historicototalizacao/Historico_Totalizacao_Presidente_BR_2T_2026.zip)) x BUs | falta | o TSE publicou o arquivo em 03/11, e este projeto ainda não publicou a comparação. Ele é gerado pelo próprio tribunal, portanto uma conferência mostra coerência, não independência | |
| Relatórios oficiais do 1º turno reemitidos depois da eleição | feito em 21/12, sem documento nem script publicado | há relatórios de presidente com emissão até 14/12 (AP) e de cargos estaduais até 18/12. Nos 56 relatórios de presidente por UF, comparecimento e brancos são iguais à soma dos BUs, e os totais do 13 e do 22 aparecem em todos. A causa conhecida de parte das reemissões é decisão judicial sobre deputados; a do AP não foi encontrada | |
| Governador, senador e deputados: soma dos BUs x resultado oficial por seção | falta em parte | aptos, comparecimento e brancos dos seis cargos são iguais ao arquivo oficial por município e zona ([coerência entre cargos](coerencia-cargos-2026.md)). Falta comparar o voto de cada candidato | [reconferência](reconferencia-dezembro-2026.md) |
| Comparecimento do cadastro (perfil do eleitorado) x comparecimento das urnas, por zona | falta | arquivo `perfil_comparecimento_abstencao_2026.zip` do portal de dados abertos | |
| Logs do sistema de totalização e da transmissão (JE-Connect) | depende do TSE | não publicados. Entidade fiscalizadora pode pedir os logs do Transportador, do Receptor de Arquivos de Urna e do banco da totalização **até 12/01/2027** (Res. TSE 23.673/2021, arts. 46 e 48) | [representação](pedidos-lai-tse-2026.md#representação-ao-ministério-público-eleitoral-verificação-e-preservação-das-urnas) |

## 4. Estatística e probabilidade

| Verificação | Estado | Resultado ou próximo passo | Documento |
|---|---|---|---|
| Valores impossíveis no BU (comparecimento acima de aptos e outros) | feito | 0 | [consistência dos BUs](auditoria-consistencia-bu-2026.md) |
| Viradas por seção 1º para 2º turno com modelo de 2022 | feito | dentro do esperado | [viradas entre turnos](viradas-1t-2t-2026.md) |
| Forense estatística (Klimek, dígitos, swing, transferência, dispersão) | feito | nenhum padrão típico de fraude; alguns indicadores são maiores que em 2022 (entre eles, seções com 95% ou mais de comparecimento e de voto no vencedor, 64 contra 31; zonas com desvio concentrado, 48 contra 31), com explicação no documento | [forense estatística](forense-estatistica-2026.md) |
| Tamanho e forma de uma fraude capaz de inverter o resultado | feito | ver o documento | [virada e probabilidades](virada-2026-probabilidades.md) |
| Cenários de inversão do resultado, simulados nos dois sentidos | feito em 19/12 | os cenários que deixariam rastro não têm rastro; um programa adulterado na origem, que reconhecesse o teste, não pode ser descartado com dados públicos | [cenários de inversão](cenarios-inversao-2026.md) |
| Limites de detecção: 2º turno de 2022 x 2026 na mesma seção e poder de cada teste por formato | feito em 21/12 | nenhum teste vê troca igual em todas as seções, nem a espalhada por metade delas nos dois turnos | [limites de detecção](limites-deteccao-2026.md) |
| Base histórica: com que frequência o líder do 1º turno perde o 2º, por tamanho da vantagem | feito | 454 disputas de 1994 a 2024, 116 viradas; margem abaixo de 3 pontos (presidente e governador): 12 de 23; 31 casos internacionais | [virada e probabilidades](virada-2026-probabilidades.md) |
| Pesquisas de véspera x resultado, comparado com o erro histórico | feito | ver o documento | [virada e probabilidades](virada-2026-probabilidades.md) |
| Eleitorado por município x população com 16 anos ou mais (Censo 2022) | feito | 2.866 municípios acima da população de 12 anos ou mais; virada para o 13 menor neles (2,05 x 3,15 pontos) | [virada e probabilidades](virada-2026-probabilidades.md) |
| Eleitores falecidos que votaram | depende do TSE | o cruzamento com óbitos (SIRC) exige dado individual não público; o teste indireto (votos de eleitores sem biometria) não achou favorecimento | [biometria](biometria-1t-2t-2026.md) |

## 5. Verificações que só a sociedade pode fazer

| Verificação | Estado | Como fazer |
|---|---|---|
| **BU impresso de cada seção x arquivo publicado** | feito em amostra pequena; falta em larga escala | 38 de 38 BUs do 1º turno lidos do papel conferem ([fontes externas](confronto-fontes-externas.md)). Para ampliar: fotos dos boletins afixados ou leitura do QR code (aplicativo Boletim na Mão) em muitas seções de várias regiões. É o teste independente mais forte contra fraude na totalização ou na raiz de chaves do TSE |
| Atas das mesas (ocorrências, horários, troca de urna) | falta, sem dados | as atas ficam nos cartórios; pedir cópias das seções listadas como atípicas nos documentos |
| Caderno de votação x lista de quem consta como votante | falta; há só respostas de alguns cartórios de Pernambuco ([documentos oficiais](documentos-oficiais-2026.md#5-pernambuco-liberados-sem-digital-e-sem-assinatura-no-caderno)) | comparar uma amostra; é o teste em papel contra votos criados para quem não compareceu ([cenário 2](cenarios-inversao-2026.md#cenário-2-criar-votos-de-quem-não-compareceu)) |
| Verificação dos sistemas instalados nas urnas depois da eleição, com logs e reimpressão do boletim (Res. TSE 23.673/2021, arts. 51 e 52) | falta; só entidade fiscalizadora pode pedir, **até 07/01/2027** | o cidadão pode provocar o Ministério Público Eleitoral ([texto pronto](pedidos-lai-tse-2026.md#representação-ao-ministério-público-eleitoral-verificação-e-preservação-das-urnas)) |
| Perícia em urnas usadas, com o programa lido por equipamento externo | falta, depende da Justiça Eleitoral | as urnas e mídias ficam lacradas até 12/01/2027 e podem ser deslacradas a partir de 13/01, salvo processo judicial ([checklist](ac-urna-vencida-2026.md#checklist-o-que-precisa-ser-preservado-e-respondido)) |
| Fiscalização das cerimônias de carga e do Teste de Integridade | depende de presença física | partidos e entidades podem acompanhar e registrar |

## 6. Pedidos ao TSE que fechariam lacunas

1. Relatórios do Teste de Autenticidade por urna, com os hashes emitidos. Do Teste de Integridade, as atas completas, os vídeos dos 4 casos sem conclusão e a lista das 648 urnas por turno.
2. Listas de hashes assinadas digitalmente, com as assinaturas das entidades.
3. Publicação de `-hash.dat` e `-mr.ver` de cada seção.
4. Explicação para a lista de revogação da raiz, vencida desde 03/11/2024 ([detalhes](regras-ac-urna-2026.md#a-lista-da-autoridade-raiz-estava-vencida)). Os certificados das raízes foram obtidos em 26/12/2026.
5. Ambiente e passos de compilação para reprodução independente.
6. Logs da transmissão e da totalização.
7. Motivo das 17 recuperações de dados (RED) em que o BU foi assinado por outra urna e das 67 trocas de urna ou de carga sem marca de divergência nos dois turnos.
8. Laudo das liberações com a digital errada no Teste de Integridade e a taxa de erro do leitor.
9. Causa do erro "Problema ao desmontar a MR", conteúdo e hash do `turno2.jez`.
10. Parecer CTTI nº 388, ato que revalidou o uso do certificado vencido e versão 1.0 da norma da AC URNA.
11. Quantas placas-mãe saíram para manutenção desde 2022 e quantos bloqueios foram pedidos.
12. Motivo de o teste público desta eleição ter usado só a UE2022.

Os textos prontos para enviar estão em [pedidos ao TSE](pedidos-lai-tse-2026.md). As pendências com números estão no [veredicto](veredicto-auditoria-2026.md#pendências-para-esclarecimento-do-tse).
