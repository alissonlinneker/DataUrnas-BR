# Fontes oficiais

Cópias dos documentos do TSE e da Justiça Eleitoral que servem de prova neste projeto. Foram guardadas porque páginas e arquivos podem mudar ou sair do ar.

- **Origem:** baixados dos endereços oficiais em 26 e 27/12/2026 (horário de Brasília), sem nenhuma alteração. Dois saíram do Internet Archive, porque o endereço original dava erro 404 (estão indicados). Os metadados originais foram mantidos de propósito, porque datas fazem parte da prova.
- **Conferência:** `shasum -a 256 -c SHA256SUMS`, dentro desta pasta. O teste automático do projeto falha se um byte mudar.
- **Registro completo:** [`registro.json`](registro.json), com endereço, data informada pelo servidor, data da coleta, tamanho e SHA-256.
- **Limite:** a cópia prova o que o servidor entregou naquele momento, segundo este projeto. Ela não tem carimbo de tempo de terceiro. Para uso em processo, peça ata notarial ou o documento ao próprio TSE.

Os dois arquivos do Pregão 90005/2026 vieram de um pacote ZIP: o registro informa o nome dentro dele e o SHA-256 do pacote.

A coluna "data no servidor" está em horário de Brasília. É a informada pelo servidor do TSE e pode ser a de uma cópia do arquivo.

## Autoridades certificadoras

Regras e listas de bloqueio das autoridades que reconhecem as urnas. Análise: [o TSE seguiu as próprias regras?](../regras-ac-urna-2026.md)

