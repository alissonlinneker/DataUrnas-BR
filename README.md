<p align="center">
  <img src="docs/assets/banner.png" alt="DataUrnas-BR: auditoria independente dos arquivos públicos da urna eletrônica. Quadro com as 16 falhas de controle da eleição de 2026 (3 críticas, 10 altas e 3 médias), 998.414 boletins lidos, 0 divergências na recontagem do RDV, 199.942 boletins com certificado vencido e prazo de 07/01/2027 para pedir a verificação das urnas. Nenhum voto alterado foi encontrado" width="100%">
</p>

<p align="center">
  <a href="https://github.com/alissonlinneker/DataUrnas-BR/actions/workflows/ci.yml"><img src="https://github.com/alissonlinneker/DataUrnas-BR/actions/workflows/ci.yml/badge.svg?branch=main" alt="CI"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/licen%C3%A7a-MIT-0B3A5B.svg" alt="Licença MIT"></a>
  <a href="https://www.python.org/"><img src="https://img.shields.io/badge/python-3.11%20%7C%203.12-0072B2.svg" alt="Python 3.11 e 3.12"></a>
  <a href="https://huggingface.co/spaces/alissonlinneker/dataurnas-br"><img src="https://img.shields.io/badge/demo-Hugging%20Face%20Spaces-E69F00.svg" alt="Demo no Hugging Face Spaces"></a>
</p>

# DataUrnas-BR

**English:** [audit summary, 16 control failures and how to verify](docs/summary-en.md)

Auditoria independente e reprodutível dos **arquivos públicos da urna eletrônica brasileira** publicados pelo Tribunal Superior Eleitoral (TSE).

O projeto baixa os arquivos que cada urna gera ao fim da votação, decodifica o Boletim de Urna (BU), o log e o arquivo de assinatura digital, refaz a totalização a partir dos dados brutos e aplica verificações de consistência lógica, comportamento operacional, padrões estatísticos e, opcionalmente, de integridade criptográfica. Em 2026 o Registro Digital do Voto (RDV) também é decodificado e recontado em todas as seções dos dois turnos; a imagem do BU também é lida e comparada com o BU. Tudo é feito com dados abertos, código aberto e resultados versionados, para que qualquer pessoa possa repetir o processo e chegar aos mesmos números.

