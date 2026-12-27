# Documentação

**Comece por aqui:** [falhas de controle](falhas-de-controle-2026.md) (o que está errado e o prazo de 07/01/2027), [veredicto](veredicto-auditoria-2026.md) (o que foi conferido), [certificado vencido, explicado](certificado-vencido-explicado.md) (sem linguagem técnica), [pedidos e representação](pedidos-lai-tse-2026.md) (textos prontos) e [fontes oficiais](fontes-oficiais/README.md) (as provas).

| Documento | Conteúdo |
|---|---|
| [Metodologia](metodologia.md) | Arquivos da urna, verificações, códigos de ocorrência com severidade e limiares, análises agregadas, índice de confiança e reconciliação de 2026 |
| [Arquitetura](arquitetura.md) | Módulos, scripts, fluxo de uma seção, banco de dados, decisões de projeto e deploy |
| [Dados de 2026](dados-2026.md) | Arquivos Parquet de 2026, forma de coleta, totais oficiais, nulos técnicos e esquemas |
| [Relatório de integridade 2026](relatorio-integridade-2026.md) | Hashes SHA-512 e assinaturas dos arquivos de urna de 2026: cobertura, totais por UF, divergências e como conferir uma seção |
| [Integridade 2022](integridade-2022.md) | Hashes SHA-512 e assinaturas dos arquivos de urna de 2022 (1º e 2º turnos): totais por turno e UF, divergências e lista dos arquivos assinados e ausentes do pacote do TSE |
| [Investigação log x BU 2026](investigacao-log-bu-2026.md) | Seções em que a contagem de votos no log difere do BU: causas, correções do leitor e casos encaminhados ao TSE |
| [Investigação das seções "Recebida"](investigacao-secoes-recebidas-2026.md) | Seções republicadas entre 05 e 07/10/2026 e imagens do BU indisponíveis |
| [Confronto com fontes externas](confronto-fontes-externas.md) | BUs do TSE confrontados com leituras independentes do QR Code dos boletins impressos |
| [Ocorrências para o TSE](relatorio-tse-ocorrencias-2026.md) | Pontos de publicação, de certificação e de log a esclarecer com o TSE |
| [Veredicto da auditoria 2026](veredicto-auditoria-2026.md) | Veredicto dos dois turnos de 2026: 33 verificações, o que não pode ser verificado e 13 pendências para o TSE |
| [RDV x BU x log (2026)](rdv-log-2026.md) | RDV, BU e log eleitor a eleitor nos dois turnos e recontagem nacional do RDV do 2º turno |
| [Certificados do 2º turno](certificados-2turno-2026.md) | Assinaturas de todos os arquivos e cadeia de certificados nas 499.207 seções do 2º turno |
| [Summary in English](summary-en.md) | Resumo da auditoria em inglês: o que confere, as 16 falhas, alegações conferidas e como repetir |
| [Alerta: falhas de controle](falhas-de-controle-2026.md) | Dezesseis falhas com evidência, gravidade e limite, o prazo para agir e o que o TSE diz sobre criptografia pós-quântica |
| [Regras da AC URNA](regras-ac-urna-2026.md) | O que a norma do TSE mandava fazer com o certificado e o que ocorreu, item por item, com a exceção, as datas e os certificados bloqueados |
| [Fontes oficiais](fontes-oficiais/README.md) | Cópias dos documentos do TSE usados como prova, com endereço, data e SHA-256 |
| [O certificado vencido, explicado](certificado-vencido-explicado.md) | Para leigos: para que serve, o que funciona com ele vencido, o que se perde, possibilidades e teste para repetir |
| [Certificado vencido da AC URNA](ac-urna-vencida-2026.md) | Alcance do certificado vencido, emissões após o vencimento, efeito no voto e urnas trituradas |
| [Testes públicos de segurança](testes-publicos-seguranca.md) | O que os editais de 2016 a 2025 excluem, a recomendação não atendida e os modelos de urna que ficaram de fora |
| [Teste de Integridade: relatórios do TCU](teste-integridade-tcu-2026.md) | Leitura dos 54 relatórios: divergências, casos sem explicação, digital errada aceita e horários |
| [Cenários de inversão](cenarios-inversao-2026.md) | O 22 pode ter ganhado? Simulações de troca e de criação de votos, nos dois sentidos, com o que foi descartado e o que não dá para descartar |
| [Documentos oficiais](documentos-oficiais-2026.md) | O que contratos, relatórios e respostas de órgãos públicos mostram sobre os controles |
| [Resposta ao TSE sobre o certificado](resposta-tse-certificado-2026.md) | O que o TSE publicou, ponto a ponto, e o que ainda não respondeu |
| [Limites de detecção](limites-deteccao-2026.md) | Quais formatos de alteração os testes estatísticos enxergam, a partir de quantos votos, e quais nenhum enxerga |
| [Reconferência de dezembro](reconferencia-dezembro-2026.md) | Os arquivos mudaram? O projeto leu errado? Recontagem com segundo leitor, totais e pacotes comparados de novo |
| [Pedidos ao TSE (LAI)](pedidos-lai-tse-2026.md) | Textos prontos de acesso à informação e de representação ao Ministério Público Eleitoral, com prazo em 07/01/2027 |
| [Consistência dos BUs (2026)](auditoria-consistencia-bu-2026.md) | Valores impossíveis, somas, repetições e horários nos BUs dos dois turnos |
| [Verificações externas do 2º turno](verificacoes-externas-2turno-2026.md) | Teste de integridade, hashes, BU impresso, código-fonte e linha do tempo da totalização |
| [Roteiro do 2º turno](roteiro-2turno-2026.md) | Roteiro de coleta do 2º turno de 2026, que repete a do 1º turno |
| [Prorrogação da votação](prorrogacao-votacao-2turno-2026.md) | Fontes primárias sobre a prorrogação até 19h no 2º turno |
| [Encerramento tardio](encerramento-tardio-2turno-2026.md) | Seções encerradas depois das 17h, votos depois das 17h e cenários de impacto na margem |
| [Viradas entre turnos](viradas-1t-2t-2026.md) | Viradas de liderança por seção em 2026 contra o modelo de 2022 |
| [Virada de 2026 e probabilidades](virada-2026-probabilidades.md) | Aritmética da virada, base histórica de 2º turnos, pesquisas, transferências, simulação de fraude e eleitorado x população |
| [Chegada dos BUs](chegada-bus-2026.md) | Ordem e horário de chegada dos BUs à totalização e o voto de cada seção |
| [Pacote nacional: imagem do BU e logs](pacote-nacional-imgbu-logs-2026.md) | Imagem do BU x BU e log eleitor a eleitor x BU em todas as seções dos dois turnos |
| [Zerésima](zeresima-2026.md) | Zerésima de cada urna nos dois turnos: presença, horário e ordem em relação ao primeiro voto |
| [Coerência entre cargos](coerencia-cargos-2026.md) | Todos os cargos de cada BU do 1º turno, Presidente x Governador no 2º turno e voto dividido, com 2022 de controle |
| [Seções tardias do PR](pr-secoes-tardias-1t-2026.md) | Por que as últimas seções do 1º turno aparecem recebidas em 07/10 |
| [Republicação do pacote do MA](ma-republicacao-2026.md) | O que mudou no zip do MA 1º turno republicado em 03/11 |
| [Encerramento x voto](encerramento-minuto-t2-2026.md) | Conferência da alegação de que urnas encerradas depois das 17:01 desviaram votos |
| [Acervo dos BUs assinados de 2026](acervo-bu-2026.md) | Cópia datada de todos os BUs dos dois turnos, com o hash e a assinatura de cada um, para provar o que o TSE publicou |
| [Mapa de verificações](mapa-verificacoes-2026.md) | O que foi feito, o que falta e o que depende do TSE |
| [Ordem de envio](ordem-de-envio-viradas-2022-2026.md) | Ordem de chegada das seções e a "virada" da curva acumulada em 2022 e 2026 |
| [Forense estatística](forense-estatistica-2026.md) | Impressão digital eleitoral, dígitos, swing, transferência, dispersão e comparecimento, com 2022 de controle |
| [Efeito da urna](efeito-urna-2026.md) | Modelo, troca, recarga, reserva e contingência de urna e o voto |
| [Biometria 1º x 2º turno](biometria-1t-2t-2026.md) | Habilitação por biometria no BU e no log e teste de votos inseridos sem digital |
| [GEDAI do 2º turno](gedai-2turno-2026.md) | Logs de preparação GEDAI-UE e códigos de carga x BUs |
| [Liberação manual sem mesário identificado](liberacao-manual-nacional-2026.md) | Amostra de 5.000 seções por turno: quantas liberações o log não atribui a ninguém, e a relação com o voto |
| [Inventário dos dados abertos de 2026](inventario-dados-abertos-2026.md) | Lista datada dos 946 arquivos do TSE, para mostrar no futuro o que saiu do ar ou mudou |
| [Dados abertos x BU](confronto-dados-abertos-2026.md) | Produtos do portal de dados abertos e correspondências urna x seção confrontados com os BUs |
| [Cadeia de confiança 2026](cadeia-de-confianca-2026.md) | Software, assinaturas e limites: o que é verificável, o que não é com dados públicos e o que é impossível sem código-fonte e compilação reproduzível |
| [Hash do software da urna](hash-software-urna-2026.md) | O que os arquivos públicos permitem verificar sobre o software e as listas oficiais de hashes |
| [JWS da totalização](jws-totalizacao-2026.md) | Assinatura dos resultados divulgados e confronto com a soma dos BUs |
| [Banco ClickHouse](banco-clickhouse.md) | Banco das versões coletadas de 2026, com 2022 ao lado (desativado; registro e scripts) |
| [Perguntas frequentes](faq.md) | O que o projeto prova e não prova, como reproduzir, BU x RDV, nulos técnicos e cobertura |

Documentos na raiz do repositório:

- [README](../README.md): visão geral, instalação e uso.
- [CONTRIBUTING](../CONTRIBUTING.md): ambiente de desenvolvimento, fluxo de trabalho e padrões.
- [CHANGELOG](../CHANGELOG.md): histórico de versões.
- [SECURITY](../SECURITY.md): como reportar vulnerabilidades.
- [CODE_OF_CONDUCT](../CODE_OF_CONDUCT.md): código de conduta.
- [CITATION.cff](../CITATION.cff): como citar o projeto.

As especificações ASN.1 oficiais dos arquivos da urna estão em [`spec/`](../spec): `v1` para 2022 e `v2` para 2024 em diante.