| Documento | O que prova | Data no servidor | Original |
|---|---|---|---|
| [Regras da AC URNA v1 (UE2009 a UE2015), versão 1.1](autoridades-certificadoras/DPC-PC-ACURNA.pdf) | **5.6 (p. 25):** novas chaves três meses antes de vencer. **6.3.2 (p. 29 e 30):** chave usada só na validade, regra para conferir assinaturas e a exceção. **4.5.2 (p. 17):** "validade estendida e excepcional". **4.9.1 (p. 19):** bloqueio quando a placa-mãe sai para manutenção. **9.12.2 (p. 37):** aviso de versões novas | 03/10/2026 18h13 | [TSE](https://acurna.tse.jus.br/dpc/DPC-PC-ACURNA.PDF) |
| [Regras da AC RAIZ UE, versão 1.0, de 2016](autoridades-certificadoras/DPC-PC-ACRAIZUE.pdf) | **5.6 (p. 25)** e **6.3.2 (p. 29):** mesmo texto da AC URNA, **sem a exceção** | 04/10/2026 11h06 | [TSE](https://acurna.tse.jus.br/dpc/DPC-PC-ACRAIZUE.PDF) |
| [Regras da AC RAIZ UE v2, versão 1.0](autoridades-certificadoras/DPC-PC-ACRAIZUEV2.pdf) | **6.3.2 (p. 27):** exceção só "por deliberação formal e por prazo determinado". Gerada em 24/11/2026 | 24/11/2026 20h05 | [TSE](https://acurna.tse.jus.br/dpc/DPC-PC-ACRAIZUEV2.PDF) |
| [Regras da AC URNA v2, versão 1.0](autoridades-certificadoras/DPC-PC-ACURNAV2.pdf) | **6.3.2:** exceção só "por deliberação formal e por prazo determinado" | 24/11/2026 19h37 | [TSE](https://acurnav2.tse.jus.br/dpc/DPC-PC-ACURNAV2.PDF) |
| [Regras da AC UE2020, versão 1.0](autoridades-certificadoras/DPC-PC-ACUE2020.pdf) | **6.3.2:** a mesma exigência; certificado não pode passar da validade da autoridade. **Tabela 4:** número de série aleatório | 24/11/2026 19h38 | [TSE](https://acue2020.tse.jus.br/dpc/DPC-PC-ACUE2020.PDF) |
| [Regras da AC UE2022, versão 1.0](autoridades-certificadoras/DPC-PC-ACUE2022.pdf) | As mesmas da AC UE2020 | 24/11/2026 19h39 | [TSE](https://acue2022.tse.jus.br/dpc/DPC-PC-ACUE2022.PDF) |
| [Página oficial das autoridades certificadoras](autoridades-certificadoras/pagina-autoridade-certificadora-tse.html) | Oferece a AC URNA vencida e não informa versões nem datas das normas | 24/11/2026 20h13 | [TSE](https://acurna.tse.jus.br/index.html) |
| [Lista de certificados bloqueados da AC RAIZ UE, nº 16](autoridades-certificadoras/acraizue.crl) | **Vencida desde 03/11/2024.** Vazia | 10/09/2026 16h52 | [TSE](https://acurna.tse.jus.br/lcr/acraizue.crl) |
| [Lista da AC RAIZ UE v2, nº 3](autoridades-certificadoras/acraizuev2.crl) | Vazia | 29/09/2026 09h33 | [TSE](https://acurna.tse.jus.br/lcr/acraizuev2.crl) |
| [Lista de certificados bloqueados da AC URNA, nº 17](autoridades-certificadoras/acurna.crl) | Assinada em 27/09/2026, após o vencimento. Três bloqueios, de 16/05/2025 | 29/09/2026 09h33 | [TSE](https://acurna.tse.jus.br/lcr/acurna.crl) |
| [Lista da AC URNA v2, nº 3](autoridades-certificadoras/acurnav2.crl) | Vazia | 29/09/2026 12h09 | [TSE](https://acurnav2.tse.jus.br/lcr/acurnav2.crl) |
| [Lista da AC UE2020, nº 5](autoridades-certificadoras/acue2020.crl) | Vazia | 29/09/2026 12h11 | [TSE](https://acue2020.tse.jus.br/lcr/acue2020.crl) |
| [Lista da AC UE2022, nº 4](autoridades-certificadoras/acue2022.crl) | Vazia | 29/09/2026 12h12 | [TSE](https://acue2022.tse.jus.br/lcr/acue2022.crl) |
| [Certificado da AC RAIZ UE](autoridades-certificadoras/acraizue.crt) | Raiz das UE2009 a UE2015. Vale até 17/07/2028 | 02/10/2026 14h26 | [TSE](https://acurna.tse.jus.br/crt/acraizue.crt) |
| [Certificado da AC URNA](autoridades-certificadoras/acurna.crt) | **Venceu em 18/07/2026.** É o mesmo que o projeto já tinha | 02/10/2026 14h26 | [TSE](https://acurna.tse.jus.br/crt/acurna.crt) |
| [Certificado da AC RAIZ UE v2](autoridades-certificadoras/acraizuev2.crt) | Mesmo SHA-512 publicado na lacração | 02/10/2026 14h26 | [TSE](https://acurna.tse.jus.br/crt/acraizuev2.crt) |
| [Certificado da AC URNA v2](autoridades-certificadoras/acurnav2.crt) | Mesmo SHA-512 publicado na lacração | 02/10/2026 14h26 | [TSE](https://acurna.tse.jus.br/crt/acurnav2.crt) |
| [Certificado da AC UE2020](autoridades-certificadoras/acue2020.crt) | Vale até 01/07/2037 | 02/10/2026 14h26 | [TSE](https://acurna.tse.jus.br/crt/acue2020.crt) |
| [Certificado da AC UE2022](autoridades-certificadoras/acue2022.crt) | Vale até 24/02/2039 | 02/10/2026 14h26 | [TSE](https://acurna.tse.jus.br/crt/acue2022.crt) |

## Numeração do SEI

Atos do TSE que mostram a ordem dos números no sistema de processos do tribunal. Servem para delimitar a data do Parecer CTTI nº 388, SEI 3756469. Análise: [o parecer foi criado depois do vencimento](../regras-ac-urna-2026.md#o-parecer-foi-criado-depois-do-vencimento).

Foram baixados do [SinTSE](https://sintse.tse.jus.br/), a seleção de matérias da Seção de Legislação do TSE, em 27/12/2026. Os cinco primeiros têm uma ou mais páginas do Diário da Justiça Eletrônico, que podem trazer outros atos.

| Documento | O que prova | Original |
|---|---|---|
| [Portaria 433](numeracao-sei/portaria-tse-433-2026-sei-3689574-3689592.pdf) | SEI 3689574 assinado em 15/07/2026, às 10h50 | [SinTSE](https://sintse.tse.jus.br/documentos/2026/Jul/16/diario-da-justica-eletronico-tse/portaria-no-433-de-14-de-julho-de-2026-designacao-paula-christina-batista-dos-santos-substituicao) |
| [Portaria 452](numeracao-sei/portaria-tse-452-2026-sei-3699702.pdf) | SEI 3699702 assinado em 22/07/2026, às 15h41 | [SinTSE](https://sintse.tse.jus.br/documentos/2026/Jul/23/diario-da-justica-eletronico-tse/portaria-no-452-de-21-de-julho-de-2026-designacoes-substituicao-chefe-da-secao-de-museu-fc6) |
| [Portaria 499](numeracao-sei/portaria-tse-499-2026-sei-3723332.pdf) | SEI 3723332 assinado em 07/08/2026, às 17h31 | [SinTSE](https://sintse.tse.jus.br/documentos/2026/Ago/13/diario-da-justica-eletronico-tse/portaria-no-499-de-7-de-agosto-de-2026-designacoes-substituicao-chefe-da-secao-de-biblioteca-fc6) |
| [Portaria 567](numeracao-sei/portaria-tse-567-2026-sei-3753180.pdf) | SEI 3753180 assinado em 31/08/2026, às 17h24 | [SinTSE](https://sintse.tse.jus.br/documentos/2026/Set/1/diario-da-justica-eletronico-tse/portaria-no-567-de-28-de-agosto-de-2026-revoga-a-portaria-tse-no-114-de-18-de-marco-de-2026) |
| [Portaria 619](numeracao-sei/portaria-tse-619-2026-sei-3779624.pdf) | SEI 3779624 assinado em 15/09/2026, às 15h55 | [SinTSE](https://sintse.tse.jus.br/documentos/2026/Set/16/diario-da-justica-eletronico-tse/portaria-no-619-de-14-de-setembro-de-2026-designacoes-substituicoes-secretaria-integrada-de-saude) |
| [Anexos da Resolução 23.775](numeracao-sei/anexos-resolucao-23775-2026-sei-3750964.pdf) | SEI 3750964, em arquivo gerado em 27/08/2026, às 17h07 (metadado do PDF) | [SinTSE](https://sintse.tse.jus.br/documentos/2026/Set/14/diario-da-justica-eletronico-tse/anexos-republicacao-resolucao-no-23-775-de-20-de-agosto-de-2026) |

## Comunicados da Justiça Eleitoral

| Documento | O que prova | Data no servidor | Original |
|---|---|---|---|
| [Checagem de 18/12/2026 sobre o certificado vencido](comunicados/fato-ou-boato-certificado-2026.html) | "foi uma decisão técnica deliberada do Tribunal"; "deliberada e divulgada antes do pleito". Análise: [resposta ponto a ponto](../resposta-tse-certificado-2026.md) | não informada | [TSE](https://www.justicaeleitoral.jus.br/fato-ou-boato/checagens/2026/e-mentira-que-data-do-certificado-digital-coloque-em-risco-a-seguranca-das-eleicoes) |
| [Checagem sobre as mídias de resultado](comunicados/fato-ou-boato-midias-2026.html) | Descreve a mídia como transporte de resultados. Análise: [falha 15](../falhas-de-controle-2026.md) | não informada | [TSE](https://www.justicaeleitoral.jus.br/fato-ou-boato/checagens/2026/e-falso-que-uso-de-midias-e-computadores-na-transmissao-dos-resultados-permita-manipular-votos) |

## Contratos e estudos técnicos

| Documento | O que prova | Data no servidor | Original |
|---|---|---|---|
| [Manutenção das UE2013 e UE2015: termo de referência](contratos/pregao-90005-2026-termo-de-referencia.pdf) | **Anexo IX (p. 35 a 37):** 1.412 reparos de placa-mãe de 2022 a outubro de 2024. **5.1.7.2 (p. 8):** informações para revogar certificados | não informada | [PNCP](https://pncp.gov.br/pncp-api/v1/orgaos/00509018000113/compras/2026/107/arquivos/1) |
| [Manutenção das UE2013 e UE2015: estudo técnico](contratos/pregao-90005-2026-estudo-tecnico-preliminar.html) | Previu o uso dos dois modelos em 2026, sem tratar do vencimento | não informada | [PNCP](https://pncp.gov.br/pncp-api/v1/orgaos/00509018000113/compras/2026/107/arquivos/1) |
| [Cofres de chaves da AC-Urna: demanda (SEI 2979893)](contratos/cofres-de-chaves-documento-de-demanda.pdf) | "consequências catastróficas". Análise: [documentos oficiais](../documentos-oficiais-2026.md) | não informada | [PNCP](https://pncp.gov.br/pncp-api/v1/orgaos/00509018000113/compras/2026/115/arquivos/2) |
| [Cofres de chaves da AC-Urna: estudo técnico (SEI 3203003)](contratos/cofres-de-chaves-estudo-tecnico-preliminar.pdf) | Equipamentos sem suporte desde 28/12/2024 | não informada | [PNCP](https://pncp.gov.br/pncp-api/v1/orgaos/00509018000113/compras/2026/115/arquivos/3) |

## Teste público de segurança

| Documento | O que prova | Data no servidor | Original |
|---|---|---|---|
| [Edital do teste de 2025, que vale para 2026](teste-publico/edital-teste-publico-2025.pdf) | **1.4, f:** só a UE2022. Análise: [testes públicos](../testes-publicos-seguranca.md) | 08/07/2026 01h07 | [TSE](https://www.tse.jus.br/eleicoes/arquivos/edital-2025) |
| [Relatório final da comissão avaliadora](teste-publico/relatorio-comissao-avaliadora-teste-publico-2025.pdf) | Resultado do teste de 2025 | 08/07/2026 01h07 | [TSE](https://www.tse.jus.br/eleicoes/arquivos/tpu-relatorio-final-da-comissao-avaliadora) |
| [Apresentação do TSE sobre a UE2015, de 2021](teste-publico/apresentacao-tse-tps-2021-hardware-ue2015.pdf) | **Slide 13:** a AC URNA acima das chaves que conferem o software. **Slides 16 a 18:** uso de cada chave | 19/04/2026 15h19 | [TSE](https://www.justicaeleitoral.jus.br/tps/arquivos/2021/apresentacao-7-tps-2021-cotel-urna-eletronica.pdf) |
| [Relatório final da comissão reguladora](teste-publico/relatorio-comissao-reguladora-teste-publico-2025.pdf) | Lista os 38 planos do teste de 2025, com 29 executados. O que trata da geração e do uso de chaves privadas no módulo de segurança consta como "Não executado": a investigadora desistiu, segundo o compêndio (p. 471) | 08/07/2026 01h07 | [TSE](https://www.tse.jus.br/eleicoes/arquivos/tse-relatorio-final-da-comissao-reguladora-2026) |
| [Compêndio do teste de 2023](teste-publico/compendio-teste-publico-2023.pdf) | Edital e relatórios: as UE2020 e UE2022 | 08/07/2026 01h07 | [TSE](https://www.tse.jus.br/eleicoes/arquivos/compendio-do-tps-digital) |
| [Relatório da comissão avaliadora de 2021](teste-publico/relatorio-comissao-avaliadora-teste-publico-2021.pdf) | "O TSE não atendeu esta recomendação", sobre incluir a geração de chaves | não informada | [404 em 26/12/2026](https://www.justicaeleitoral.jus.br/tps/arquivos/2021/tps-2021-relatorio-comissao-avaliadora.pdf); cópia do [Internet Archive](https://web.archive.org/web/20211216234458/https://www.justicaeleitoral.jus.br/tps/arquivos/2021/tps-2021-relatorio-comissao-avaliadora.pdf) |
| [Edital do teste de 2021](teste-publico/edital-teste-publico-2021.pdf) | **Art. 2º, § 2º, IX e XI:** exclui a geração de chaves e a compilação. Urna modelo 2015 | 19/04/2026 15h19 | [TSE](https://www.justicaeleitoral.jus.br/tps/arquivos/TPS-edital.pdf) |
| [Relatório da comissão avaliadora de 2019](teste-publico/relatorio-comissao-avaliadora-teste-publico-2019.pdf) | Recomenda ampliar o teste, com a geração de chaves | 19/04/2026 15h19 | [TSE](https://www.justicaeleitoral.jus.br/tps/arquivos/tps_2019_relatorio_final-atualizado_17_12_2019.pdf) |
| [Edital do teste de 2019](teste-publico/edital-teste-publico-2019.pdf) | **Art. 2º, § 2º, IX e XI:** exclui a geração de chaves e a compilação. Urna modelo 2015 | 19/04/2026 15h19 | [TSE](https://www.justicaeleitoral.jus.br/tps/arquivos/tps-edital-testes-seguranca-2019-atualizado-17-12-2019.pdf) |
| [Edital do teste de 2017](teste-publico/edital-teste-publico-2017.pdf) | **Art. 2º, § 2º, IX e XI:** exclui a geração de chaves e a compilação. Urna modelo 2015 | não informada | [404 em 26/12/2026](http://www.tse.jus.br/hotsites/teste-publico-seguranca-2017/arquivos/TPS-testes-publicos-seguranca-edital.pdf); cópia do [Internet Archive](https://web.archive.org/web/20180729055525/http://www.tse.jus.br/hotsites/teste-publico-seguranca-2017/arquivos/TPS-testes-publicos-seguranca-edital.pdf) |
| [Edital do teste de 2016](teste-publico/edital-teste-publico-2016.pdf) | **Art. 2º, § 2º, IX e XI:** exclui a geração de chaves e a compilação. Urna modelo 2013 | 19/04/2026 15h19 | [TSE](https://www.justicaeleitoral.jus.br/tps/arquivos/2016/Edital___Abertura_2015.pdf) |
| [Edital do teste de 2009](teste-publico/edital-teste-publico-2009.pdf) | Sem lista de exclusões | 19/04/2026 15h19 | [TSE](https://www.justicaeleitoral.jus.br/tps/arquivos/2009/Edital_Abertura_2009.pdf) |

Dois desses documentos não estavam mais no endereço original em 26/12/2026: o relatório de 2021 e o edital de 2017. Não achamos outro endereço oficial nem o motivo. As cópias vieram do Internet Archive, sem o cabeçalho que ele acrescenta às páginas.

O compêndio do teste de 2025 (118 MB) passa do limite de tamanho do GitHub e ficou só no [endereço do TSE](https://www.tse.jus.br/eleicoes/eleicoes-2026-content/arquivos/compendio-teste-publico-de-seguranca-dos-sistemas-eleitorais-de-2025-teste-publico-da-urna).

## Manuais e formatos

| Documento | O que prova | Data no servidor | Original |
|---|---|---|---|
| [Manual dos logs da urna](manuais/manual-log-do-ecossistema-2026.pdf) | Define ERRO e não traz "Problema ao desmontar a MR" | 21/10/2026 16h30 | [TSE](https://www.tse.jus.br/eleicoes/eleicoes-2026-content/arquivos/log-do-ecossistema) |
| [Formatos do boletim, do RDV e das assinaturas, com programas de leitura](manuais/formato-arquivos-bu-rdv-assinatura-2026.zip) | Traz a AC URNA já vencida e não confere a data | 21/10/2026 16h30 | [TSE](https://www.tse.jus.br/eleicoes/eleicoes-2026-content/arquivos/formato-arquivos-de-bu-rdv-e-assinatura-digital) |
| [Como conferir a assinatura dos resultados](manuais/manual-verificacao-jws-2026.pdf) | Análise: [JWS da totalização](../jws-totalizacao-2026.md) | 17/09/2026 15h41 | [TSE](https://www.tse.jus.br/eleicoes/eleicoes-2026-content/arquivos/divulgacao-de-resultados/manual-verificacao-jws) |
| [QR Code do boletim impresso](manuais/manual-qr-code-boletim-2026.pdf) | Formato do código lido pelo eleitor | 05/09/2026 17h29 | [TSE](https://www.tse.jus.br/eleicoes/eleicoes-2026-content/arquivos/manual-do-qr-code-no-boletim-de-urna) |

## Normas

Texto compilado do site do TSE. As páginas guardam o estilo do site só em parte.

| Documento | O que prova | Data no servidor | Original |
|---|---|---|---|
| [Res. 23.673/2021: fiscalização e auditoria](normas/resolucao-tse-23673-2021.html) | Arts. 6º, 10, 12, 15, 19, 22 a 25, 28, 29, 46, 48, 51, 52, 66, 66-J, 72, 78, 79, 81, 82 e 85-A | não informada | [TSE](https://www.tse.jus.br/legislacao/compilada/res/2021/resolucao-no-23-673-14-de-dezembro-de-2021) |
| [Res. 23.751/2026: atos gerais das eleições](normas/resolucao-tse-23751-2026.html) | Arts. 102, 105, 107 e 108: preparação e mídia do 2º turno. Art. 272: lacres | não informada | [TSE](https://www.tse.jus.br/legislacao/compilada/res/2026/resolucao-no-23-751-de-26-de-fevereiro-de-2026) |
| [Res. 23.760/2026: calendário eleitoral](normas/resolucao-tse-23760-2026.html) | 07, 12 e 13/01/2027 | não informada | [TSE](https://www.tse.jus.br/legislacao/compilada/res/2026/resolucao-no-23-760-de-2-de-marco-de-2026) |
| [Res. 23.444/2015: teste público](normas/resolucao-tse-23444-2015.html) | Art. 2º: o hardware da urna faz parte do objeto | não informada | [TSE](https://www.tse.jus.br/legislacao/compilada/res/2015/resolucao-no-23-444-de-30-de-abril-de-2015) |
| [Res. 23.763/2026: política de segurança da informação](normas/resolucao-tse-23763-2026.html) | Não trata da validade de certificados | não informada | [TSE](https://www.tse.jus.br/legislacao/compilada/res/2026/resolucao-no-23-763-de-9-de-junho-de-2026) |

## Guardados em outras pastas

- [32 listas oficiais de hash do software de 2026](../../data/hashes-tse-2026/), conferidas de novo em 26/12/2026: idênticas às publicadas em 04/09/2026.
- [Certificados das autoridades e exemplos de urnas](../../data/certificados/README.md).
- [Boletins assinados dos dois turnos](../acervo-bu-2026.md), em pacote próprio pelo tamanho.

## Citados e não copiados

- **Compêndio do teste público de 2025:** 118 MB, acima do limite por arquivo do GitHub. [Original no TSE](https://www.tse.jus.br/eleicoes/eleicoes-2026-content/arquivos/compendio-teste-publico-de-seguranca-dos-sistemas-eleitorais-de-2025-teste-publico-da-urna).
- **Notícias do TSE e dos tribunais regionais:** citadas com link e trecho curto, porque são textos jornalísticos, não atos oficiais.
- **Teste público de 2012 e relatório da comissão de 2017:** o edital de 2012 não foi localizado, e o relatório de 2017 ainda não foi guardado.