> [!CAUTION]
> ## Alerta grave: falhas de controle na eleição de 2026
>
> ### Prazo para agir: 07/01/2027
> É o último dia para as entidades fiscalizadoras, entre elas o Ministério Público, partidos e OAB, pedirem a verificação das urnas (Res. TSE 23.673/2021, art. 51). Os lacres são obrigatórios até 12/01/2027 e podem ser removidos a partir de 13/01.
>
> **Até 12/01/2027**, essas entidades também podem pedir cópias, com cadeia de custódia, dos logs do GEDAI, da recepção dos arquivos de urna e do banco da totalização (arts. 46 e 48). O público não tem acesso a eles.
>
> **[Envie a representação ao Ministério Público Eleitoral (texto pronto)](docs/pedidos-lai-tse-2026.md#representação-ao-ministério-público-eleitoral-verificação-e-preservação-das-urnas)** · [Checklist do que preservar e publicar](docs/ac-urna-vencida-2026.md#checklist-o-que-precisa-ser-preservado-e-respondido) · [Pedidos de informação ao TSE](docs/pedidos-lai-tse-2026.md)
>
> ### O que está provado e o que não está
> **Provado:** uma adulteração feita na origem, dentro do software da urna, **não seria percebida por quem só tem os dados públicos**, e há controles que falharam ou não foram explicados.
>
> **Não provado:** que alguém tenha usado essas falhas. **Nenhum voto, boletim ou soma alterados foi encontrado.** Quem citar este alerta deve citar as duas frases.
>
> **O que os testes não enxergam:** uma troca pequena e igual em todas as urnas, uma troca espalhada por metade das seções nos dois turnos, ou uma feita só em São Paulo ou só no Sudeste nos dois turnos. São [limites do método](docs/limites-deteccao-2026.md), não indícios de que ocorreram.
>
> ### As 16 falhas
>
> **Novas em 26/12/2026, com documentos do próprio TSE:** o tribunal afirma que usar o certificado vencido foi "decisão técnica deliberada". A norma dele permite isso por uma exceção que não existe na norma irmã, de 2016. **Em 27/12: pela numeração do sistema do próprio TSE, o parecer que aprovou esse texto foi criado [de 40 a 47 dias depois do vencimento](docs/regras-ac-urna-2026.md#o-parecer-foi-criado-depois-do-vencimento).** E a lista de urnas bloqueadas tem três itens, diante de 1.412 reparos de placa-mãe. **[Regra por regra](docs/regras-ac-urna-2026.md)** · **[Documentos guardados](docs/fontes-oficiais/README.md)**
>
> | Gravidade | Falha | Dimensão |
> |---|---|---|
> | 🔴 **Crítica** | 1. **[Não dá para provar qual software rodou em cada urna](docs/falhas-de-controle-2026.md#1-os-dados-públicos-não-permitem-provar-qual-software-rodou-crítica)** só com os dados públicos. **Novo:** em 6 seções, a urna recusou a assinatura do próprio programa de votação; em 5, a mesma urna foi só religada e recebeu os votos ([seção por seção](docs/hash-software-urna-2026.md#recusas-de-programa-em-todo-o-país)) | 998.414 boletins (100%) |
> | 🔴 **Crítica** | 2. **[Não existe recontagem do voto fora do software da urna](docs/falhas-de-controle-2026.md#2-não-existe-recontagem-independente-do-voto-crítica)** | 998.414 boletins (100%) |
> | 🔴 **Crítica** | 5. **[Geração de chaves e compilação excluídas dos testes públicos](docs/testes-publicos-seguranca.md)** nos seis editais de 2016 a 2025. A comissão de 2019 pediu para incluir as chaves; o relatório de 2021 registra: "O TSE não atendeu esta recomendação" | 998.414 boletins (100%) |
> | 🟠 **Alta** | 3. **[Certificado de autoridade vencido em 18/07/2026 e usado nos dois turnos](docs/ac-urna-vencida-2026.md)**. No 2º turno, todas as urnas dessa autoridade foram [preparadas ao menos 59 dias depois do vencimento](docs/ac-urna-vencida-2026.md#o-uso-poderia-ter-sido-barrado). O TSE tinha a data e o plano de uso [quase dois anos antes](docs/ac-urna-vencida-2026.md#o-tse-sabia-foi-de-propósito). O TSE afirma que "revalidou o uso do certificado, sem alterar sua data", e que isso não compromete os resultados; o ato não é público. A lista que diria se essa autoridade foi bloqueada [estava vencida desde 03/11/2024](docs/regras-ac-urna-2026.md#a-lista-da-autoridade-raiz-estava-vencida). **[Explicação para leigos](docs/certificado-vencido-explicado.md)** · **[Resposta ponto a ponto](docs/resposta-tse-certificado-2026.md)** | 199.942 boletins (20%); 98 pela regra mais branda de validação |
> | 🟠 **Alta** | 16. **[NOVA: a lista de urnas bloqueadas quase não tem itens](docs/falhas-de-controle-2026.md#16-a-lista-de-urnas-bloqueadas-quase-não-tem-itens-alta)**. A norma do TSE prevê bloquear o certificado quando a placa-mãe sai para manutenção. Não sabemos quantos reparos exigiam bloqueio | 1.412 reparos de placa-mãe em UE2013 e UE2015, de 2022 a outubro de 2024; 3 certificados bloqueados |
> | 🟠 **Alta** | 14. **[NOVA: o teste público desta eleição usou um só modelo de urna](docs/falhas-de-controle-2026.md#14-o-teste-público-desta-eleição-usou-um-só-modelo-de-urna-alta)**. As UE2013 e UE2015, que dependem do certificado vencido, ficaram fora do teste de 2023 e do de 2025 | 124.442 urnas em uso (22%), segundo o TSE; esses dois modelos fizeram 199.942 boletins |
> | 🟠 **Alta** | 15. **[NOVA: a mídia que ativou o 2º turno deu erro em quase todas as urnas](docs/falhas-de-controle-2026.md#15-a-mídia-que-ativou-o-2º-turno-não-tem-hash-público-e-deu-erro-em-quase-todas-as-urnas-alta)** e não tem hash público. Em 212 seções, todas com UE2013 ou UE2015, o programa de votação falhou ao abrir; abriu depois, e a votação ocorreu. Não localizamos explicação do TSE | 497.702 das 499.178 seções com log no 2º turno; uma no 1º. Em 1.120 logs sorteados no país, o erro veio em 3.575 das 3.576 leituras da mídia. Em 3 seções, a urna recusou a mídia e pediu outra; a mesma mídia foi aceita minutos depois |
> | 🟠 **Alta** | 4. **[Sem registro público do que essa autoridade emitiu](docs/falhas-de-controle-2026.md#4-sem-registro-público-do-que-a-autoridade-emitiu-alta)** | 54 certificados com data posterior ao vencimento; 892 números de série sem registro, o que pode ser rotina |
> | 🟠 **Alta** | 6. **[Voto liberado sem que o log identifique o mesário](docs/falhas-de-controle-2026.md#6-voto-liberado-sem-mesário-identificado-no-log-alta)**. Isso não prova voto falso: pode ser outro dedo do mesário, leitura ruim ou digital de outra pessoa, e o log não diz | 4 em cada 10 liberações manuais no 1º turno e 3 em cada 10 no 2º: cerca de 3,3 e 2,8 milhões, [estimadas por amostra de 5.000 seções por turno](docs/liberacao-manual-nacional-2026.md) |
> | 🟠 **Alta** | 12. **[Liberados sem digital que não assinaram o caderno](docs/documentos-oficiais-2026.md#5-pernambuco-liberados-sem-digital-e-sem-assinatura-no-caderno)**, segundo cartórios de Pernambuco, que atribuem a erro dos mesários | Poucas seções examinadas, com ressalva sobre o turno em duas delas; dimensão no país desconhecida |
> | 🟠 **Alta** | 11. **[Biometria aceitou a digital errada no teste oficial](docs/teste-integridade-tcu-2026.md#a-digital-errada-liberou-o-voto)**: a digital do operador valeu como a do eleitor | Casos em SC, MA, DF e CE; frequência na eleição desconhecida |
> | 🟠 **Alta** | 7. **[Teste de integridade com divergências sem explicação](docs/teste-integridade-tcu-2026.md)** e arquivos vedados ao público | Ao menos 120 urnas com divergência, quase todas por erro de digitação; 4 sem conclusão. O prazo do relatório consolidado do TSE vai até 23/01/2027 |
> | 🟠 **Alta** | 8. **[Urnas antigas trituradas sem lista pública de números de série](docs/ac-urna-vencida-2026.md#as-urnas-destruídas)** | Modelos 2010 e 2011, segundo a Justiça Eleitoral; as de 2026 seguem lacradas |
> | 🔵 **Média** | 9. **[Hashes oficiais do software sem assinatura digital e com lacunas](docs/hash-software-urna-2026.md)** | Todas as listas que obtivemos |
> | 🔵 **Média** | 13. **[Sistemas adaptados na noite do 2º turno, sem registro público do que mudou](docs/documentos-oficiais-2026.md#2-sistemas-adaptados-na-noite-do-2º-turno-sem-registro-público-do-que-mudou)** | Declaração do TSE sobre a noite de 25/10; a soma refeita é igual à oficial |
> | 🔵 **Média** | 10. **[Pacotes de resultados trocados sem aviso](docs/reconferencia-dezembro-2026.md)** | 22/10 e 03/11; nenhum voto mudou |
>
> **Um alerta grave partiu do próprio TSE.** Os 12 cofres digitais que guardam as chaves da autoridade que certifica as urnas ficaram 13 meses sem suporte, de 28/12/2024 a 26/01/2026. O tribunal já tinha registrado, por escrito, o risco de "consequências catastróficas" se elas se perdessem. Não há sinal de perda ou uso indevido. **[Ver os documentos oficiais](docs/documentos-oficiais-2026.md)**
>
> **O certificado vencido foi de propósito?** Foi "uma decisão técnica deliberada do Tribunal", diz a [checagem oficial](docs/fontes-oficiais/comunicados/fato-ou-boato-certificado-2026.html). A norma manda gerar novas chaves três meses antes do vencimento e permite, por exceção, usar o certificado vencido. O parecer que aprovou esse texto [foi criado com o certificado já vencido](docs/regras-ac-urna-2026.md#o-parecer-foi-criado-depois-do-vencimento), e antes dele a autoridade vencida já tinha emitido ao menos 18 certificados. Não sabemos se a versão anterior da norma já trazia a exceção. Deliberado não quer dizer fraudulento: não há indício de intenção de alterar votos. **[O que se sabe](docs/ac-urna-vencida-2026.md#o-tse-sabia-foi-de-propósito)**
>
> A gravidade é avaliação deste projeto. A lista tinha 10 itens até 22/12/2026, quando três que estavam reunidos com outros passaram a ser contados em separado. Em 26/12/2026 entraram mais três: o do teste público, que estava resumido em outro item, o da mídia do 2º turno e o dos certificados bloqueados.
>
> **[Ler as 16 falhas, com evidência e limites](docs/falhas-de-controle-2026.md)** · **[O resultado poderia ter sido outro? Veja as simulações](docs/cenarios-inversao-2026.md)**
>
> Auditoria independente de dados públicos, não orientação jurídica.

> **[Abrir o painel online](https://huggingface.co/spaces/alissonlinneker/dataurnas-br)**, sem instalação.

**Por onde começar**

- **Jornalista:** [veredicto](docs/veredicto-auditoria-2026.md), [certificado vencido, explicado](docs/certificado-vencido-explicado.md) e [perguntas frequentes](docs/faq.md).
- **Advogado ou entidade fiscalizadora:** [falhas com prova e limites](docs/falhas-de-controle-2026.md), [prazos e checklist](docs/ac-urna-vencida-2026.md#checklist-o-que-precisa-ser-preservado-e-respondido) e [documentos oficiais guardados](docs/fontes-oficiais/README.md).
- **Desenvolvedor:** [instalação](#instalação), [arquitetura](docs/arquitetura.md) e [como contribuir](CONTRIBUTING.md).

**O que foi conferido e bate:** a soma dos 998.414 boletins é igual ao resultado oficial, e a recontagem do RDV nos dois turnos não achou divergência.

---

## O certificado vencido, explicado

<p align="center">
  <img src="docs/assets/2026-certificado-vencido.svg" alt="Infográfico do certificado vencido: a autoridade AC URNA, do próprio TSE, venceu em 18/07/2026 e foi usada nos dois turnos. Compilar, votar, conferir a assinatura e somar continuam funcionando. Perde-se a garantia do prazo de uso da chave, e 54 certificados foram emitidos com a autoridade já vencida. Alcance de 199.942 boletins, um em cada cinco. Nenhum voto alterado foi encontrado" width="100%">
</p>

| Pergunta | Resposta |
|---|---|
| Para que ele serve? | Para mostrar que a assinatura do boletim é mesmo de uma urna da Justiça Eleitoral. É a autoridade que "reconhece a firma" das urnas. Na UE2015, segundo documento do TSE de 2021, ela também está acima das chaves que conferem o programa de partida e o sistema ([detalhes](docs/ac-urna-vencida-2026.md#o-certificado-vencido-e-o-software-da-urna)); o documento não diz se a validade é conferida |
| O programa compilaria com ele vencido? | Sim. Compilador não confere certificado; testamos, com 0 avisos. Mas a compilação e a geração de chaves ficaram [fora dos testes públicos de 2016 a 2025](docs/testes-publicos-seguranca.md) |
| A urna funcionaria? A contagem poderia acontecer? | Sim, e aconteceu. Contar votos não depende do certificado. A soma refeita por este projeto é igual à oficial |
| Alguma coisa deveria ter acusado? | **Sim.** Com a data do 2º turno, um programa livre responde `certificate has expired`. A emissão, a carga e a recepção eram os pontos para barrar, e 54 certificados foram emitidos já com a autoridade vencida. O programa de conferência que o TSE oferece ao público [não olha a data](docs/resposta-tse-certificado-2026.md#o-programa-de-conferência-do-tse-traz-o-certificado-já-vencido) |
| O que se perde? | A garantia do prazo. A norma do TSE aceita, na prática, assinaturas feitas durante a validade e, por exceção, o certificado vencido ([item 6.3.2](docs/regras-ac-urna-2026.md#a-exceção)). Sem a exceção, 98 boletins não passam. O TSE não informou se os sistemas conferem a data |
| Sabiam? Foi escondido? | O TSE diz que foi "uma decisão técnica deliberada", "divulgada antes do pleito". [Não localizamos essa divulgação](docs/regras-ac-urna-2026.md#divulgada-antes-do-pleito), e o ato, com data e autor, não é público. Que alguém tenha escondido **não está provado** |
| Prova fraude? | **Não.** Prova falha de controle |

**[Leia a explicação completa, etapa por etapa, com as possibilidades e o teste que qualquer pessoa pode repetir](docs/certificado-vencido-explicado.md)**

---

## Sumário

- [O certificado vencido, explicado](#o-certificado-vencido-explicado)
- [Destaques](#destaques)
- [Veredicto da auditoria 2026](#veredicto-da-auditoria-2026)
- [Eleições 2026: Presidente, 1º e 2º turnos](#eleições-2026-presidente-1º-e-2º-turnos)
- [Eleições 2022: cobertura da auditoria](#eleições-2022-cobertura-da-auditoria)
- [Arquitetura](#arquitetura)
- [Pipeline](#pipeline)
- [Metodologia](#metodologia)
- [Códigos de inconsistência](#códigos-de-inconsistência)
- [Painel interativo](#painel-interativo)
- [Instalação](#instalação)
- [Uso](#uso)
- [Deploy](#deploy)
- [Estrutura do projeto](#estrutura-do-projeto)
- [Documentação](#documentação)
- [Fontes de dados e legislação](#fontes-de-dados-e-legislação)
- [Limitações](#limitações)
- [Status do projeto e roadmap](#status-do-projeto-e-roadmap)
- [Como citar](#como-citar)
- [Contribuindo](#contribuindo)
- [Licença](#licença)

---

## Destaques

**Confira você mesmo, sem depender deste projeto:**

| O que conferir | Como |
|---|---|
| A soma dos boletins é igual ao resultado oficial | `python scripts/ele2026/reconcile.py` e `python scripts/ele2026/reconcile.py --turno 2`, com os dados deste repositório |
| Os 998.414 boletins, recontados por um segundo leitor escrito do zero | `bash scripts/ele2026/recontagem_independente/run.sh saida`, em Linux ([detalhes](docs/reconferencia-dezembro-2026.md)) |
| O boletim impresso da sua seção, pelos QR Codes, nos dois turnos | [Passo a passo](docs/confronto-fontes-externas.md#como-verificar-a-sua-seção). É a conferência que mais falta: só 38 boletins de papel foram comparados até agora, todos do 1º turno |
| O certificado vencido, a cadeia até a raiz e as listas de bloqueio | `python scripts/ele2026/conferir_regras_ac.py --sem-t2` |

**Falhas de registro que não mudaram nenhum voto, mas pedem explicação do TSE:**

- 372 seções mudaram na lista de urnas esperadas publicada em 25/10 (urna, carga ou seção nova), e todas saíram marcadas como "não alterada" ([dados abertos](docs/confronto-dados-abertos-2026.md)).
- Em 16.574 seções do 2º turno, o horário de recebimento publicado é posterior à totalização completa do município ([verificações externas](docs/verificacoes-externas-2turno-2026.md)).
- Em 78 seções de Mato Grosso, no 1º turno, o relógio da urna estava cerca de 1 hora adiantado, e 3 votos foram dados antes das 8h ([horários](docs/auditoria-consistencia-bu-2026.md#8-horários)).
- Em BA 39934/0183/0175, o log publicado começa com o da urna de outra seção, e faltam cerca de 136 votos no registro. O boletim e o RDV conferem entre si ([caso](docs/investigacao-log-bu-2026.md)).
- Em 2022, 54 das 58 seções de Lisboa estão sem RDV, log e imagem do boletim no pacote do 1º turno ([integridade de 2022](docs/integridade-2022.md)).

**Resultados da auditoria:**

- **2022 completo:** 941.987 seções dos dois turnos da eleição presidencial, em todas as 27 UFs, decodificadas e auditadas. Ficam fora 2.031 seções do exterior e 33 do Brasil, conferidas à parte na [integridade](docs/integridade-2022.md).
- **2026 completo, nos dois turnos:** resultado oficial agregado (Brasil, 27 UFs, exterior e 5.757 municípios) e os Boletins de Urna de todas as 499.207 seções instaladas em cada turno. A soma dos BUs reproduz exatamente o resultado oficial: no 1º turno em todas as 28 UFs (27 mais o exterior) e nos 5.757 municípios; no 2º turno, voto a voto no total do Brasil (13: 64.256.232; 22: 59.826.041).
- **[Veredicto da auditoria 2026](#veredicto-da-auditoria-2026):** 33 verificações nos dois turnos, sem nenhuma evidência de manipulação, de contagem errada ou de dado impossível nos arquivos públicos. O limite real também está descrito: o software que rodou em cada urna não é verificável com dados públicos.
- **[Regras da AC URNA](docs/regras-ac-urna-2026.md):** o que o TSE escreveu e o que ocorreu, item por item, com as [cópias dos documentos oficiais](docs/fontes-oficiais/README.md).
- **[Falhas de controle](docs/falhas-de-controle-2026.md):** 16 falhas, 3 delas críticas na avaliação deste projeto, com a evidência, os limites e o que cada uma não prova.
- **[O resultado poderia ter sido outro?](docs/cenarios-inversao-2026.md)** Simulações de troca e de criação de votos, nos dois sentidos, com o que os dados descartam e o que não conseguem descartar.
- **[Reconferência de dezembro](docs/reconferencia-dezembro-2026.md):** os 998.414 BUs foram recontados com um segundo leitor, escrito do zero, e os 23.144 arquivos de totais foram baixados de novo. Nenhum voto diferente.
- **RDV recontado em todas as seções dos dois turnos:** no 1º turno, 749.119.391 registros de voto em 499.206 seções, iguais ao BU em todos os cargos; no 2º turno, 499.205 seções com voto no RDV, iguais ao BU (nas outras 2, do exterior, o RDV existe e está vazio, como o BU), e a soma nacional do RDV é exatamente o resultado oficial. Nenhuma divergência. Detalhes na [recontagem do 1º turno](#recontagem-voto-a-voto-pelo-rdv-2026) e na [do 2º turno](#integridade-e-recontagem-do-2º-turno).
- **Integridade dos arquivos de 2026 concluída nos dois turnos:** no 1º turno, 1.497.620 SHA-512 de BU, RDV e log conferem com o valor assinado pela urna; no 2º turno, 5.487.289 assinaturas de hardware de todos os arquivos listados no `.vsc` são válidas. Nenhum hash divergente e nenhuma assinatura inválida. Detalhes no [resultado do 1º turno](#integridade-dos-arquivos-resultado), no [relatório de integridade](docs/relatorio-integridade-2026.md) e nos [certificados do 2º turno](docs/certificados-2turno-2026.md).
- **Resultados assinados pelo TSE conferidos:** as 11.572 assinaturas JWS dos resultados divulgados nos dois turnos (Brasil, 28 UFs e 5.757 municípios) são válidas e iguais à soma dos BUs ([JWS](docs/jws-totalizacao-2026.md)).
- **Auditoria de BU e log de 2026:** nenhuma ocorrência do grupo 1 (indício direto de adulteração) nas 499.207 seções do 1º turno; nenhum valor impossível em 998.414 BUs dos dois turnos; certificados coerentes em todas as seções, salvo 17 em que a urna que assinou não é a da carga.
- **Totalização paralela:** os votos são somados a partir dos BUs e reconciliados com os totais oficiais, UF por UF.
- **Verificação criptográfica:** hashes SHA-512 de cada arquivo conferidos contra o arquivo de assinatura da urna. Feita em todas as seções de 2026 e de 2022 (1º e 2º turnos), com verificação da assinatura de cada urna: nenhum hash divergente e nenhuma assinatura inválida nas duas eleições.
- **Dados distribuídos em Parquet (ZSTD):** os 181 GB de arquivos brutos de 2022 viram cerca de 183 MB, prontos para consulta com DuckDB.
- **Painel web** em Streamlit, com filtros por turno, região, UF, município, modelo de urna, severidade e grupo de leitura das inconsistências.

---

## Veredicto da auditoria 2026

<p align="center">
  <img src="docs/assets/2026-veredicto.svg" alt="Resumo do veredicto da auditoria de 2026: 33 verificações nos dois turnos, nenhuma evidência de manipulação, de contagem errada ou de dado impossível; RDV recontado em 499.206 seções no 1º turno e 499.205 no 2º, sem divergência; 11.572 assinaturas JWS dos resultados válidas; margem oficial do 2º turno de 4.430.191 votos" width="100%">
</p>

> **Não foi encontrada nenhuma evidência de manipulação, de contagem errada de votos ou de dado impossível nos arquivos públicos, em nenhum dos dois turnos de 2026.**

O resultado divulgado é exatamente a soma dos boletins assinados pelas urnas. O Registro Digital do Voto (RDV), recontado em todas as seções dos dois turnos, dá exatamente os mesmos números. Os boletins são coerentes por dentro e com o log de cada eleitor, e nenhum padrão estatístico indicou fraude; os poucos indicadores maiores que os de 2022 estão explicados no estudo forense.

Isso não prova que o software da urna é honesto. Os arquivos públicos não permitem ligar o programa que rodou em cada urna à lista de hashes lacrada: o `.vsc` assina só os arquivos de resultado, e o log registra o nome de cada pacote verificado e "SUCESSO", nunca o hash. Essa ligação só é feita por amostragem, em cerimônias cujos relatórios não localizamos publicados. Uma alteração aplicada igualmente a todas as urnas também não aparece em testes que comparam grupos de urnas; a proteção contra ela é o Teste de Integridade: o TSE mantém [página com relatórios dos dois turnos](https://www.tse.jus.br/eleicoes/eleicoes-2026-content/testes-de-integridade-relatorios-referentes-aos-1o-e-2o-turnos), [lidos por este projeto em 19/12/2026](docs/teste-integridade-tcu-2026.md): ao menos 82 urnas com divergência no 1º turno e 38 no 2º, quase todas atribuídas a erro de digitação, e 4 sem explicação concluída. A próxima verificação independente ao alcance de qualquer pessoa é o **confronto dos BUs do TSE com os boletins impressos** afixados nas seções, lidos pelo QR Code: no 1º turno, 38 de 38 conferiram ([confronto com fontes externas](docs/confronto-fontes-externas.md)); no 2º turno, a Totalização Paralela do CMInd tinha 59 BUs às 22h30 de 25/10, ainda não conferidos por este projeto ([verificações externas](docs/verificacoes-externas-2turno-2026.md), seção 3).

Foram encontrados pontos de transparência e de registro que pedem esclarecimento do TSE (13 pendências, listadas no veredicto). Em nenhum deles encontramos efeito sobre a contagem. Já as [falhas de controle](docs/falhas-de-controle-2026.md) tratam de outra questão: o que aconteceria sem ser percebido.

| # | Verificação | Escopo | Resultado | Documento |
|---|---|---|---|---|
| 1 | Coleta versionada dos arquivos, com reconferência por ETag/MD5 | 499.207 seções do 2º turno, 8 voltas completas (25 a 27/10) | 0 arquivos alterados ou removidos; nenhum BU com segunda versão | [Verificações externas](docs/verificacoes-externas-2turno-2026.md) |
| 2 | Assinatura de todos os arquivos de cada seção e cadeia de certificados | 499.207 seções, 5.487.289 assinaturas | 0 inválidas; SHA-512 do BU confere em todas. Em 99.957 seções, a autoridade emissora estava vencida | [Certificados do 2º turno](docs/certificados-2turno-2026.md) |
| 3 | Soma dos BUs x resultado oficial | Brasil, UFs e 5.757 municípios, dois turnos | Igual voto a voto | [Consistência dos BUs](docs/auditoria-consistencia-bu-2026.md) |
| 4 | Totais divulgados ao longo da noite | 15.682 versões coletadas | Nunca diminuíram; sempre fecharam | [Verificações externas](docs/verificacoes-externas-2turno-2026.md) |
| 5 | Valores impossíveis no BU | 998.414 BUs | 0 impossíveis | [Consistência dos BUs](docs/auditoria-consistencia-bu-2026.md) |
| 6 | Recontagem voto a voto pelo RDV x BU | 499.206 seções no 1º turno e 499.205 no 2º | 0 divergências; soma do RDV do 2º turno igual ao oficial | [RDV x BU x log](docs/rdv-log-2026.md) |
| 7 | Log eleitor a eleitor x BU | 2.997 seções, dois turnos | Votos no log = comparecimento em todas; 0 votos fora do horário | [RDV x BU x log](docs/rdv-log-2026.md) |
| 8 | Encerramento tardio (prorrogação até 19h) e impacto na margem | 497.897 seções; logs de 21.317 | 5.129 votos depois das 17h nas tardias e 34.747 no total (todos os logs, com o exterior); retirando todos do 13, a margem fica em 4.395.444 | [Encerramento tardio](docs/encerramento-tardio-2turno-2026.md) |
| 9 | BUs emitidos mais de 1 h depois do encerramento | 368 seções e 368 controles | 0 votos depois do encerramento, 0 reabertura | [Consistência dos BUs](docs/auditoria-consistencia-bu-2026.md) |
| 10 | Viradas por seção do 1º para o 2º turno, com modelo de 2022 | 497.897 seções | 31.341 viradas para o 13 contra 32.604 previstas pelo modelo (4% a menos) | [Viradas](docs/viradas-1t-2t-2026.md) |
| 11 | Estatística forense com 2022 de controle | todas as seções, 2022 e 2026 | Nenhum padrão típico de fraude; alguns indicadores são maiores que em 2022 (entre eles, seções com 95% ou mais de comparecimento e de voto no vencedor, 64 contra 31; zonas com desvio concentrado, 48 contra 31), com explicação no documento | [Forense estatística](docs/forense-estatistica-2026.md) |
| 12 | Efeito do modelo de urna, troca, recarga, reserva e contingência | 499 mil seções | Nenhum efeito capaz de inverter o resultado; urna antiga e nova no mesmo local só em 123 locais, quase todos em SP | [Efeito da urna](docs/efeito-urna-2026.md) |
| 13 | Biometria 1º x 2º turno e votos sem digital | 497.895 seções; logs de 2.997 | Variações de décimos de ponto; a variação entre os turnos não tem relação com o voto | [Biometria](docs/biometria-1t-2t-2026.md) |
| 14 | Cargas das urnas x logs de preparação GEDAI | 499.178 BUs de urna | 99,83% conferem em todos os campos; 862 sem log | [GEDAI](docs/gedai-2turno-2026.md) |
| 15 | Linha do tempo: emissão, recebimento e totalização | 388.431 seções de 3.999 municípios, uma a uma; 11.932 versões de totais, por contagem | Nenhum BU emitido depois de o município ter sido todo totalizado. Seção a seção, 7 BUs do 2º turno e 48 do 1º têm hora de emissão posterior à própria totalização, por relógio adiantado da urna na maioria dos casos (45 são de MT) | [Verificações externas](docs/verificacoes-externas-2turno-2026.md) |
| 16 | Dados abertos do TSE x BU | dois turnos, todas as seções | 0 divergências de voto | [Dados abertos](docs/confronto-dados-abertos-2026.md) |
| 17 | Lista oficial de hashes x programas verificados nos logs | 32 listas; 6.732 logs | Todos os programas de inicialização estão na lista | [Hash do software](docs/hash-software-urna-2026.md) |
| 18 | Assinatura JWS dos resultados divulgados x soma dos BUs | 5.786 arquivos por turno, dois turnos | 11.572 assinaturas válidas; 0 divergências | [JWS](docs/jws-totalizacao-2026.md) |
| 19 | Alegações externas ("virada única", "vales igualmente espaçados") | 2022 e 2026 | "Vales" de 2022: efeito de ordenar a planilha só pelo segundo (um vale por segundo; somem com empate sorteado). Virada tardia: explicada pela ordem das seções | [Ordem de envio](docs/ordem-de-envio-viradas-2022-2026.md) |
| 20 | Pacote oficial do 2º turno x arquivos guardados na noite da eleição | 998.356 arquivos | Todos idênticos; nenhum total novo depois de 25/10 | [Verificações externas](docs/verificacoes-externas-2turno-2026.md) |
| 21 | Imagem do BU x BU e log eleitor a eleitor x BU no pacote completo | 499.207 seções por turno | Votos iguais em todas; diferenças de log explicadas e sem efeito no voto | [Pacote nacional](docs/pacote-nacional-imgbu-logs-2026.md) |
| 22 | Ordem e horário de chegada dos BUs x voto | 499.205 seções, 2022 de controle | Nenhum sinal de injeção | [Chegada dos BUs](docs/chegada-bus-2026.md) |
| 23 | Plausibilidade da virada (história, pesquisas, transferências, simulação de fraude, eleitorado x população) | Brasil 1994 a 2026 e 31 casos internacionais | Chance de virada de 30% a 48% pela margem, conforme o modelo; fraude concentrada e feita só no 2º turno apareceria | [Virada e probabilidades](docs/virada-2026-probabilidades.md) |
| 24 | Zerésima em todas as urnas | 998.354 logs, dois turnos | Nenhum voto antes da zerésima; 2 seções sem zerésima no log publicado por falta do log da urna que abriu a votação | [Zerésima](docs/zeresima-2026.md) |
| 25 | Coerência entre cargos no mesmo BU e voto dividido | 787.986 BUs (2026 e 2022) | 0 BUs com cargos incoerentes; voto dividido dentro da faixa de 2022 | [Coerência entre cargos](docs/coerencia-cargos-2026.md) |
| 26 | Últimas seções recebidas no 1º turno (PR, 07/10) | 500 seções do PR | Já somadas no resultado de 05/10; 07/10 é reenvio do mesmo pacote | [Seções tardias do PR](docs/pr-secoes-tardias-1t-2026.md) |
| 27 | Horário de encerramento da urna x voto | 497.897 seções | Degrau já existia no 1º turno e em 2022; nenhum efeito dentro do mesmo local de votação | [Encerramento x voto](docs/encerramento-minuto-t2-2026.md) |
| 28 | Recontagem dos BUs com um segundo leitor, escrito do zero | 998.414 BUs, dois turnos | 0 erro de estrutura; 0 diferença de voto para presidente por seção, município, UF e Brasil | [Reconferência de dezembro](docs/reconferencia-dezembro-2026.md) |
| 29 | Totais oficiais baixados de novo em 19/12 | 23.144 arquivos, Brasil, 28 UFs e 5.757 municípios, dois turnos | Todos iguais byte a byte aos de outubro; 11.572 assinaturas válidas; nenhuma contagem diminuiu em 12.775 versões do 2º turno | [Reconferência de dezembro](docs/reconferencia-dezembro-2026.md) |
| 30 | Pacotes do 1º turno: versão de 07/10 (Internet Archive) x versão atual | 22 das 23 UFs arquivadas (246.537 BUs), por nome, tamanho e CRC-32 | BUs, logs e assinaturas iguais em todas; a versão atual tem a mais as imagens do BU e, no MA, um RDV que faltava (entrou em 22/10 ou em 03/11) | [Reconferência de dezembro](docs/reconferencia-dezembro-2026.md) |
| 31 | Logs das seções assinadas mais de 1 h depois da emissão | 184 seções do 2º turno e 184 controles | Causa mecânica no log em todas; 0 voto ou habilitação depois da emissão | [Reconferência de dezembro](docs/reconferencia-dezembro-2026.md) |
| 32 | Relatórios do TCU sobre o Teste de Integridade | 54 relatórios, 648 urnas por turno | Divergência em ao menos 82 urnas no 1º turno e 38 no 2º, quase todas atribuídas a erro de digitação; 4 sem explicação concluída; urna aceitou a digital do operador em 4 UFs | [Teste de Integridade](docs/teste-integridade-tcu-2026.md) |
| 33 | Cenários de inversão do resultado, nos dois sentidos | 499.207 seções do 2º turno, com 2022 de controle | Os cenários que deixariam rastro não têm rastro; um programa adulterado na origem que reconhecesse o teste não pode ser descartado com dados públicos | [Cenários de inversão](docs/cenarios-inversao-2026.md) |

O texto completo, com o que não pode ser verificado e as 13 pendências para o TSE, está em [docs/veredicto-auditoria-2026.md](docs/veredicto-auditoria-2026.md).

---

## Eleições 2026: Presidente, 1º e 2º turnos

Os números de resultado abaixo são os **totais oficiais divulgados pelo TSE**, lidos de `data/parquet/2026/resumo_br.json` (1º turno) e `data/parquet/2026/t2/resumo_br.json` (2º turno). Eles são reproduzidos como referência para a reconciliação feita pelo projeto, sem qualquer interpretação política.

### 2º turno (25/10/2026)

Totalização final de 25/10/2026, 23:26:38 (eleição 6258, pleito 3221), com 499.248 de 499.248 seções totalizadas.

#### Resultado do 2º turno

<p align="center">
  <img src="docs/assets/2026-t2-resultado.svg" alt="Resultado do 2º turno de 2026: Lula (PT) com 64.256.232 votos (51,79% dos válidos), eleito, e Flávio Bolsonaro (PL) com 59.826.041 (48,21%); margem de 4.430.191 votos" width="100%">
</p>

| Nº | Candidato (nome de urna) | Partido | Votos | % dos válidos | Situação |
|---:|---|---|---:|---:|---|
| 13 | LULA | PT | 64.256.232 | 51,79% | Eleito |
| 22 | FLÁVIO BOLSONARO | PL | 59.826.041 | 48,21% | Não eleito |

Margem: **4.430.191 votos**.

#### Resultado por UF no 2º turno

<p align="center">
  <img src="docs/assets/2026-t2-mapa-lider.svg" alt="Mapa do Brasil por UF colorido pelo candidato mais votado no 2º turno de 2026: Lula lidera em 13 UFs (todo o Nordeste, Minas Gerais, Amazonas, Pará e Amapá) e no exterior; Flávio Bolsonaro lidera em 14 (Sul, São Paulo, Rio de Janeiro, Espírito Santo, Centro-Oeste, Distrito Federal, Acre, Rondônia, Roraima e Tocantins). Maior fatia do 13 no Piauí (75,9%) e do 22 em Roraima (72,5%)" width="100%">
</p>

Em relação ao 1º turno, Minas Gerais passou a ter o 13 à frente (50,43% dos votos dos dois candidatos). Os votos por UF e por município estão em `data/parquet/2026/t2/resultado_uf.parquet` e `resultado_municipio.parquet`.

#### Comparecimento no 2º turno

| Métrica | Valor |
|---|---:|
| Eleitorado apto | 158.745.502 |
| Comparecimento | 128.236.074 (80,78%) |
| Abstenção | 30.509.005 (19,22%) |
| Votos válidos (nominais) | 124.082.273 |
| Votos em branco | 1.430.496 (1,12%) |
| Votos nulos | 2.723.305 (2,12%) |
| Seções totalizadas | 499.248 de 499.248 |
| Seções não instaladas | 41 |

Comparecimento mais abstenção dá 423 a menos que o eleitorado apto: são os eleitores das 41 seções não instaladas, todas no exterior.

<p align="center">
  <img src="docs/assets/2026-t2-comparecimento.svg" alt="Comparecimento por UF no 1º e no 2º turno de 2026: no Brasil (sem o exterior) passou de 79,2% para 81,0%; as maiores altas foram na Bahia (+3,3 pontos), em Pernambuco (+3,0) e em São Paulo (+2,7) e as maiores quedas no Amapá (-8,1), em Roraima (-6,0) e no Acre (-5,6)" width="100%">
</p>

O comparecimento subiu 2.960.239 eleitores em relação ao 1º turno. A [análise de biometria](docs/biometria-1t-2t-2026.md) (seção 9) mostra que o aumento se divide entre os candidatos na mesma proporção, com ou sem digital.

#### Integridade e recontagem do 2º turno

<p align="center">
  <img src="docs/assets/2026-t2-integridade.svg" alt="Integridade dos arquivos do 2º turno de 2026: 499.207 seções verificadas, 5.487.289 assinaturas de hardware válidas e nenhuma inválida; RDV recontado em 499.205 seções sem nenhuma divergência; soma do RDV igual ao resultado oficial" width="100%">
</p>

| Verificação | Resultado |
|---|---:|
| Seções com BU coletadas e conferidas | 499.207 |
| Assinaturas de hardware de todos os arquivos listados no `.vsc` válidas | 5.487.289 |
| Assinaturas inválidas | **0** |
| Certificado da urna assinado pela AC emissora e válido no dia | 499.207 (em 99.957 delas, a própria AC emissora estava [vencida desde 18/07/2026](docs/ac-urna-vencida-2026.md)) |
| Seções com RDV recontado | 499.205 (as 2 restantes, do exterior, tiveram comparecimento 0) |
| RDV diferente do BU | **0** |
| Soma nacional do RDV: 13 / 22 | 64.256.232 / 59.826.041 (igual ao oficial) |
| Arquivos alterados ou removidos depois de publicados (8 voltas de reconferência) | **0** |

A soma dos BUs do 2º turno é igual ao último total do Brasil em 13, 22, brancos, nulos e comparecimento, e as assinaturas JWS dos resultados divulgados conferem com essa soma em todos os níveis. O método e as tabelas por UF estão na [recontagem nacional](docs/rdv-log-2026.md) (seção 5) e nos [certificados do 2º turno](docs/certificados-2turno-2026.md).

#### Outras verificações do 2º turno

- **Encerramento tardio:** a votação foi prorrogada até 19h por decisão do STF ([prorrogação](docs/prorrogacao-votacao-2turno-2026.md)). Nas 7.580 seções tardias com log, 5.129 votos foram computados depois das 17h; a leitura de todos os logs contou 34.747 votos depois das 17h, com o exterior. Mesmo retirando todos do 13, a margem fica em 4.395.444 ([encerramento tardio](docs/encerramento-tardio-2turno-2026.md)).
- **Viradas por seção:** 31.341 seções passaram do 22 para o 13 entre os turnos, contra 32.604 previstas pelo modelo de 2022, 4% a menos ([viradas](docs/viradas-1t-2t-2026.md)).
- **Equipamento e preparação:** nenhum efeito de modelo, troca, recarga, reserva ou contingência capaz de inverter o resultado ([efeito da urna](docs/efeito-urna-2026.md)); 99,83% das cargas conferem com os logs GEDAI ([GEDAI](docs/gedai-2turno-2026.md)).
- **Dados abertos:** nenhuma divergência de voto entre os produtos do portal do TSE e os BUs assinados; as divergências são de registro de urna e de marcas de controle ([dados abertos](docs/confronto-dados-abertos-2026.md)).
- **Base de análise:** as versões publicadas foram guardadas e indexadas num banco ClickHouse, desativado em novembro de 2026 ([registro e scripts](docs/banco-clickhouse.md)).

### 1º turno (04/10/2026)

Totalização de 05/10/2026, 12:51:05 (eleição 6257, pleito 3220).

#### Resultado nacional

<p align="center">
  <img src="docs/assets/2026-ranking.svg" alt="Gráfico de barras com os votos de cada candidato a Presidente no 1º turno de 2026: Flávio Bolsonaro (PL) com 56.104.503 votos (47,03% dos válidos) e Lula (PT) com 53.879.538 (45,16%) vão ao 2º turno; os demais somam menos de 8%" width="100%">
</p>

| Nº | Candidato (nome de urna) | Partido | Votos | % dos válidos | Situação |
|---:|---|---|---:|---:|---|
| 22 | FLÁVIO BOLSONARO | PL | 56.104.503 | 47,03% | 2º turno |
| 13 | LULA | PT | 53.879.538 | 45,16% | 2º turno |
| 70 | ESCRITOR AUGUSTO CURY | AVANTE | 3.448.569 | 2,89% | Não eleito |
| 14 | RENAN SANTOS | MISSÃO | 2.675.887 | 2,24% | Não eleito |
| 55 | RONALDO CAIADO | PSD | 2.605.148 | 2,18% | Não eleito |
| 30 | ZEMA | NOVO | 326.488 | 0,27% | Não eleito |
| 80 | SAMARA | UP | 122.911 | 0,10% | Não eleito |
| 16 | HERTZ DIAS | PSTU | 43.103 | 0,04% | Não eleito |
| 27 | CLARIANA BARAO | DC | 40.043 | 0,03% | Não eleito |
| 21 | EDMILSON COSTA | PCB | 22.693 | 0,02% | Não eleito |
| 35 | VETERINÁRIO WILSON GRASSI | DEMOCRATA | 16.881 | 0,01% | Não eleito |
| 29 | RUI COSTA PIMENTA | PCO | 15.024 | 0,01% | Não eleito |

Os nomes são os de urna publicados pelo TSE, em maiúsculas. O TSE divulga parte deles sem acento; aqui o acento foi restituído apenas onde a grafia do prenome é inequívoca (FLÁVIO). Sobrenomes ficam como registrados.

#### Resultado por UF

<p align="center">
  <img src="docs/assets/2026-mapa-lider.svg" alt="Mapa do Brasil por UF colorido pelo candidato mais votado no 1º turno de 2026: Flávio Bolsonaro lidera em 15 UFs, concentradas no Sul, Sudeste, Centro-Oeste e parte do Norte; Lula lidera em 12 (todo o Nordeste, Amazonas, Pará e Amapá) e também no exterior" width="100%">
</p>

O tom forte indica que o líder teve 50% ou mais dos votos válidos na UF; o tom claro, menos de 50%. Os votos de cada candidato por UF e por município estão em `resultado_uf.parquet` e `resultado_municipio.parquet`.

#### Comparecimento e votos

| Métrica | Valor |
|---|---:|
| Eleitorado apto | 158.745.502 |
| Comparecimento | 125.275.835 (78,92%) |
| Abstenção | 33.469.244 (21,08%) |
| Votos válidos (nominais) | 119.300.788 |
| Votos em branco | 2.300.798 (1,84%) |
| Votos nulos (inclui 5.246 nulos técnicos) | 3.674.249 (2,93%) |
| Seções totalizadas | 499.248 de 499.248 |
| Seções não instaladas | 41 |

Comparecimento mais abstenção dá 423 a menos que o eleitorado apto: são os eleitores das 41 seções não instaladas, todas no exterior.

Fonte: TSE, [Resultados](https://resultados.tse.jus.br/oficial/), eleição 6257, pleito 3220. Percentuais dos válidos conforme o próprio TSE.

<p align="center">
  <img src="docs/assets/2026-comparecimento.svg" alt="Gráfico de halteres com o comparecimento por UF no 1º turno de 2022 e de 2026: no Brasil (sem o exterior) ficou em 79,2% nos dois anos; as maiores altas foram em Rondônia (+2,9 pontos) e Maranhão (+2,5) e as maiores quedas em Mato Grosso do Sul (1,8 ponto) e Rio Grande do Sul (1,6)" width="100%">
</p>

Na comparação com o 1º turno de 2022 (sem o exterior), o comparecimento ficou estável: 79,2% em 2022 e em 2026. Subiu em 12 UFs, caiu em 12 e variou menos de 0,1 ponto em 3 (Amazonas, Paraíba e Pernambuco). Até 21/12/2026 este texto trazia 79,3% em 2022, com 11 altas, 14 quedas e 2 UFs estáveis: o eleitorado de 2022 não somava todos os eleitores em trânsito. Os números de 2022 vêm dos boletins de urna por seção compilados pelo projeto; os de 2026, dos totais oficiais por UF.

#### O que já foi verificado

- A soma dos votos válidos por UF e por município bate exatamente com o total nacional (119.300.788 nas três agregações).
- Os 5.757 municípios (incluindo as cidades do exterior, agrupadas na UF `ZZ`) foram baixados sem nenhuma falha HTTP.
- Os BUs (formato ASN.1 v2, arquivos `-bu.dat`) de todas as 499.207 seções instaladas foram baixados e decodificados, sem nenhuma falha: 517.179 seções processadas, das quais 17.931 agregadas a outra seção e 41 não instaladas no exterior, gerando 3.800.511 linhas de votos.
- A soma dos BUs reproduz **exatamente** o resultado oficial em todas as 28 UFs (27 mais o exterior): votos de cada candidato, brancos, nulos, nulos técnicos e comparecimento (125.275.835 votos). Diferença zero em todos os itens, conferida por `reconcile.py`.
- Modelos de urna identificados pelo arquivo de assinatura: UE2020 (200.463 seções), UE2022 (198.759), UE2015 (88.064) e UE2013 (11.921).

Os esquemas de cada arquivo estão em [docs/dados-2026.md](docs/dados-2026.md).

#### Integridade dos arquivos (2026)

##### Integridade dos arquivos: resultado

> **Concluído** em 499.207 de 499.207 seções instaladas (100%), sem erros pendentes. **C01: zero hashes divergentes em 1.497.620 conferidos; zero assinaturas inválidas.**

Cada urna grava, ao encerrar a votação, o BU, o RDV e o log, e assina com a própria chave um arquivo (`.vsc`) que contém o SHA-512 de cada um deles. O projeto recalculou esses SHA-512 a partir dos arquivos que o TSE publica, comparou com os valores assinados, verificou a assinatura de cada urna e comparou os votos do BU assinado com os do BU lido na coleta de resultados. MD5 e SHA-256 também são catalogados, apenas para conferências futuras: não fazem parte do mecanismo da urna.

| Verificação | Resultado |
|---|---:|
| Seções com arquivos verificados | 499.207 (517.179 linhas, incluindo 17.931 agregadas e 41 não instaladas) |
| SHA-512 de BU, RDV e log iguais ao assinado pela urna | 1.497.620 |
| SHA-512 divergentes (C01) | **0** |
| Assinaturas de urna válidas | 499.207 (Ed521: 399.222; ECDSA P-521: 99.985) |
| Assinaturas inválidas | **0** |
| Votos do BU assinado iguais aos do BU coletado | 499.207 |
| RDV assinado pela urna e não publicado | 1 |
| Imagens do BU listadas no `aux.json` e indisponíveis (HTTP 404) | 2.658 |

<p align="center">
  <img src="docs/assets/2026-integridade.svg" alt="Integridade dos arquivos de urna de 2026: 499.207 seções verificadas em todas as UFs, 1.497.620 SHA-512 iguais ao assinado pela urna, nenhum divergente e 499.207 assinaturas válidas" width="100%">
</p>

**Dois pontos de publicação a informar ao TSE**, nenhum deles com divergência de conteúdo:

- **Um RDV não publicado.** Na seção 0228 da zona 0074 de Lagoa Grande do Maranhão (MA, município 07846), o `.vsc` traz o SHA-512 do `rdv.dat`, mas o `aux.json` lista só o log, o `.vsc` e o BU, e o endereço do RDV responde HTTP 404. O BU e o log dessa seção conferem com o que a urna assinou, a assinatura é válida e os votos do BU são os mesmos da coleta. É o único registro de `arquivo_ausente_tse` no país. Atualização: o RDV está no pacote atual do MA, republicado em 03/11, e confere ([detalhes](docs/ma-republicacao-2026.md)).
- **2.658 imagens do BU indisponíveis.** Em 2.658 seções (PA 1.613, PR 500, MA 403, BA 135, SP 4, RS 2, SC 1), o `aux.json` lista a imagem do BU (`imgbu.dat`) e o servidor responde HTTP 404. Todas estão com status "Recebida" e foram republicadas entre 05 e 07/10/2026; o BU, o RDV e o log delas foram conferidos normalmente. O registro `ocorrencias_publicacao.jsonl` tem 2.677 entradas porque, em 19 seções do PI, a imagem deixou de constar no `aux.json` quando a seção foi verificada de novo (não passou a ser servida). Detalhes na [investigação das seções "Recebida"](docs/investigacao-secoes-recebidas-2026.md). Atualização: os pacotes nacionais, republicados em 22/10 e lidos por este projeto em novembro, trazem as imagens, e os votos conferem com o BU ([detalhes](docs/pacote-nacional-imgbu-logs-2026.md)).

São lacunas de publicação, não evidência de adulteração. Os pedidos de esclarecimento estão reunidos em [docs/relatorio-tse-ocorrencias-2026.md](docs/relatorio-tse-ocorrencias-2026.md).

**Auditoria do BU e do log (2026), por grupo de leitura.** Concluída em 499.207 seções: 256.221 ocorrências em 159.700 seções. Esta versão foi regerada com o leitor de log corrigido, que lê também o log da urna substituída nas seções com contingência e descarta cópias repetidas do mesmo log; as diferenças em relação à versão anterior estão em `data/parquet/2026/auditoria/comparacao_versao_anterior.json`. Em 22/12/2026, 88 ocorrências falsas de encerramento antes do horário (A05) saíram: o projeto lia quatro municípios do Amazonas com uma hora de erro de fuso.

| Grupo | Resultado |
|---|---|
| 1. Indício direto de adulteração | Nenhuma ocorrência de C01, C05, A02 ou A06, e nenhum registro na conferência dos arquivos. O RDV não publicado descrito acima é lacuna de publicação, já resolvida, e deixou este grupo em 21/12/2026. |
| 2. Inconsistência a investigar | Nenhuma ocorrência de A01. 2 A03 (votos no log diferentes do BU), nas seções em que o pacote publicado não traz o log da urna que recebeu parte dos votos (BA 39934/0183/0175 e SP 71072/0002/0035; ver a [investigação](docs/investigacao-log-bu-2026.md)). 31 M03 (abertura não encontrada no log), todas em seções com BU do sistema de apuração (votação por cédula), cujo log não tem abertura de urna. |
| 3. Operacional ou estatístico | I04 177.616, I03 35.631, C06 28.255 (23.488 de severidade média e 4.767 alta), I05 3.794, I06 3.064, I01 2.902, I02 2.693, A04 1.015, M04 563, M06 533, M05 86, M02 36. |

**Certificados das urnas.** Em todas as 499.207 seções: cada modelo tem uma única AC emissora e um único algoritmo (AC URNA com ECDSA P-521 para UE2013 e UE2015; AC UE2020 e AC UE2022 com Ed521 para os modelos de mesmo nome); nenhuma urna aparece com dois certificados e nenhum certificado aparece em urnas diferentes; o CN (`UEAO` + 8 dígitos) segue o padrão em todas. Há 499.179 certificados distintos porque um certificado de urna de apuração do exterior assina 29 BUs do sistema de apuração. O CN é igual ao número interno da urna registrado na carga do BU em 499.193 seções; as 14 restantes, com hash e assinatura válidos, estão listadas no relatório para confirmação com o TSE; a correspondência efetivada as registra como BU gerado pelo Recuperador de Dados (RED). A **validação da cadeia** foi **concluída na amostra de 5%, sorteio determinístico** (24.846 seções de todas as UFs, escolhidas pelo SHA-256 da chave da seção): em 24.846 de 24.846 a assinatura do certificado conferiu com a chave da AC emissora e o certificado estava válido no dia da eleição. Essa amostra vai **até a AC intermediária**. O trecho até a raiz foi conferido em 26/12/2026, com os certificados publicados pelo TSE, e fecha ([resultado](docs/regras-ac-urna-2026.md#o-que-confere)). Os certificados públicos das AC estão em [`data/certificados/`](data/certificados/README.md); os da AC UE2020 e AC UE2022 conferem byte a byte com o SHA-512 publicado pelo TSE. Uma observação a esclarecer com o TSE: o certificado publicado da AC URNA venceu em 18/07/2026, e 54 certificados de urna usados nos dois turnos têm data de emissão posterior, com a mesma chave. Segundo a imprensa, a Ouvidoria do TSE confirmou que ele não foi renovado e afirmou que não identificou comprometimento dos arquivos ([detalhes](docs/ac-urna-vencida-2026.md)). É uma falha de procedimento que, sozinha, não indica adulteração.

**Onde ver os detalhes.**

- [Relatório de integridade](docs/relatorio-integridade-2026.md): totais, tabela por UF, divergências com endereços, arquivos indisponíveis, auditoria por código, certificados e o passo a passo para conferir qualquer seção à mão (gerado por `python scripts/docs/gerar_relatorio_integridade.py`).
- [Catálogo de hashes por arquivo](https://github.com/alissonlinneker/DataUrnas-BR/releases/tag/v0.2.1): MD5, SHA-256 e SHA-512 dos 1.999.485 arquivos, um Parquet por UF nos anexos da versão v0.2.1, conferível com `sha256sum -c SHA256SUMS`.
- No painel, a página **Integridade dos arquivos (2026)** permite consultar cada seção.

##### Recontagem voto a voto pelo RDV (2026)

> **Concluída** em 499.207 seções: **o RDV recontado é igual ao BU em 499.206 seções, em todos os cargos; nenhuma divergência.** A seção restante é a do RDV que não estava no site de resultados (Lagoa Grande do Maranhão); ele saiu no pacote republicado em 03/11 e também confere ([detalhes](docs/ma-republicacao-2026.md)).

O Registro Digital do Voto (RDV) guarda cada voto digitado na urna, embaralhado e sem identificação do eleitor. O projeto decodifica o RDV de cada seção (`spec/v2/rdv.asn1`), reconta os registros por cargo (voto nominal pelo número digitado, voto de legenda pelos dois primeiros dígitos, brancos e nulos, inclusive os registrados após suspensão da votação) e compara com o BU do mesmo pacote: votos de cada candidato e legenda, brancos, nulos e o número de registros, que deve ser igual ao comparecimento vezes o número de escolhas do cargo. Antes da recontagem, o SHA-512 de cada arquivo baixado é conferido com o catálogo de integridade.

| Cargo | Seções | Conferem | Divergem | Registros no RDV | Votos no BU |
|---|---:|---:|---:|---:|---:|
| Presidente | 499.206 | 499.206 | 0 | 125.275.616 | 125.275.616 |
| Governador | 497.896 | 497.896 | 0 | 124.768.266 | 124.768.266 |
| Senador (2 vagas) | 497.896 | 497.896 | 0 | 249.536.532 | 249.536.532 |
| Deputado Federal | 497.896 | 497.896 | 0 | 124.768.266 | 124.768.266 |
| Deputado Estadual | 490.927 | 490.927 | 0 | 122.950.345 | 122.950.345 |
| Deputado Distrital | 6.969 | 6.969 | 0 | 1.817.921 | 1.817.921 |
| Eleição 6261 (cargo 25) | 10 | 10 | 0 | 2.445 | 2.445 |

Nas seções cujo BU foi digitado no Sistema de Apuração (votação por cédula, inclusive os boletins do exterior apurados no SA), o RDV é gerado pelo próprio sistema a partir dos dados digitados; ali, RDV igual ao BU confirma a coerência do pacote, mas não é uma conferência independente do voto. Nessas seções o RDV pode trazer a eleição em blocos repetidos, um por urna ou mídia, que são somados antes da comparação.

**Log contra BU, voto a voto no tempo.** No mesmo download, o log de cada seção é lido por inteiro (inclusive o da urna substituída, nas seções com contingência) e os eventos "O voto do eleitor foi computado" do dia da eleição são comparados com o comparecimento do BU. Em 499.207 seções, o log confere com o BU em todas as seções de urna, exceto 9, que somam 59 votos a menos no log; nenhum voto fora da sequência de abertura e encerramento da urna. Nas 31 seções com BU do Sistema de Apuração a comparação não se aplica, porque o log do SA não registra votos. As 9 seções estão explicadas na [investigação log x BU](docs/investigacao-log-bu-2026.md): em 5 a urna travou logo depois do voto para Presidente sem gravar a linha do voto (o voto foi contado), em 3 o pacote publicado não traz o log da urna que recebeu parte dos votos (encaminhadas ao TSE) e em 1 a urna reiniciou 17 vezes no dia. O resultado não é afetado em nenhuma delas: o RDV recontado é igual ao BU.

Os resultados por seção estão em `data/parquet/2026/rdv/` (`recontagem_secoes.parquet`, `log_tempo_secoes.parquet`, `resumo.json`); o código está em `src/dataurnas/parsers/rdv.py`, `src/dataurnas/analyzer/rdv_recontagem.py` e `scripts/ele2026/fetch_rdv.py`.

##### Confronto com fontes externas

A única fonte pública e independente de boletins de 2026 encontrada é a Totalização Paralela do CMInd, que reúne leituras do QR Code dos BUs impressos nas seções. Em 14/10/2026 ela tinha 38 BUs do 1º turno (MG, RS, SC e SP). Os 38 tiveram a assinatura da própria urna verificada no QR Code e **todos conferem** com os dados do TSE: votos de cada candidato a Presidente, brancos, nulos, comparecimento, aptos, número da urna e código de carga. A amostra é pequena e não aleatória; serve para validar o método, não para concluir sobre o país. Detalhes em [docs/confronto-fontes-externas.md](docs/confronto-fontes-externas.md) e no script `scripts/externo/confrontar_bu_externo.py`.

---

## Eleições 2022: cobertura da auditoria

<p align="center">
  <img src="docs/assets/2022-cobertura.svg" alt="Infográfico da cobertura de 2022: 941.987 seções auditadas nos dois turnos, 27 UFs, sem o exterior; 72.943.229 registros de votos e 499.294 ocorrências (38.984 de severidade alta, 134.479 média e 325.831 informativa); urnas dos modelos UE2009 a UE2020, com o UE2020 em 40,9% das seções" width="100%">
</p>

| Métrica | Valor |
|---|---:|
| Seções eleitorais processadas | 941.987 |
| 1º turno (02/10/2022) | 470.986 seções |
| 2º turno (30/10/2022) | 471.001 seções |
| Linhas de votos por seção, cargo e candidato | 72.943.229 |
| Totais por cargo e seção | 3.074.096 |
| Ocorrências registradas | 499.294 ([corrigido em 22/12/2026](docs/metodologia.md#limitação-da-base-de-2022-distribuída)) |
| UFs | 27 |
| Modelos de urna | UE2009, UE2010, UE2011, UE2013, UE2015, UE2020 |
| Versão do software de votação | 8.26.0.0 (Onça-pintada) em 941.986 seções; uma seção sem versão registrada |

A maior parte das ocorrências é informativa (proporção elevada de brancos ou nulos, abstenção alta, urna de reserva) ou operacional (reinícios durante a votação, horários). Nenhuma seção de 2022 registrou mais votos que eleitores aptos (C05). **Integridade dos arquivos de 2022.** A base foi compilada sem a conferência de hashes, por ser uma etapa lenta; a conferência foi feita depois, à parte, a partir dos pacotes de dados abertos do TSE lidos por faixas de bytes (`scripts/ele2022/fetch_integridade.py`). Em 944.051 seções dos dois turnos: 3.776.042 SHA-512 iguais ao valor assinado pela urna, **nenhum divergente**; 944.051 assinaturas de urna válidas, **nenhuma inválida**; votos de Presidente do BU assinado iguais aos da base em 941.653 seções, nenhum diferente. A cadeia de certificados foi validada até a AC intermediária numa amostra estratificada de 5% (47.230 seções), sem nenhuma falha. Há 173 arquivos assinados pela urna e ausentes do pacote de dados abertos (64 seções, a maioria do exterior), listados para pedido de esclarecimento ao TSE. Detalhes em [docs/integridade-2022.md](docs/integridade-2022.md); o catálogo de hashes por arquivo está nos anexos da [v0.2.2](https://github.com/alissonlinneker/DataUrnas-BR/releases/tag/v0.2.2). O resultado é registrado em `data/parquet/metadados.parquet` e passa a valer no índice de confiança do painel depois de recompilar o banco (`make build-db`).

### Logs do 2º turno

Os arquivos `.logjez` do 2º turno **acumulam os eventos do 1º turno**: a urna não limpa o log entre os turnos. O parser filtra os eventos pela data do turno (02/10/2022 ou 30/10/2022). Sem esse filtro, 96% das seções do 2º turno exibiriam falsos reinícios, horário de abertura errado e contagem de votos no log duplicada.

**Limitação dos logs de 2022.** Quando a urna é trocada, o pacote do TSE traz também o log da urna substituída. A base de 2022 distribuída foi compilada antes de o leitor abrir esse arquivo: 19.354 das 941.987 seções aparecem com 0 voto no log, e em outras só o log da segunda urna foi lido. Por isso os reinícios (C06) de 2022 estão subestimados, e as divergências entre log e BU (A03, 5.047) estão superestimadas. Numa amostra de 31 dessas seções, as 31 tinham o log aninhado; com o leitor corrigido, 30 coincidem com o comparecimento do BU. Votos e totais não mudam, porque vêm do BU, e a base de 2026 não é afetada. Detalhes em [docs/metodologia.md](docs/metodologia.md#limitação-da-base-de-2022-distribuída).

---

## Arquitetura

<p align="center">
  <img src="docs/assets/arquitetura.svg" alt="Diagrama da arquitetura em cinco etapas: API pública do TSE, coleta (downloader e scripts de 2026), decodificação (BU e RDV em ASN.1, log da urna, assinatura e, em 2026, o texto da imagem do BU), verificações (integridade, consistência, log e estatística) e, por fim, DuckDB com Parquet ZSTD e o painel Streamlit" width="100%">
</p>

<details>
<summary>Diagrama detalhado dos módulos (Mermaid)</summary>

```mermaid
flowchart TB
    TSE[("API pública do TSE<br/>resultados.tse.jus.br")]

    subgraph coleta["Coleta"]
        DL["downloader<br/>httpx assíncrono, retry com backoff,<br/>rate limit, escrita atômica"]
        E26["scripts/ele2026<br/>resultados agregados e BU por seção"]
    end

    subgraph decod["Decodificação"]
        BU["parsers.bu<br/>ASN.1/BER v1 e v2"]
        LOG["parsers.log<br/>7z, eventos do log"]
        SIG["parsers.signature<br/>hashes SHA-512"]
    end

    subgraph analise["Análise"]
        INT["integrity<br/>hashes, votos x aptos"]
        LA["log_analyzer<br/>reinícios, horários, A03"]
        ST["statistical<br/>brancos, nulos, biometria"]
        BA["batch<br/>orquestra por seção"]
    end

    subgraph dados["Dados"]
        PQ[("Parquet ZSTD<br/>data/parquet")]
        DB[("DuckDB<br/>secoes, votos, issues, totais_cargo")]
    end

    UI["Painel Streamlit<br/>páginas temáticas"]

    TSE --> DL --> BU & LOG & SIG
    TSE --> E26 --> PQ
    BU & LOG & SIG --> BA
    BA --> INT & LA & ST
    INT & LA & ST --> DB
    DB <--> PQ
    DB --> UI
```

</details>

Mais detalhes em [docs/arquitetura.md](docs/arquitetura.md).

---

## Pipeline

```mermaid
flowchart LR
    A["1. Download<br/>config, seção, aux.json, arquivos"] --> B["2. Decodificação<br/>BU, log, assinatura"]
    B --> C["3. Verificações<br/>integridade, consistência, log, estatística"]
    C --> D["4. Compilação<br/>DuckDB em lote"]
    D --> E["5. Exportação<br/>Parquet ZSTD"]
    E --> F["6. Painel<br/>consultas SQL e gráficos"]
```

1. **Download.** A API do TSE é hierárquica: configuração da eleição, configuração da UF (municípios, zonas e seções), arquivo auxiliar de cada seção (`aux.json`, com os hashes das urnas) e, por fim, os arquivos da urna. Em 2022 são `.bu`, `.rdv`, `.logjez`, `.imgbu` e `.vscmr`; em 2026 o BU é `-bu.dat` (ou `-busa.dat`, do Sistema de Apuração) e a assinatura é `-vota.vsc`. Em 2026 a coleta baixa apenas o BU e, opcionalmente, a assinatura.
2. **Decodificação.** BU e assinatura são ASN.1/BER, decodificados com `asn1tools` a partir das especificações oficiais em `spec/v1` e `spec/v2`. O log é um arquivo 7z com texto. Em 2026, o RDV é decodificado e recontado, e o texto da imagem do BU é lido e comparado com o BU.
3. **Verificações.** Cada seção passa por quatro eixos: integridade, consistência, log e estatística. Cada achado vira uma ocorrência com código, severidade, descrição e base legal.
4. **Compilação.** Os resultados entram no DuckDB em transações por lote.
5. **Exportação.** As tabelas são exportadas para Parquet com compressão ZSTD, que é o formato distribuído no repositório.
6. **Painel.** O painel lê os Parquet, monta o banco na primeira execução e responde às consultas.

---

## Metodologia

Resumo abaixo; a descrição completa, com fórmulas e critérios de cada verificação, está em [docs/metodologia.md](docs/metodologia.md).

| Eixo | O que é verificado |
|---|---|
| Integridade (opcional) | SHA-512 de cada arquivo listado no arquivo de assinatura da urna (o que inclui o RDV e a imagem do BU) comparado com o hash assinado. Arquivo ausente ou ilegível vira E01 (não verificável), nunca C01. Na base de 2022, aplicada à parte, sobre os pacotes de dados abertos. |
| Consistência | Votos por cargo não excedem eleitores aptos nem o comparecimento; comparecimento igual entre cargos; eleitores aptos iguais entre as eleições registradas no mesmo BU. |
| Log | Abertura e encerramento no horário legal, ajustado ao fuso da UF; reinícios durante a votação; erros, ajustes de hora, substituições; votos contados no log comparados ao BU. |
| Estatística | Lei de Benford (1º e 2º dígito, qui-quadrado e V de Cramér), outliers por z-score nacional e por UF, nulos e brancos, biometria, duração da votação, comparação entre turnos. |
| Reconciliação | Soma dos BUs por UF comparada com o total oficial do TSE (candidatos, brancos, nulos, comparecimento e número de seções). |

O painel também calcula um **índice de confiança de 0 a 100**, média ponderada de seis componentes (integridade de hash, votos acima do eleitorado, impacto de reinícios, consistência entre turnos, concentração de outliers e biometria). A Lei de Benford aparece ao lado só como informação, sem peso na nota. A base de 2022 distribuída traz o registro da conferência feita à parte (944.051 seções, nenhum hash divergente). O índice resume os indicadores do projeto; ele não substitui nem contesta a totalização oficial.

### Fusos horários

Os horários do log são locais, e a votação segue o horário de Brasília (8h às 17h). A análise de horário legal converte esses limites para o fuso de cada seção:

| Região | Fuso | Diferença para Brasília |
|---|---|---:|
| AC | UTC-5 | -2 h |
| AM, MT, MS, RO e RR | UTC-4 | -1 h |
| Demais UFs | UTC-3 | 0 |
| Oeste do Amazonas: Amaturá, Atalaia do Norte, Benjamin Constant, Eirunepé, Envira, Guajará, Ipixuna, Itamarati, Jutaí, São Paulo de Olivença e Tabatinga | UTC-5 | -2 h |
| Fernando de Noronha (PE) | UTC-2 | +1 h |

As exceções municipais ficam em `src/dataurnas/analyzer/timezones.py` e são resolvidas pelo código TSE do município, com a UF como alternativa. A base de 2022 distribuída já usa o fuso certo no oeste do Amazonas (984 seções, corrigidas em 22/12/2026). As seções de Fernando de Noronha seguem no horário de Brasília até uma recompilação a partir dos dados brutos.

---

## Códigos de inconsistência

Cada código é classificado em um de três **grupos de leitura**, conforme o que ele pode dizer sobre manipulação. A severidade continua indicando a prioridade de investigar; o grupo indica que tipo de conclusão o achado admite. A classificação tem uma fonte única, `src/dataurnas/dashboard/reference.py` (`GRUPOS` e `ISSUE_CATALOGO`), e aparece no painel em todas as listas de ocorrências, com filtro próprio e um resumo de três quadros no veredicto e na página de 2026.

A letra do código indica a família do achado (C, A, M e I por gravidade; E para falhas de verificação). A severidade abaixo é a atribuída pelo código em `src/dataurnas/analyzer/`; a efetiva fica registrada em cada ocorrência. Os limites de horário são do horário de Brasília convertidos para o fuso local da seção.

| Grupo | O que significa |
|---|---|
| 1. Indício direto de adulteração | Não deveria ocorrer num sistema íntegro. Uma única ocorrência exige explicação. |
| 2. Inconsistência a investigar | Tem explicações legítimas conhecidas e só ganha sentido com o contexto da seção. |
| 3. Operacional ou estatístico | Descreve como o dia de votação transcorreu. Sozinho, não é evidência de manipulação. |

### 1. Indício direto de adulteração

| Código | Severidade | Regra | Referência registrada |
|---|---|---|---|
| C01 | Crítica | Hash SHA-512 de um arquivo diverge do hash assinado | Art. 59, Lei 9.504/97; Cerimônia de Lacração |
| C05 | Crítica | Votos de um cargo excedem os eleitores aptos da seção | Art. 59, Lei 9.504/97 |
| A02 | Alta | Votos computados de um cargo excedem o comparecimento | Integridade da contagem |
| A06 | Alta | Comparecimento diferente entre cargos da mesma eleição na seção | Eleitor vota em todos os cargos na mesma sessão |

Na auditoria de integridade de 2026 (arquivos publicados conferidos com o `.vsc` de cada urna), entram neste grupo as categorias `hash_diverge` (SHA-512 diferente do assinado, equivalente ao C01), `assinatura_invalida` (assinatura da urna inválida) e `hash_assinado_ausente` (BU, RDV ou log publicado sem hash assinado).

### 2. Inconsistência a investigar

| Código | Severidade | Regra | Referência registrada | Explicação legítima conhecida |
|---|---|---|---|---|
| A01 | Alta | Eleitores aptos diferentes entre as eleições registradas no mesmo BU, já descontado o voto em trânsito | Caderno de eleitores único por seção | Voto em trânsito: explicava as 30.572 ocorrências de 2022, que saíram da base em 22/12/2026 |
| A03 | Alta | Votos registrados no log divergem do comparecimento do BU em mais de 2 | Consistência interna | Troca de urna divide o log entre equipamentos |
| E02 | Média | BU não decodificável (por exemplo, tipo de voto ausente ou desconhecido); a seção é excluída dos totais | | Arquivo corrompido, formato novo ou limitação do decodificador |
| E03 | Informativa | Duração negativa no log: encerramento registrado antes da abertura | | Ajuste de relógio ou log de outra urna da seção |
| M03 | Média | Log com mais de 100 entradas e sem evento de abertura | | Log incompleto ou de urna substituída |

Em 2026 entra aqui também `votos_divergem`: os votos do BU assinado não conferem com os do BU lido na coleta de resultados. São duas leituras do mesmo boletim, e a diferença pode vir de uma versão republicada ou de contingência.

Nas duas eleições entra aqui `arquivo_ausente_tse`: arquivo que a urna assinou e o TSE não publicou. É lacuna de publicação: sem o arquivo não há conteúdo a conferir, e a falta dele não mostra alteração. São 173 arquivos em 2022. O único caso de 2026, um RDV do MA, foi localizado no pacote oficial com o SHA-512 assinado pela urna e conta no grupo 3, como resolvido.

### 3. Operacional ou estatístico

| Código | Severidade | Regra | Referência registrada |
|---|---|---|---|
| C06 | Média (1 reinício) ou alta (2 ou mais) | Reinício da urna durante a votação ([as bases distribuídas ainda contam troca de urna](docs/metodologia.md#log-da-urna)) | Procedimento de contingência |
| A04 | Alta | Abertura depois das 8h30 (tolerância de 30 min) | Art. 144 do Código Eleitoral (na base de 2022 consta "Art. 59, Lei 9.504/97") |
| A05 | Alta | Encerramento antes das 17h | Art. 153, Código Eleitoral |
| M01 | Média | Abertura antes das 7h, mais de 1 h antes do horário oficial | Art. 144 do Código Eleitoral |
| M02 | Média | Encerramento depois das 22h | |
| M04 | Média | Mais de 10 erros no log | |
| M05 | Média | Ajustes de hora registrados no log | Integridade da linha do tempo de eventos |
| M06 | Média | Liberados à mão acima de 30% dos eleitores com biometria | Resolução TSE 23.669/2021 |
| I01 | Informativa | Eventos de substituição ou contingência no log | |
| I02 | Informativa | Mais de 20 alertas de mesário | |
| I03 | Informativa | Nulos acima de 15% dos votos de um cargo | |
| I04 | Informativa | Brancos acima de 10% dos votos de um cargo | |
| I05 | Informativa | Abstenção acima de 40% | |
| I06 | Informativa | Urna de reserva ou tipo diferente de seção | |
| E01 | Informativa | Assinatura, arquivo assinado ou log não verificável (ausente ou ilegível); não é evidência de adulteração | |

Abertura tardia, encerramento antecipado e reinícios afetam o acesso ao voto ou o andamento da seção, não a contagem dos votos registrados. As análises agregadas do painel (Lei de Benford e outliers estatísticos) também pertencem a este grupo: votos por seção não seguem Benford por natureza e seções atípicas existem em qualquer eleição, de modo que os dois testes têm alta taxa de falso positivo em dados eleitorais.

### O que os arquivos públicos permitem detectar

Os arquivos que o TSE publica permitem conferir se o que foi publicado é o que a urna assinou (hash e assinatura), se cada BU é coerente por dentro (aptos, comparecimento e votos) e se a soma dos BUs reproduz a totalização oficial. Uma alteração feita depois da assinatura, no caminho até a publicação ou na totalização, aparece no grupo 1 ou na reconciliação.

Esses arquivos não alcançam uma manipulação feita dentro da urna antes da assinatura, porque nesse caso o BU, o RDV e o log já nasceriam coerentes entre si e corretamente assinados. Essa hipótese é tratada por outros mecanismos, fora do alcance deste projeto: a inspeção do código-fonte pelas entidades fiscalizadoras, a cerimônia de assinatura digital e lacração dos sistemas, o teste de integridade das urnas no dia da eleição e o Teste Público de Segurança. Esses mecanismos têm [falhas de controle](docs/falhas-de-controle-2026.md) conhecidas, três delas críticas. Os arquivos públicos também não trazem o hash dos programas que rodaram em cada urna ([hash do software](docs/hash-software-urna-2026.md)). A conferência voto a voto do RDV com o BU de cada seção foi feita nos dois turnos de 2026 (ver o [veredicto](#veredicto-da-auditoria-2026)).

### O que não é inconsistência

- Nomes de eleitores no log: comportamento documentado do display do terminal do mesário.
- Urna substituída: procedimento normal de contingência (mais de um hash no `aux.json`).
- Ajuste de hora antes da abertura da votação.
- Abstenção, votos brancos e nulos: direitos do eleitor.

---

## Painel interativo

O painel é uma aplicação Streamlit com várias páginas. A página inicial, **Presidente 2º turno**, apresenta o resultado do 2º turno, com mapa por UF, comparecimento e a conferência da soma dos boletins:

<table>
  <tr>
    <td width="76%" valign="top"><img src="docs/assets/telas/2026-t2-desktop.png" alt="Página Presidente 2º turno do painel no computador, com o alerta das 16 falhas de controle, o prazo de 07/01/2027 e o resultado oficial do 2º turno de 2026, com Lula (PT) 64.256.232 votos (51,79% dos válidos) e Flávio Bolsonaro (PL) 59.826.041 (48,21%), margem de 4.430.191 votos e comparecimento de 80,78%" width="100%"></td>
    <td width="24%" valign="top"><img src="docs/assets/telas/2026-t2-mobile.png" alt="A mesma página do 2º turno de 2026 em tela de celular, com o alerta das 16 falhas de controle e o prazo de 07/01/2027" width="100%"></td>
  </tr>
  <tr>
    <td align="center"><sub>Computador (1440 x 900)</sub></td>
    <td align="center"><sub>Celular (390 x 844)</sub></td>
  </tr>
</table>

A página **Veredicto da auditoria 2026** resume as verificações, o que não pode ser verificado com dados públicos e as pendências para o TSE:

<p align="center">
  <img src="docs/assets/telas/2026-veredicto.png" alt="Página Veredicto da auditoria 2026 do painel: alerta das 16 falhas de controle, prazo de 07/01/2027 e a conclusão de que não foi encontrada evidência de manipulação, de contagem errada ou de dado impossível nos dois turnos" width="100%">
</p>

A página **Presidente 1º turno** apresenta o resultado do 1º turno de 2026:

<table>
  <tr>
    <td width="76%" valign="top"><img src="docs/assets/telas/2026-desktop.png" alt="Página Presidente 1º turno do painel no computador: resultado oficial do 1º turno de 2026, com cartões de eleitorado, comparecimento, abstenção, votos válidos, brancos e nulos e o gráfico de votos por candidato" width="100%"></td>
    <td width="24%" valign="top"><img src="docs/assets/telas/2026-mobile.png" alt="A mesma página de 2026 em tela de celular, com os cartões de indicadores empilhados em duas colunas" width="100%"></td>
  </tr>
  <tr>
    <td align="center"><sub>Computador (1440 x 900)</sub></td>
    <td align="center"><sub>Celular (390 x 844)</sub></td>
  </tr>
</table>

No mesmo grupo, a página **Integridade dos arquivos (2026)** mostra a conferência de hashes e assinaturas por UF, as divergências, a consulta de qualquer seção (MD5, SHA-256 e SHA-512 calculado e assinado, certificado da urna) e a exportação do catálogo em CSV.

As demais páginas cobrem a auditoria de 2022:

<table>
  <tr>
    <td width="50%" valign="top"><img src="docs/assets/telas/2022-veredicto.png" alt="Página Veredicto final da auditoria de 2022, com indicadores gerais (941.987 seções, 305.580 com ocorrências) e a cobertura dos dados do 1º turno" width="100%"></td>
    <td width="50%" valign="top"><img src="docs/assets/telas/2022-benford.png" alt="Página Lei de Benford da auditoria de 2022, com a distribuição observada e a esperada do primeiro dígito dos votos por candidato" width="100%"></td>
  </tr>
  <tr>
    <td align="center"><sub>Veredicto final</sub></td>
    <td align="center"><sub>Lei de Benford</sub></td>
  </tr>
</table>

Entre as páginas de 2022 estão:

- veredicto e índice de confiança, votação por candidato e cargo, mapa por UF;
- Lei de Benford, outliers, nulos e brancos;
- reinícios, comparação entre turnos, divergência log x BU (A03), biometria, horários, modelos de urna, seções de reserva;
- integridade de hash, explorador de seção, inconsistências por código e por UF.

Os filtros cobrem turno, região, UF, município, modelo e tipo de urna, severidade e código da ocorrência. Os dados podem ser exportados em Excel ou texto.

---

## Instalação

Requisitos: Python 3.11 ou superior e cerca de 5 GB livres (repositório, ambiente Python, DuckDB e a cópia de leitura; `python scripts/build_db.py --no-live` dispensa a cópia).

```bash
git clone https://github.com/alissonlinneker/DataUrnas-BR.git
cd DataUrnas-BR
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -e ".[dashboard,dev]"
```

Com `make`, o mesmo resultado sai de `make install`, que cria o `.venv` se ele não existir. Para apenas executar o painel, `pip install -r requirements.txt` seguido de `pip install --no-deps -e .` também funciona.

---

## Uso

### Atalhos com make

O `Makefile` reúne as tarefas mais comuns e usa o Python do `.venv`. `make help` lista todos os alvos.

| Alvo | O que faz |
|---|---|
| `make install` | Cria o `.venv`, se preciso, e instala o pacote em modo editável com painel e ferramentas de desenvolvimento |
| `make lint` | Roda o `ruff check .` |
| `make test` / `make test-cov` | Roda a suíte de testes, sem ou com relatório de cobertura |
| `make build-db` | Reconstrói o DuckDB a partir dos Parquet de `data/parquet` |
| `make dashboard` | Inicia o painel em `http://localhost:8501` (outra porta com `PORT=8502`) |
| `make fetch-2026` | 1º turno (para o 2º, use `--turno 2` nos scripts): baixa o resultado oficial agregado e os BUs de 2026 por seção (`fetch-2026-resultados` + `fetch-2026-secoes`) |
| `make consolidate-2026` | Só consolida em Parquet as partes já coletadas do 1º turno de 2026 |
| `make reconcile-2026` | Compara a soma dos BUs do 1º turno de 2026 com o resultado oficial de cada UF |
| `make docker-build` / `make docker-run` | Constrói e roda a imagem Docker do painel em `http://localhost:7860` |
| `make clean` | Remove caches de build, testes e lint |

Variáveis aceitas na linha de comando: `VENV` (padrão `.venv`), `PORT` (padrão 8501), `UFS` para limitar a coleta e a reconciliação de 2026 (por exemplo, `make reconcile-2026 UFS=ac,rr`) e `IMAGE` (padrão `dataurnas-br`).

### Painel

```bash
python scripts/build_db.py          # cria data/db/eleicoes_2022.duckdb a partir dos Parquet
dataurnas dashboard                 # ou: streamlit run src/dataurnas/dashboard/app.py
```

Acesse `http://localhost:8501`. Se o banco ainda não existir, o painel o constrói na primeira execução.

### Linha de comando

```bash
# Download (API do TSE). Os arquivos de urna de 2022 saíram da API (HTTP 404)
# e a CLI recusa 2026: veja a nota abaixo do bloco
dataurnas download list                                  # eleições disponíveis
dataurnas download info df                               # municípios e seções de uma UF
dataurnas download state df --max-secoes 50 --tipo bu --tipo logjez
dataurnas download sample --estados ac,df,rs --secoes 20

# Análise de arquivos e seções
dataurnas analyze bu caminho/arquivo.bu
dataurnas analyze log caminho/arquivo.logjez
dataurnas analyze hashes caminho/da/secao
dataurnas analyze section caminho/da/secao
dataurnas analyze batch --uf df --hashes -o resultado.json

# Banco de dados
dataurnas db build [--incremental] [--batch-size 500]
dataurnas db stats
```

Use `dataurnas --help` ou `dataurnas <comando> --help` para todas as opções. O download completo de 2022 ocupa cerca de 181 GB.

> A API de resultados não serve mais os arquivos de urna de 2022 (HTTP 404); eles continuam nos pacotes por UF do portal de dados abertos ([integridade de 2022](docs/integridade-2022.md)). Para 2026, use os scripts de `scripts/ele2026/`: a CLI recusa 2026 para não misturar as duas eleições na mesma pasta e no mesmo banco.

Concorrência e taxa de requisições do downloader têm padrão conservador e podem ser ajustadas por ambiente:

| Variável | Padrão | Efeito |
|---|---:|---|
| `DATAURNAS_MAX_CONCURRENT` | 50 | Downloads simultâneos |
| `DATAURNAS_RATE_LIMIT` | 200 | Requisições por segundo |

### Eleições 2026

```bash
# com os dados que já vêm no repositório: soma dos BUs x resultado oficial, as 27 UFs e o exterior
python scripts/ele2026/reconcile.py                      # 1º turno
python scripts/ele2026/reconcile.py --turno 2            # 2º turno

# coletando de novo do TSE; use outra pasta: a padrão guarda as tabelas nacionais do repositório
python scripts/ele2026/fetch_resultados.py --saida coleta        # BR, UFs e municípios
python scripts/ele2026/fetch_secoes.py --ufs ac --saida coleta   # BU por seção, com checkpoint e retomada
python scripts/ele2026/reconcile.py --ufs ac --base coleta
```

`reconcile.py` termina com código 1 quando encontra divergência.

### Testes e qualidade

```bash
ruff check .        # ou: make lint
pytest -q           # ou: make test
```

Os testes usam fixtures sintéticas e poucas amostras públicas, e não dependem dos dados brutos.

---

## Deploy

O painel roda no [Hugging Face Spaces](https://huggingface.co/spaces/alissonlinneker/dataurnas-br) com o SDK Docker. O `Dockerfile` instala as dependências, copia código, especificações e Parquet, constrói o DuckDB durante o build e expõe a porta 7860.

O workflow `.github/workflows/deploy-hf.yml` roda a CI e, se ela passar, publica cada push na `main` no Space, com os Parquet em Git LFS. Configuração única no GitHub (**Settings > Secrets and variables > Actions**):

- secret `HF_TOKEN` (token de escrita do Hugging Face);
- variables `HF_USERNAME` e `SPACE_NAME`.

Para rodar a imagem localmente:

```bash
docker build -t dataurnas-br .
docker run --rm -p 7860:7860 dataurnas-br
```

---

## Estrutura do projeto

```
DataUrnas-BR/
├── Makefile                   # Atalhos: install, lint, test, build-db, dashboard, 2026, Docker
├── Dockerfile                 # Imagem do painel (Hugging Face Spaces)
├── data/parquet/              # Dados distribuídos (2022 na raiz, 2026 em 2026/)
├── data/certificados/         # Certificados públicos das autoridades e exemplos de urna
├── data/hashes-tse-2026/      # As 32 listas oficiais de hashes do software
├── docs/
│   ├── README.md              # Índice da documentação
│   ├── metodologia.md         # Verificações, códigos, limiares e índice de confiança
│   ├── arquitetura.md         # Módulos, fluxo de uma seção, banco e deploy
│   ├── dados-2026.md          # Arquivos e esquemas de 2026
│   ├── faq.md                 # Perguntas frequentes
│   ├── veredicto-auditoria-2026.md  # Veredicto da auditoria de 2026 (dois turnos)
│   ├── *-2026.md              # Relatórios de cada verificação de 2026
│   ├── assets/                # Banner, gráficos SVG e telas/ (capturas do painel)
│   └── fontes-oficiais/       # Documentos do TSE usados como prova, com SHA-256
├── spec/v1, spec/v2           # Especificações ASN.1 oficiais (2022 e 2024 em diante)
├── scripts/
│   ├── build_db.py            # Constrói o DuckDB a partir dos Parquet
│   ├── download_*.py          # Downloads completos de 2022
│   ├── rebuild_*.py           # Recompilação a partir dos dados brutos
│   ├── ele2022/               # Integridade e certificados de 2022
│   ├── ele2026/               # Coleta, reconciliação e auditoria de 2026 (dois turnos)
│   ├── externo/               # Confronto com boletins impressos lidos por QR Code
│   ├── historico/             # Viradas em eleições anteriores
│   ├── ch/                    # Banco ClickHouse das versões de 2026
│   └── docs/                  # Geração das ilustrações e capturas de tela do README
├── src/dataurnas/
│   ├── cli.py                 # Interface de linha de comando (Click)
│   ├── config.py              # Constantes: API, UFs, eleições
│   ├── models.py              # Modelos de domínio
│   ├── downloader/            # Cliente HTTP, navegação da API, orquestração
│   ├── parsers/               # BU, RDV, log, assinatura e imagem do BU
│   ├── analyzer/              # Integridade, log, estatística, lote, fusos
│   ├── database/              # DuckDB e montagem de linhas
│   └── dashboard/             # Painel Streamlit (páginas, componentes, análises SQL)
└── tests/                     # Testes com fixtures sintéticas e poucas amostras públicas
```

---

## Documentação

| Documento | Conteúdo |
|---|---|
| [docs/README.md](docs/README.md) | Índice de toda a documentação |
| [Metodologia](docs/metodologia.md) | Arquivos da urna, verificações, códigos com severidade e limiares, índice de confiança e reconciliação de 2026 |
| [Arquitetura](docs/arquitetura.md) | Módulos, scripts, fluxo de uma seção, banco de dados e deploy |
| [Dados de 2026](docs/dados-2026.md) | Arquivos Parquet de 2026, forma de coleta, totais oficiais, nulos técnicos e esquemas |
| [Perguntas frequentes](docs/faq.md) | O que o projeto prova e não prova, como reproduzir, BU x RDV, nulos técnicos e cobertura |
| [Relatório de integridade de 2026](docs/relatorio-integridade-2026.md) | Hashes, assinaturas, auditoria por grupo de leitura, certificados e conferência manual de uma seção |
| [Investigação das seções "Recebida"](docs/investigacao-secoes-recebidas-2026.md) | Seções republicadas entre 05 e 07/10/2026 e imagens do BU indisponíveis |
| [Integridade de 2022](docs/integridade-2022.md) | Hashes, assinaturas e cadeia de certificados de 2022 (1º e 2º turnos) e arquivos assinados ausentes do pacote do TSE |
| [Investigação log x BU (2026)](docs/investigacao-log-bu-2026.md) | Seções em que a contagem de votos no log difere do BU: causas, correções do leitor e casos encaminhados ao TSE |
| [Confronto com fontes externas](docs/confronto-fontes-externas.md) | BUs do TSE confrontados com leituras independentes do QR Code dos boletins impressos |
| [Ocorrências para o TSE](docs/relatorio-tse-ocorrencias-2026.md) | Pontos de publicação, de certificação e de log a esclarecer com o TSE |
| [Veredicto da auditoria 2026](docs/veredicto-auditoria-2026.md) | Veredicto dos dois turnos de 2026: 33 verificações, limites e 13 pendências para o TSE |
| [RDV x BU x log (2026)](docs/rdv-log-2026.md) | RDV, BU e log eleitor a eleitor nos dois turnos e recontagem nacional do RDV do 2º turno |
| [Certificados do 2º turno](docs/certificados-2turno-2026.md) | Assinaturas de todos os arquivos e cadeia de certificados nas 499.207 seções do 2º turno |
| [Regras da AC URNA](docs/regras-ac-urna-2026.md) | O que a norma do TSE mandava fazer com o certificado e o que ocorreu, item por item |
| [Fontes oficiais](docs/fontes-oficiais/README.md) | Cópias dos documentos do TSE usados como prova, com endereço, data e SHA-256 |
| [Alerta: falhas de controle](docs/falhas-de-controle-2026.md) | Dezesseis falhas com evidência, gravidade e limite, o prazo para agir e o que o TSE diz sobre criptografia pós-quântica |
| [O certificado vencido, explicado](docs/certificado-vencido-explicado.md) | Para leigos: para que serve, o que funciona com ele vencido, o que se perde, possibilidades e teste para repetir |
| [Documentos oficiais](docs/documentos-oficiais-2026.md) | O que contratos, relatórios e respostas de órgãos públicos mostram sobre os controles, com o que provam e o que não provam |
| [Resposta ao TSE sobre o certificado](docs/resposta-tse-certificado-2026.md) | O que o TSE publicou, ponto a ponto, e o que ainda não respondeu |
| [Limites de detecção](docs/limites-deteccao-2026.md) | Quais formatos de alteração os testes estatísticos enxergam, a partir de quantos votos, e quais nenhum enxerga |
| [Roteiro do 2º turno](docs/roteiro-2turno-2026.md) | Como a coleta do 2º turno foi feita e como repetir |
| [Certificado vencido da AC URNA](docs/ac-urna-vencida-2026.md) | Alcance do certificado vencido, emissões após o vencimento, efeito no voto e urnas trituradas |
| [Testes públicos de segurança](docs/testes-publicos-seguranca.md) | O que os editais de 2016 a 2025 excluem, a recomendação não atendida e os modelos de urna que ficaram de fora |
| [Teste de Integridade: relatórios do TCU](docs/teste-integridade-tcu-2026.md) | Leitura dos 54 relatórios: divergências, casos sem explicação, digital errada aceita e horários |
| [Cenários de inversão](docs/cenarios-inversao-2026.md) | O 22 pode ter ganhado? Simulações de troca e de criação de votos, nos dois sentidos, com o que foi descartado e o que não dá para descartar |
| [Reconferência de dezembro](docs/reconferencia-dezembro-2026.md) | Os arquivos mudaram? O projeto leu errado? Recontagem com segundo leitor, totais e pacotes comparados de novo |
| [Pedidos ao TSE (LAI)](docs/pedidos-lai-tse-2026.md) | Textos prontos de acesso à informação e de representação ao Ministério Público Eleitoral, com prazo em 07/01/2027 |
| [Consistência dos BUs (2026)](docs/auditoria-consistencia-bu-2026.md) | Valores impossíveis, somas, repetições e horários nos BUs dos dois turnos |
| [Verificações externas do 2º turno](docs/verificacoes-externas-2turno-2026.md) | Teste de integridade, hashes, BU impresso, código-fonte e linha do tempo da totalização |
| [Prorrogação da votação](docs/prorrogacao-votacao-2turno-2026.md) | Fontes primárias sobre a prorrogação até 19h no 2º turno |
| [Encerramento tardio](docs/encerramento-tardio-2turno-2026.md) | Seções encerradas depois das 17h, votos depois das 17h e cenários de impacto na margem |
| [Viradas entre turnos](docs/viradas-1t-2t-2026.md) | Viradas de liderança por seção em 2026 contra o modelo de 2022 |
| [Ordem de envio](docs/ordem-de-envio-viradas-2022-2026.md) | Ordem de chegada das seções e a "virada" da curva acumulada em 2022 e 2026 |
| [Virada de 2026 e probabilidades](docs/virada-2026-probabilidades.md) | Aritmética da virada, base histórica de 2º turnos, pesquisas, transferências, simulação de fraude e eleitorado x população |
| [Chegada dos BUs](docs/chegada-bus-2026.md) | Ordem e horário de chegada dos BUs à totalização e o voto de cada seção |
| [Pacote nacional: imagem do BU e logs](docs/pacote-nacional-imgbu-logs-2026.md) | Imagem do BU x BU e log eleitor a eleitor x BU em todas as seções dos dois turnos |
| [Zerésima](docs/zeresima-2026.md) | Zerésima de cada urna nos dois turnos: presença, horário e ordem em relação ao primeiro voto |
| [Coerência entre cargos](docs/coerencia-cargos-2026.md) | Todos os cargos de cada BU do 1º turno, Presidente x Governador no 2º turno e voto dividido, com 2022 de controle |
| [Seções tardias do PR](docs/pr-secoes-tardias-1t-2026.md) | Por que as últimas seções do 1º turno aparecem recebidas em 07/10 |
| [Republicação do pacote do MA](docs/ma-republicacao-2026.md) | O que mudou no zip do MA 1º turno republicado em 03/11 |
| [Encerramento x voto](docs/encerramento-minuto-t2-2026.md) | Conferência da alegação de que urnas encerradas depois das 17:01 desviaram votos |
| [Acervo dos BUs assinados de 2026](docs/acervo-bu-2026.md) | Cópia datada de todos os BUs dos dois turnos, com o hash e a assinatura de cada um, para provar o que o TSE publicou |
| [Cadeia de confiança 2026](docs/cadeia-de-confianca-2026.md) | Software, assinaturas e limites do que é verificável sem código-fonte e compilação reproduzível |
| [Mapa de verificações](docs/mapa-verificacoes-2026.md) | O que foi feito, o que falta e o que depende do TSE |
| [Forense estatística](docs/forense-estatistica-2026.md) | Impressão digital eleitoral, dígitos, swing, transferência, dispersão e comparecimento, com 2022 de controle |
| [Efeito da urna](docs/efeito-urna-2026.md) | Modelo, troca, recarga, reserva e contingência de urna e o voto |
| [Biometria 1º x 2º turno](docs/biometria-1t-2t-2026.md) | Habilitação por biometria no BU e no log e teste de votos inseridos sem digital |
| [GEDAI do 2º turno](docs/gedai-2turno-2026.md) | Logs de preparação GEDAI-UE e códigos de carga x BUs |
| [Liberação manual sem mesário identificado](docs/liberacao-manual-nacional-2026.md) | Amostra de 5.000 seções por turno: quantas liberações o log não atribui a ninguém, e a relação com o voto |
| [Inventário dos dados abertos de 2026](docs/inventario-dados-abertos-2026.md) | Lista datada dos 946 arquivos do TSE, para mostrar no futuro o que saiu do ar ou mudou |
| [Dados abertos x BU](docs/confronto-dados-abertos-2026.md) | Produtos do portal de dados abertos e correspondências urna x seção confrontados com os BUs |
| [Hash do software da urna](docs/hash-software-urna-2026.md) | O que os arquivos públicos permitem verificar sobre o software e as listas oficiais de hashes |
| [JWS da totalização](docs/jws-totalizacao-2026.md) | Assinatura dos resultados divulgados e confronto com a soma dos BUs |
| [Banco ClickHouse](docs/banco-clickhouse.md) | Banco das versões coletadas de 2026, com 2022 ao lado (desativado; registro e scripts) |

---

## Fontes de dados e legislação

### Fontes

- [Resultados do TSE](https://resultados.tse.jus.br/oficial/): arquivos de urna e resultados agregados.
- [Portal de Dados Abertos do TSE](https://dadosabertos.tse.jus.br/): dados complementares.
- [Segurança da urna eletrônica](https://www.tse.jus.br/eleicoes/urna-eletronica/seguranca-da-urna): documentação dos formatos e mecanismos de auditoria.

### Legislação

| Norma | Aspecto |
|---|---|
| Lei 9.504/1997, art. 59 | Votação eletrônica e assinatura digital dos arquivos |
| Lei 9.504/1997, art. 59-A | Impressão do registro do voto (declarado inconstitucional pelo STF na ADI 5889, sem aplicação) |
| Lei 9.504/1997, art. 66 | Fiscalização por partidos e coligações |
| Lei 10.740/2003 | Registro Digital do Voto |
| Código Eleitoral, art. 153 | Encerramento da votação |
| Resolução TSE 23.673/2021 | Fiscalização e auditoria do sistema eletrônico, com o Teste de Integridade (alterada pela 23.758/2026) |
| Resolução TSE 23.444/2015 | Teste Público de Segurança |
| Resolução TSE 23.673/2021, arts. 51 e 52 | Verificação depois da eleição, a pedido de entidade fiscalizadora, até 07/01/2027 (calendário da Resolução TSE 23.760/2026) |
| Resolução TSE 23.673/2021, arts. 46 e 48 | Cópias de logs e arquivos com cadeia de custódia, a pedido de entidade fiscalizadora, até 12/01/2027 |
| Norma da AC URNA (DPC, versão 1.1) | Troca de chaves, validade e bloqueio de certificados ([cópia e análise](docs/regras-ac-urna-2026.md)) |
| Resolução TSE 23.751/2026, art. 272 | Urnas e mídias lacradas até 12/01/2027 |
| Lei 12.527/2011 | Acesso à informação |

---

## Limitações

- O projeto trabalha **somente com os arquivos públicos**. Ele não tem acesso às urnas, ao código-fonte compilado nem às chaves privadas. Por isso não verifica qual software rodou em cada urna: nenhum arquivo público por seção traz o hash dos programas, e a ligação com a lista lacrada só existe nas verificações por amostragem do TSE, cujos relatórios não localizamos publicados. A cadeia de certificados das urnas fecha até a raiz desde 26/12/2026 ([resultado](docs/regras-ac-urna-2026.md#o-que-confere)); isso prova quem assinou, não qual programa rodou. A assinatura de software (CEPESC) não é verificada, porque a chave pública não é divulgada.
- Uma ocorrência é um **indicador para investigação**, não uma conclusão. Reinícios, horários e proporções atípicas costumam ter explicação operacional.
- Testes estatísticos como Benford têm alcance limitado em dados eleitorais, cuja distribuição depende do tamanho das seções. Por isso o projeto usa medidas de efeito (V de Cramér) além do p-valor.
- No 1º turno de 2026, a validação da cadeia de certificados foi feita numa amostra determinística de 5% das seções; no 2º, em todas as 499.207. A coerência dos certificados (unicidade, CN e emissor por modelo) cobre todas. Um RDV e 2.658 imagens do BU não estavam no site de resultados em outubro; os pacotes nacionais, republicados em 22/10 e 03/11, trazem todos, e eles conferem com o BU.
- Seções cujo BU não pôde ser decodificado (E02) ficam fora dos totais e são listadas para conferência.
- A base de 2022 foi compilada sem conferência de hashes, feita depois à parte (nenhum divergente). O resultado dessa conferência já vem registrado na base e entra no índice de confiança; um banco gerado antes de 15/10/2026 precisa ser refeito com `make build-db`. Em 2022 a cadeia de certificados foi validada numa amostra de 5% e o RDV não é recontado.
- Testes que comparam grupos de urnas (modelo, troca, região, 2022) não detectam uma alteração aplicada igualmente a todas as urnas; a proteção contra ela é o Teste de Integridade: o TSE mantém [página com relatórios dos dois turnos](https://www.tse.jus.br/eleicoes/eleicoes-2026-content/testes-de-integridade-relatorios-referentes-aos-1o-e-2o-turnos), [lidos por este projeto em 19/12/2026](docs/teste-integridade-tcu-2026.md): ao menos 82 urnas com divergência no 1º turno e 38 no 2º, quase todas atribuídas a erro de digitação, e 4 sem explicação concluída.
- Em 2026 o RDV é decodificado e recontado em todas as seções dos dois turnos; nas seções apuradas no Sistema de Apuração o RDV é gerado pelo próprio sistema, e a conferência com o BU não é independente. Em 2022 o RDV ainda não é recontado. A imagem do BU foi lida e comparada com o BU em todas as seções.
- Os códigos E01, E02 e E03 foram introduzidos na versão 0.2.0; os Parquet de 2022 distribuídos foram compilados antes deles e só passam a refleti-los após uma recompilação a partir dos dados brutos. O mesmo vale para o fuso de Fernando de Noronha.

---

## Status do projeto e roadmap

| Item | Situação |
|---|---|
| 2022, Presidente, 1º e 2º turnos: BU, log e assinatura por seção | Concluído |
| 2026, Presidente, 1º turno: resultado oficial agregado (Brasil, UFs, exterior e municípios) | Concluído |
| 2026, Presidente, 1º turno: BU por seção e reconciliação com o oficial | Concluído (diferença zero nas 28 UFs) |
| 2026, 1º turno: integridade dos arquivos (SHA-512 e assinatura de cada urna) | Concluído (0 divergentes em 1.497.620; 0 assinaturas inválidas) |
| 2026, 1º turno: auditoria do BU e do log por grupo de leitura | Concluído (nenhuma ocorrência do grupo 1) |
| 2026, 1º turno: coerência dos certificados das urnas | Concluído (todas as seções) |
| 2026, 1º turno: validação da cadeia de certificados até a AC intermediária | Concluído na amostra de 5%, sorteio determinístico |
| 2026, 1º turno: catálogo de hashes por arquivo | Publicado nos anexos da [v0.2.1](https://github.com/alissonlinneker/DataUrnas-BR/releases/tag/v0.2.1) |
| 2022, 1º e 2º turnos: integridade dos arquivos (SHA-512 e assinatura de cada urna) | Concluído (0 divergentes em 3.776.042; 0 assinaturas inválidas) |
| 2022: validação da cadeia de certificados até a AC intermediária | Concluído na amostra de 5% (47.230 seções) |
| Cadeia de certificados até a raiz | Concluído em 26/12/2026: seis autoridades e seis listas de bloqueio com assinatura válida ([resultado](docs/regras-ac-urna-2026.md#o-que-confere)) |
| 2026, 1º turno: recontagem voto a voto do RDV contra o BU de cada seção | Concluído (0 divergências em 499.206 seções) |
| 2026, 1º turno: confronto com leituras independentes do QR Code (CMInd) | Concluído (38 de 38 conferem) |
| 2026, Presidente, 2º turno: resultado oficial e BU por seção, com coleta versionada | Concluído (soma dos BUs igual ao oficial; 0 arquivos alterados em 8 voltas) |
| 2026, 2º turno: assinaturas e certificados de todas as seções | Concluído (5.487.289 assinaturas válidas; 0 inválidas) |
| 2026, 2º turno: recontagem nacional do RDV | Concluído (0 divergências em 499.205 seções) |
| 2026, dois turnos: consistência, log, encerramento tardio, viradas, forense, efeito da urna, biometria, GEDAI, dados abertos, hashes do software e JWS | Concluído ([veredicto](docs/veredicto-auditoria-2026.md)) |
| 2026, dois turnos: recontagem com segundo leitor e totais baixados de novo | Concluído em 19/12 ([reconferência](docs/reconferencia-dezembro-2026.md)) |
| 2026: relatórios do TCU, testes públicos de segurança e cenários de inversão | Concluído em 19/12 |
| 2026: respostas do TSE aos pedidos de informação | Um pedido enviado em 19/12, com parte dos pontos; aguardando ([textos prontos](docs/pedidos-lai-tse-2026.md)) |
| 2026: verificação ou perícia em urnas e software | Depende de pedido de entidade fiscalizadora até 07/01/2027; lacres obrigatórios até 12/01/2027 |
| 2026, 2º turno: confronto com BUs impressos lidos pelo QR Code | Próxima verificação independente |
| Recontagem pelo RDV em 2022 | Futuro |

As mudanças de cada versão ficam no [CHANGELOG](CHANGELOG.md).

---

## Como citar

Use o botão **Cite this repository** do GitHub (gerado a partir de [CITATION.cff](CITATION.cff)) ou:

A versão 0.4.0, de 27/12/2026, é a primeira com as 16 falhas de controle; a 0.3.0 é anterior ao alerta. Para citar um número atual, use o link permanente do arquivo no GitHub (tecla `y`), que fixa o commit, e a data de acesso.

```bibtex
@software{linneker_dataurnas_br,
  author  = {Linneker, Alisson},
  title   = {DataUrnas-BR: auditoria independente dos arquivos públicos da urna eletrônica},
  year    = {2026},
  version = {0.4.0},
  url     = {https://github.com/alissonlinneker/DataUrnas-BR},
  license = {MIT}
}
```

---

## Contribuindo

Contribuições são bem-vindas. Leia o [guia de contribuição](CONTRIBUTING.md) e o [código de conduta](CODE_OF_CONDUCT.md). Vulnerabilidades devem ser reportadas conforme a [política de segurança](SECURITY.md). As mudanças de cada versão estão no [CHANGELOG](CHANGELOG.md).

### Como regenerar as ilustrações

Os gráficos deste README são SVG gerados a partir dos Parquet em `data/parquet/`, sem bibliotecas de gráficos; as telas do painel são capturadas com o `chrome-headless-shell` do cache do Playwright.

```bash
python scripts/docs/gerar_ilustracoes.py     # docs/assets/*.svg (use --png DIR para conferir em PNG)
python scripts/docs/capturar_telas.py        # docs/assets/telas/*.png (sobe o painel numa porta livre)
```

O segundo script encerra o painel e o navegador ao final e remove os metadados dos PNG. Rode os dois de novo sempre que os dados mudarem.

---

## Licença

[MIT](LICENSE) © 2026 Alisson Linneker. Os dados eleitorais são públicos e pertencem ao TSE.
