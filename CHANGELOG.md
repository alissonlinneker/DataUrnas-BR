# Changelog

Todas as mudanças relevantes deste projeto são registradas aqui.

O formato segue o [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/) e o projeto adota o [Versionamento Semântico](https://semver.org/lang/pt-BR/).

## [Não publicado]

### Adicionado

- QR Code do papel igual ao da imagem oficial do boletim, caractere a caractere, nas duas seções que o projeto tem em papel (1º turno de 2026). As duas imagens oficiais entram como arquivos de teste, para o comando da issue #54.
- Falha 3, dado novo: o Parecer CTTI nº 388, que aprovou a norma com a exceção para o certificado vencido, foi criado entre 27/08 e 03/09/2026, de 40 a 47 dias depois do vencimento. A data vem da ordem dos números no sistema de processos do TSE. Antes dele, a autoridade vencida já tinha emitido ao menos 18 dos 54 certificados tardios.
- `docs/fontes-oficiais/numeracao-sei/`: seis atos do TSE que sustentam essa datação.
- Falha 15, dado novo: nas 212 seções em que o programa de votação falhou ao abrir, o erro da mídia tem sempre o código 19. O simulador publicado pelo TSE tem a mesma função e mostra que o número é a resposta do INIT, outro programa da urna. O significado do 19 segue sem confirmação e entrou no pedido de informação.
- Pedido 11 ao TSE: a regra que autorizava emitir certificados depois do vencimento e antes do parecer.

### Corrigido

- Base de 2022: as 18 seções de Fernando de Noronha passam a usar UTC-2; saem 18 ocorrências A04 falsas (total de 499.294 para 499.276) e os agregados do painel foram regerados.
- Teste público de 2025: o plano sobre geração e uso de chaves não foi executado porque a investigadora desistiu, depois de concluir que não era possível extrair as chaves. O motivo está no compêndio do TSE (p. 471); o texto antigo dizia só que a tabela não o informava.

## [0.4.0] - 2026-12-27

Falhas de controle da eleição de 2026, com prova, limite e prazo: 16 falhas, 3 delas críticas na avaliação do projeto. Inclui a reconferência dos boletins, os documentos oficiais guardados e a revisão completa do repositório. Nenhum voto, boletim ou soma alterados foi encontrado.

### Adicionado

- Revisão completa de 26/12/2026: todos os documentos, o painel, os dados e o código foram relidos contra os originais do TSE e contra os dados. Nenhuma soma e nenhum resultado mudou. As correções estão abaixo.
- Falha 15, dado novo: em 1.120 logs de 2026 sorteados nas 27 UFs e no exterior, o erro da mídia apareceu em 3.575 das 3.576 vezes em que a urna a leu. Das 1.471 seções sem nenhum erro no dia, 1.462 já o tinham registrado antes.
- Falha 1, dado novo: a lista das 25 seções em que a urna recusou uma assinatura no dia da votação, com a ordem dada pela urna e o que ocorreu depois. Em 6, o recusado foi o próprio programa de votação; em 5 dessas, a mesma urna foi só religada e recebeu os votos.
- Falha 15, outro dado novo: nas 3 seções em que a urna recusou a mídia do 2º turno no dia e pediu uma nova, a mesma mídia foi aceita minutos depois.
- `docs/summary-en.md`: resumo da auditoria em inglês.
- `reconcile.py --turno 2` roda com a tabela publicada: qualquer pessoa confere a soma do 2º turno sem baixar nada.
- O conferidor de QR Code aceita boletins do 2º turno e só termina com sucesso quando todos foram autenticados e comparados.
- README: o que os testes não enxergam, como conferir sozinho e as falhas de registro que pedem explicação.
- Pasta `docs/fontes-oficiais/`: 46 documentos do TSE, da Justiça Eleitoral e do portal de contratações, sem alteração, com endereço, data informada pelo servidor e SHA-256. O teste falha se um byte mudar. Inclui os editais e relatórios dos testes públicos de 2009 a 2025; dois deles já não estavam no endereço original.
- `docs/regras-ac-urna-2026.md`: a norma da AC URNA confrontada com o que ocorreu, item por item, com a comparação com a norma da raiz, de 2016, e o script `scripts/ele2026/conferir_regras_ac.py`.
- Cadeia de certificados conferida até a raiz e listas de bloqueio das seis autoridades. A da raiz estava vencida desde 03/11/2024.
- Falha 16: a lista de certificados bloqueados da AC URNA tem três itens, diante de 1.412 reparos de placa-mãe registrados pelo TSE de 2022 a outubro de 2024.
- Pedido 11 ao TSE, sobre o Parecer CTTI nº 388, as versões da norma da AC URNA, a divulgação da decisão e os bloqueios de certificado.
- Falha 14: o teste público desta eleição usou só a UE2022. As UE2013 e UE2015, que dependem do certificado vencido, ficaram fora. O tema estava resumido na falha 5.
- Falha 15: a mídia que ativou o 2º turno não tem hash público e deu erro sem explicação em 497.702 seções. Em 212 delas, todas com UE2013 ou UE2015, o programa de votação falhou ao abrir. Entram a lista das seções, a amostra de 2022 e o script `scripts/ele2026/midia_resultado_t2.py`.
- Pedido 10 ao TSE e novo fato na representação ao Ministério Público, sobre a mídia do 2º turno e os modelos de urna no teste.
- Capa do README e imagem de prévia do repositório com as falhas de controle (hoje 16), a gravidade de cada uma e o prazo de 07/01/2027. O texto e os números saem dos documentos e dos resultados versionados.
- Amostra reproduzível das liberações manuais sem mesário identificado (`scripts/ele2026/liberacao_manual_amostra.py`).
- Inventário datado dos 946 arquivos de dados abertos de 2026, com comparador (`scripts/ele2026/inventario_tse.py`).
- Verificação das assinaturas dos 18.201 logs de preparação do GEDAI-UE (`scripts/ele2026/gedai_assinaturas.py`). O emissor `Coruscant_Assinatura` não tem certificado público.
- Reconferência de dezembro (`docs/reconferencia-dezembro-2026.md`): recontagem dos 998.414 BUs com um segundo leitor (`scripts/ele2026/recontagem_independente/`), totais baixados de novo, pacotes do 1º turno comparados com a versão de 07/10 (`scripts/ele2026/comparar_pacotes_arquivados.py`) e logs das 184 seções assinadas com atraso. O veredicto passa a 33 verificações.
- Testes públicos de segurança (`docs/testes-publicos-seguranca.md`): geração de chaves e compilação excluídas nos editais de 2016, 2017, 2019, 2021, 2023 e 2025, e recomendação da comissão avaliadora não atendida.
- Alerta de falhas de controle, hoje com 16 itens: entram a ausência de recontagem independente, a exclusão dos testes públicos e as liberações manuais sem mesário identificado; sai o item das seções assinadas por outra urna, explicado pela correspondência oficial.
- Cenários de inversão do resultado (`docs/cenarios-inversao-2026.md`, `scripts/ele2026/cenarios_inversao.py`): troca e criação de votos, simuladas nos dois sentidos, contra o teste de integridade, os dados por seção e 2022.
- Alcance das falhas de controle em boletins e votos (`scripts/ele2026/alcance_falhas.py`): 998.414 dependem do software e das chaves, 600.909 saíram de modelos fora do teste público desta eleição e 199.942 dependem da autoridade vencida. A exclusão de chaves e compilação passa a crítica.
- Leitura dos 54 relatórios do TCU sobre o Teste de Integridade (`docs/teste-integridade-tcu-2026.md`): divergências, 4 casos sem explicação concluída e liberações com a digital do operador. Corrige a afirmação de que uma rotina ativada depois das 17h não seria vista no teste.
- Textos para pedidos de acesso à informação e representação ao Ministério Público Eleitoral (`docs/pedidos-lai-tse-2026.md`). A representação pede que se avalie requerer a verificação das urnas até 07/01/2027 e pode ser usada por quem não fez a auditoria.
- Certificado vencido da AC URNA e urnas trituradas (`docs/ac-urna-vencida-2026.md`, `scripts/ele2026/ac_urna_vencida.py`), com checklist do que preservar e publicar.
- Cadeia de confiança (`docs/cadeia-de-confianca-2026.md`) e mapa de verificações (`docs/mapa-verificacoes-2026.md`).
- Verificações 20 a 27 do veredicto: pacote oficial do 2º turno x arquivos da noite (`scripts/ele2026/confronto_pacote_t2.py`), pacote nacional com imagem do BU e logs (`docs/pacote-nacional-imgbu-logs-2026.md`), chegada dos BUs (`docs/chegada-bus-2026.md`), virada e probabilidades (`docs/virada-2026-probabilidades.md`), zerésima (`docs/zeresima-2026.md`), coerência entre cargos (`docs/coerencia-cargos-2026.md`), seções tardias do PR (`docs/pr-secoes-tardias-1t-2026.md`) e encerramento x voto (`docs/encerramento-minuto-t2-2026.md`).
- Republicação do pacote do MA (`docs/ma-republicacao-2026.md`) e acervo dos BUs assinados dos dois turnos (`docs/acervo-bu-2026.md`).
- Documentos oficiais (`docs/documentos-oficiais-2026.md`): cofres de chaves sem suporte, sistemas adaptados em 25/10, módulo de divulgação fora da lista de hashes, caderno de votação em Pernambuco e correções do teste público de 2025.
- Resposta à manifestação do TSE sobre o certificado vencido (`docs/resposta-tse-certificado-2026.md`) e pedidos de informação 7, 8 e 9.
- Limites de detecção (`docs/limites-deteccao-2026.md`, `scripts/ele2026/poder_deteccao.py`): quais formatos de alteração os testes estatísticos enxergam e quais nenhum enxerga, com o 2º turno de 2022 contra o de 2026 na mesma seção.
- Certificado vencido explicado para leigos (`docs/certificado-vencido-explicado.md`), com ilustração, etapa por etapa, possibilidades, o que está e o que não está provado, e dois certificados reais de urna para repetir o teste.
- Releitura byte a byte concluída nos dois turnos: 1.996.828 BUs e assinaturas servidos pelo TSE entre 19 e 22/12 com o SHA-512 igual ao do acervo de 05/11, sem diferença, ausência ou arquivo novo.
- Releitura dos BUs por SHA-512 com retomada e um registro por UF: `conferir_acervo_bu.py conferir --tse --estado` (`docs/reconferencia-dezembro-2026.md`, seção 6).
- As pendências para o TSE passam de 12 para 13.

### Corrigido

- `docs/hash-software-urna-2026.md` dizia que nenhuma falha de assinatura envolvia programa. Isso valia só para a amostra de 6.732 logs. A leitura nacional mostra recusas em pacotes de programa e no programa de votação, em poucas seções.
- Falha 15: o texto dizia que o log não registra a ativação do 2º turno. Registra, com a série da mídia, o computador e a hora. O que falta é o nome do pacote, o hash e o resultado da assinatura.
- Assinatura de software: o projeto dizia que o TSE não informava o algoritmo. O manual de logs informa: Ed448 com Dilithium. A chave pública continua sem divulgação.
- Coletar um só estado com `fetch_secoes.py`, `fetch_integridade.py` ou `fetch_rdv.py` substituía a tabela nacional do repositório pela desse estado, sem erro. Agora nada é gravado.
- `gedai_assinaturas.py` tratava a hora da assinatura, que está em UTC, como hora de Brasília. A conferência foi refeita.
- Encerramento em 2022: 11 municípios do Amazonas e Fernando de Noronha com o fuso certo. O 13 vai de 47,85% a 53,41%, e não de 48,03% a 53,37%.
- Certificado vencido: o projeto dizia não estar provado que o uso fosse deliberado. O texto completo da checagem do TSE de 18/12/2026, lido em 26/12, afirma que foi "uma decisão técnica deliberada do Tribunal". A norma da AC URNA também mostra a regra de validação, que o projeto dizia não conhecer. Corrigidos a falha 3, o documento do certificado, a resposta ao TSE, a explicação para leigos e o README.
- Certificado vencido: o projeto dizia não haver sinal de ligação entre a AC URNA e o software da urna. Um documento do TSE de 2021 mostra que, na UE2015, ela está acima das chaves que conferem a partida e o sistema. O texto antigo fica registrado em `docs/ac-urna-vencida-2026.md`.
- Documentação: `docs/banco-clickhouse.md` passa a dizer que o banco ClickHouse foi desativado em novembro de 2026. O site e o painel não usam esse banco.
- Base de 2022: saem 30.572 ocorrências A01 (voto em trânsito) e 691 A05 (erro de fuso do projeto no oeste do Amazonas), e M06 passa de 3.221 para 22.638 com o denominador certo. O total vai de 511.121 para 499.294 ocorrências. Votos e comparecimento não mudam.
- Painel de 2022, contas erradas: a variação dos candidatos entre turnos passa a usar todos os votos válidos (13 com +2,47 pontos e 22 com +5,90; antes -1,95 e +1,95). As seções com 95% ou mais dos votos dados a 13 e 22 para um dos dois são 5.781 para o 13 e 53 para o 22 (antes 500 e 0, porque a lista vinha cortada). As seções atípicas em nulos ou brancos são 28.587 (antes 1.000), cada uma comparada com as do seu turno.
- Painel de 2022: sai a linha do tempo de reinícios, que desenhava horários inexistentes na base. A frase sobre a capacidade de as ocorrências mudarem o resultado passa a ser montada da conta e diz o que ela não alcança.
- Painel de 2022: a Lei de Benford sai da nota de confiança e fica só como informação. A nota do 1º turno passa de 73 para 85,6 só por essa saída. O painel deixa de concluir sobre "o resultado": diz que não há indício direto de adulteração nos arquivos públicos e que isso não prova que não houve.
- Painel: "nenhuma ocorrência" e "100% válido" só aparecem quando a conferência foi feita. O relatório em Excel volta a funcionar. A página inicial mostra o alerta das falhas de controle e o prazo de 07/01/2027.
- Painel: link direto para uma página, como `/veredicto`, abria em branco quando era a primeira visita depois de reiniciar o servidor. A pasta `pages/` passa a se chamar `paginas/`, porque o Streamlit tratava aquele nome como navegação própria. A versão mínima do Streamlit sobe para 1.56.
- Analisador: troca de urna deixa de contar como reinício. As bases distribuídas são anteriores a essa correção (ver `docs/metodologia.md`).
- Base de 2022: 21 seções que encerraram com urna de reserva passam a ser marcadas assim (28.008, antes 27.987).
- Coletores: arquivo que falhou volta a ser pedido, conferência que não comparou tudo sai com erro, coleta parcial não sobrescreve a completa e registro cortado não impede o reinício. Os dados publicados foram conferidos e nenhum número muda.
- Relatórios de integridade e ilustrações: as frases saem da contagem dos dados. A imagem de 2022 deixa de dizer "cobertura completa".
- ClickHouse: `v_bu_ultima` prefere o pacote totalizado, `v_comparacao_t1_t2` só compara seções com dados nos dois turnos, e seções sem voto entram em `v_votos_t2_secao`.
- `confrontar_bu_externo.py`: QR Code danificado não interrompe os demais, e sem a cadeia do TSE a assinatura não conta como autêntica.
- 1º turno de 2026: saem 88 ocorrências falsas de encerramento antes do horário (A05), por erro de fuso em quatro municípios do Amazonas. As 153 seções foram refeitas; votos não mudam.
- Certificados do 2º turno: 85 certificados do 1º turno foram usados em outra seção, e não 104.
- Forense: a inclinação do voto no 13 sobre o comparecimento no 1º turno de 2026 é -0,204, e não -0,178, que era a do 22 com o sinal trocado.
- Chegada dos BUs: entra a variante com controle por UF, que tinha sido calculada e não estava no texto.
- Falha 12: em duas seções de Caruaru, o número citado pelo cartório é o do 2º turno, o que enfraquece essa parte da prova.
- Certificado vencido: a carga das urnas de 99.985 seções do 1º turno também foi toda depois do vencimento.
- Falhas de controle: a lista passa de 10 para 13 (3 críticas, 7 altas e 3 médias), sem achado novo. Digital errada aceita no teste, caderno sem assinatura e sistemas adaptados estavam reunidos nas falhas 6 e 9 e passam a ser as falhas 11, 12 e 13.
- Ilustração do veredicto: as verificações 32 e 33, que terminam com pergunta aberta, deixam de ter selo verde.
- Ordem de chegada: a tabela de trocas de liderança passa a informar que o número depende do desempate entre seções do mesmo segundo.
- Virada: o erro das pesquisas de véspera passa a ser comparado com outros 2ºs turnos, e está entre os maiores. Entra o quinto apoio a Flávio (Wilson Grassi) e o limite da regressão sobre a troca direta entre finalistas.
- Liberações manuais sem mesário identificado: 39,1% no 1º turno e 32,0% no 2º, em amostra de 5.000 seções por turno (antes 35,9% e 31,8%, com 500). A estimativa passa a 3,3 e 2,8 milhões (antes 3,0 e 2,7). A frase de que não havia efeito a favor de nenhum candidato foi retirada: há relação pequena com o voto no 13 no 1º turno.
- **Prazo:** passa a ser 07/01/2027, último dia para as entidades fiscalizadoras pedirem verificação das urnas (Res. TSE 23.673/2021, art. 51, e calendário da Res. 23.760/2026). Os documentos citavam só 12/01/2027, data dos lacres.
- Certificado vencido da AC URNA: entram a posição do TSE relatada pela imprensa, os dois modelos de validação (199.942 boletins falham pela RFC 5280 e 98 pelo modelo de cadeia) e a prova de que 90,7% dos certificados já constavam de boletins de 2022. A ausência das 54 urnas nos boletins de 2022 deixa de ser tratada como anomalia, os 892 números de série passam a ser descritos como lacunas de numeração, e os certificados sem data passam de 1.827 para 1.732.
- `docs/cadeia-de-confianca-2026.md` e `docs/hash-software-urna-2026.md` diziam que os 28 itens verificados na inicialização tinham sucesso em todas as amostras. Isso vale só para os pacotes de programa: houve falhas em arquivos de dado ou de mídia.
- Falha de controle nº 10: passa a citar a troca de pacotes de 22/10 e deixa de usar como prova a comparação com o manifesto de 05/11, posterior às trocas.
- README: 517.179 seções processadas no 1º turno, e não 502.388. Votos e as 499.207 seções com BU não mudam.
- Ilustração do veredicto: lista as 33 verificações (parava na 27), corrige a linha do tempo e informa que os relatórios do Teste de Integridade foram lidos.
- Assinatura de software descrita como da família Dilithium, nível 5, porque o teste não separa o Dilithium5 do ML-DSA-87.
- Relatório do CE no Teste de Integridade: retirada uma menção a risco de fraude que vinha de reconhecimento de texto e não pôde ser conferida.
- Ordem de envio: os "vales" de 2022 eram atribuídos a lotes de um mesmo município. Eram efeito do desempate por UF e município entre seções do mesmo segundo. As janelas de 10 e 30 minutos passam a ser publicadas.
- Comparecimento entre turnos: 2026 teve mais quedas fortes que 2022 (42 contra 18 seções com 30 pontos ou mais), e não menos. O texto anterior usava os aptos errados de 2022.
- Virada e probabilidades: a chance de virada pela margem do 1º turno passa de "perto de 50%" para 30% a 48%, conforme o modelo.
- Cenários de inversão: o "mínimo de urnas" usava a média por urna. O mínimo real é 8.478 urnas com 100% dos votos trocados (antes 17.210) e 18.071 com 50% (antes 34.419).
- Biometria: o controle de 2022 do voto sem digital deixava de fora os liberados à mão. A parcela de 2022 passa de 16,00% e 16,07% para 24,7% e 24,1%. O limite de 200 mil votos passa a valer só para inserção concentrada em 20% das seções.
- Simulação de fraude: passa a desfazer a troca (antes somava uma fraude ao resultado publicado) e a declarar que é cega à troca feita nos dois turnos.
- Forense: a contagem de grupos com p < 0,001 no último dígito, que daria zero com qualquer dado, foi trocada pelo menor p e por correção para muitos testes.
- Dados abertos: o campo `QT_ELEI_BIOM_SEM_HABILITACAO` do BU na web corresponde aos habilitados por ano de nascimento do BU, sem divergência. O texto dizia que não correspondia a nenhum campo.
- Painel: arquivo assinado pela urna e não publicado pelo TSE passa do grupo 1 (indício direto de adulteração) para o grupo 2, em 2022 e 2026, porque a falta do arquivo não mostra alteração. O painel de 2026 contava 1 indício e passa a 0: o RDV do MA está no pacote oficial e confere com a assinatura da urna. O painel de 2022 passa a contar os 173 arquivos ausentes, que não mostrava.
- Painel de 2022: a taxa de reinícios passa a contar seções, e não eventos: 15,8% no 1º turno (antes 19,8%) e 13,9% no 2º (antes 16,9%), entre as seções com log lido.
- Painel de 2022: retirada a afirmação falsa de que os modelos antigos predominam no Norte e no Nordeste e a UE2020 no Sul e no Sudeste.
- Painel de 2022: com filtro de estado, modelo ou tipo de urna, o resultado do recorte não é mais comparado com o nacional, o que gerava um alerta falso de desvio.
- Referência oficial do 2º turno de 2022: válidos 118.552.353 (antes 118.556.778), brancos 1.769.678 (antes 1.958.988), nulos 3.930.765 (antes 3.736.630) e abstenção 32.200.558 (antes 32.201.215). Nenhuma página exibia esses campos.
- Painel de 2022: a página de reinícios não falha mais em recorte pequeno, os municípios aparecem com nome e o cache em disco é refeito quando o banco muda.
- Painel: o veredicto de 2026 mostra o prazo de 07/01/2027 e o mesmo texto do documento, com teste que compara os dois.
- Eleitorado de 2022 por seção: vinha da primeira eleição do BU, e não da de Presidente. Em 19.153 seções do 1º turno faltavam 201.149 eleitores em trânsito. O comparecimento de 2022 passa de 79,3% para 79,2%; em relação a 2026, são 12 UFs em alta, 12 em queda e 3 estáveis (antes 11, 14 e 2). A coluna de aptos da base distribuída (`data/parquet/secoes.parquet`) foi corrigida, com a abstenção que depende dela; votos e comparecimento não mudam. `scripts/ele2022/corrigir_aptos.py` recalcula os números sem baixar nada; para comparar com os valores antigos, aponte `--dados` para uma cópia com o `secoes.parquet` do commit `0c99507`.
- Log de 2022 com troca de urna: o leitor do 7z abria só um arquivo do pacote e ignorava o log da urna substituída. Agora lê todos, como já fazia em 2026. A base de 2022 distribuída ainda não foi refeita: 19.354 seções aparecem com 0 voto no log, os reinícios de 2022 estão subestimados e as divergências A03 superestimadas. Votos não mudam.
- Log ilegível, ou sem nenhuma linha do dia do turno, passa a gerar E01, e os campos do log ficam nulos em vez de zero.
- Verificação de hashes por pasta: confere os dois turnos, e assinatura ausente ou ilegível gera E01 em vez de aprovação. O comando informa quantos arquivos conferiu.
- `verificar_vsc`: arquivo listado só na parte de software da assinatura deixa de contar como assinado; bytes fora da estrutura são apontados; chave Ed521 de ordem baixa é recusada.
- BU de simulado ou treinamento era lido como oficial; agora fica fora dos totais, com E02.
- `dataurnas db build` monta o banco num arquivo à parte e só troca no fim: pasta vazia ou execução interrompida não apagam mais a base. O backup de `rebuild_db.py` nunca é sobrescrito.
- Download: grava o conjunto totalizado quando há mais de um, recusa nome de arquivo com caminho e não compila seção incompleta. A carga incremental refaz seções sem BU ou log legível.
- A CLI recusa arquivos de 2026 com mensagem que indica os scripts corretos.
- O limite de descompactação do log vale para o pacote inteiro, incluindo os arquivos aninhados.
- Conferências que terminavam com sucesso sem ter conferido nada: conjunto vazio, UF desconhecida ou faltando, erro de leitura e diferença agora são falhas, com código de saída diferente de 0, em `reconcile.py`, `fetch_resultados.py`, `fetch_secoes.py`, `fetch_integridade.py` (2022 e 2026), `fetch_rdv.py`, `conferir_acervo_bu.py`, `pacote_nacional.py`, `comparar_pacotes_arquivados.py`, `publicar_catalogo.py`, `recontagem_independente/` e `scripts/ch/carregar.py`. As conferências refeitas com as regras novas não mudaram nenhum número publicado.
- `pacote_nacional.py sa`: uma imagem do Sistema de Apuração sem votos lidos contava como igual ao BU. Refeita a comparação, as 60 seções conferem de fato.
- `publicar_catalogo.py --turno 2` exige `--versao` própria e o comando impresso não substitui anexos publicados.
- Data da versão 0.3.0: 02/11/2026, a da etiqueta e da release, e não 30/10/2026.
- Verificação 15 do veredicto: 7 BUs do 2º turno e 48 do 1º têm hora de emissão posterior à totalização da própria seção, ligada na maioria dos casos a relógio de urna adiantado.
- Revisão dos documentos de 2026: hora da totalização final (23:26:38), contagem completa dos votos depois das 17h (34.747), pior caso do efeito do modelo de urna (477.208 votos), escopo da linha do tempo, indicadores forenses maiores que em 2022, relógio adiantado na zona 0053 de MT no 1º turno e erro de assinatura em que a votação seguiu (SP 71072/0389/0154).

### Alterado

- Integração contínua: todas as páginas de 2022 são executadas com um banco sintético.
- Imagem: base fixada por digest e dependências com versão e hash exatos em `requirements-image.txt`.
- Deploy só a partir da main, com o token fora da linha de comando do git.
- Confronto da correspondência efetivada do 2º turno com os BUs (`docs/confronto-dados-abertos-2026.md`, seção 4.7): urna e código de carga iguais nas 499.207 seções; as 17 seções assinadas por outra urna constam como BU gerado pelo Recuperador de Dados.

## [0.3.0] - 2026-11-02

Auditoria completa do 2º turno da eleição presidencial de 2026 (25/10/2026, eleição 6258, pleito 3221) e veredicto da auditoria dos dois turnos. Resultado oficial do 2º turno: Lula (13) 64.256.232, Flávio Bolsonaro (22) 59.826.041, margem de 4.430.191 votos.

### Adicionado

- Veredicto da auditoria de 2026 (`docs/veredicto-auditoria-2026.md`): 19 verificações, o que não pode ser verificado com dados públicos e 12 pendências para esclarecimento do TSE. Nenhuma evidência de manipulação, de contagem errada ou de dado impossível nos dois turnos.
- Coleta versionada do 2º turno (`scripts/ele2026/versionar_t2.py`): totais, `aux.json`, BU e assinaturas guardados a cada versão publicada pelo TSE, reconferência dos arquivos guardados por ETag para detectar troca no lugar, progresso a cada 2.000 seções. Em 8 voltas completas (25 a 27/10), nenhum arquivo alterado ou removido e nenhum BU com segunda versão.
- Banco ClickHouse das versões de 2026 (`scripts/ch/`): esquema, views, cargas de referência de 2026 e 2022, carregador incremental e scripts de servidor. Documentado em `docs/banco-clickhouse.md`.
- Recontagem nacional do RDV do 2º turno (`scripts/ele2026/rdv_nacional_t2.py`): 499.207 seções, 499.205 com RDV (as 2 restantes, do exterior, tiveram comparecimento 0), nenhuma divergência com o BU, SHA-512 e assinatura do `.vsc` válidos em todas; soma nacional do RDV igual ao resultado oficial. Seção 5 de `docs/rdv-log-2026.md`.
- RDV x BU x log eleitor a eleitor (`scripts/ele2026/rdv_log_auditoria.py`) em 10.997 pares seção x turno: nenhuma divergência, votos no log iguais ao comparecimento em todas as 2.997 seções com log nos dois turnos, nenhum voto fora do horário da urna e nenhum ritmo impossível.
- Certificados e assinaturas do 2º turno em todas as 499.207 seções (`scripts/ele2026/certificados_t2.py`, `docs/certificados-2turno-2026.md`): 5.487.289 assinaturas de hardware válidas, nenhuma inválida, cadeia conferida em todas.
- Consistência interna dos BUs dos dois turnos (`scripts/ele2026/auditoria_consistencia.sql`, `docs/auditoria-consistencia-bu-2026.md`): nenhum valor impossível em 998.414 BUs, soma dos BUs igual ao resultado oficial do 2º turno e aos 5.757 municípios do 1º turno.
- Linha do tempo das seções do 2º turno e conferência dos totais (`scripts/ele2026/linha_tempo_t2.py`): emissão, recebimento e totalização, curva acumulada de seções recebidas x totalizadas, atrasos na BA e amostra de `Last-Modified`.
- Encerramento tardio e prorrogação até 19h (`scripts/ele2026/analisar_encerramento_t2.py`, `scripts/ele2026/impacto_prorrogacao_t2.py`, `docs/encerramento-tardio-2turno-2026.md`, `docs/prorrogacao-votacao-2turno-2026.md`): inventário nacional, contagem exata dos votos depois das 17h nos logs, controles pareados, diferença em diferenças e cenários de descarte. Nenhum cenário inverte a margem (pior cenário 4.398.399).
- BUs emitidos tarde e apuração mista de Belo Horizonte resolvidos pelos logs (`scripts/ele2026/emissao_tardia_logs.py`): nas 368 seções com BU emitido mais de 1 hora depois do encerramento, nenhum voto depois do encerramento e nenhuma reabertura.
- Viradas de liderança por seção entre os turnos, com 2022 como modelo de esperado (`scripts/ele2026/viradas_t1_t2.py`, `docs/viradas-1t-2t-2026.md`): 31.341 viradas para o 13 contra 32.604 esperadas.
- Ordem de chegada das seções e a "virada" da curva acumulada em 2022 e 2026, com embaralhamentos de controle (`scripts/ele2026/ordem_envio.py`, `docs/ordem-de-envio-viradas-2022-2026.md`).
- Estatística forense por seção com 2022 de controle (`scripts/ele2026/forense_estatistica.py`, `docs/forense-estatistica-2026.md`): impressão digital eleitoral, dígitos, swing, transferência, dispersão e comparecimento.
- Efeito do equipamento sobre o voto (`scripts/ele2026/efeito_urna.py`, `docs/efeito-urna-2026.md`): modelo, troca, recarga, reserva, contingência e carga fora do GEDAI; nenhum efeito capaz de mover a margem.
- Biometria do 1º x 2º turno pelo BU e pelo log (`scripts/ele2026/biometria_t1_t2.py`, `docs/biometria-1t-2t-2026.md`) e teste de votos inseridos sem digital (`scripts/ele2026/injecao_nao_biometricos.py`): o eleitor extra sem digital divide o voto na mesma proporção do eleitor extra com digital.
- Leitura dos logs de preparação GEDAI-UE e cruzamento dos códigos de carga com os BUs do 2º turno (`scripts/ele2026/gedai_t2.py`, `docs/gedai-2turno-2026.md`): 99,83% conferem em todos os campos; 862 cargas sem log publicado.
- Versão do software, código de carga e certificado da urna por seção do 2º turno (`scripts/ele2026/software_carga_t2.py`) e confronto das listas oficiais de hashes com os pacotes verificados nos logs (`docs/hash-software-urna-2026.md`).
- Confronto dos produtos de dados abertos do TSE e das correspondências urna x seção com os BUs assinados (`scripts/ele2026/confronto_dados_abertos.py`, `docs/confronto-dados-abertos-2026.md`): nenhuma divergência de voto.
- Verificação das assinaturas JWS dos resultados divulgados e confronto com a soma dos BUs (`scripts/ele2026/verificar_jws.py`, `docs/jws-totalizacao-2026.md`): 11.572 assinaturas válidas nos dois turnos, nenhuma inválida e nenhuma divergência.
- Verificações externas do 2º turno (teste de integridade, hashes, BU impresso e inspeção do código-fonte) em `docs/verificacoes-externas-2turno-2026.md`.
- Opção `--turno` na análise de certificados e na recontagem do RDV, com colunas de horário de Brasília no log.
- Testes para a linha do tempo, os certificados, o RDV, as viradas, o encerramento tardio, o GEDAI e o carregador do ClickHouse.

### Corrigido

- `analyzer/timezones.py` não tinha 4 municípios do oeste do Amazonas em UTC-5 (Jutaí, São Paulo de Olivença, Amaturá e Itamarati); os 11 municípios foram confirmados pelos BUs de 2026. Análises anteriores tinham erro de 1 hora só nessas seções, sem efeito nas conclusões.
- O coletor do 2º turno passa a baixar os arquivos de assinatura publicados depois do BU.
- Uma resposta 429 do TSE no `cs.json` não interrompe mais a volta do coletor: a lista de seções fica em cache.
- Recuperação mais rápida depois de rajadas de 429, com piso de taxa de requisições.

### Alterado

- Horários de encerramento das seções do 2º turno analisados em horário de Brasília.
- Verificação de padrões dos certificados do 2º turno vetorizada.
- Versões brutas da coleta (`data/versoes/`) e saídas derivadas das análises do 2º turno (`data/parquet/2026/t2/<análise>/`) ficam fora do git.

## [0.2.2] - 2026-10-15

### Adicionado

- Verificação de integridade dos arquivos de urna de 2022, 1º e 2º turnos (`scripts/ele2022/fetch_integridade.py`), a partir dos zips de dados abertos do TSE lidos por faixas de bytes, já que a API de resultados não serve mais os arquivos de 2022. Resultado em 944.051 seções (56 pacotes): 3.776.042 SHA-512 iguais ao assinado no `.vscmr`, nenhum divergente, 944.051 assinaturas de urna válidas (ECDSA P-521 e Ed521) e nenhuma inválida, e votos de Presidente do BU iguais aos da base em 941.653 seções, nenhuma diferente.
- Resultados em `data/parquet/2022/integridade` (`secoes.parquet`, `resumo.json`, `divergencias.jsonl`, `ocorrencias_publicacao.jsonl` e `catalogo_manifest.json`). O catálogo por arquivo (`arquivos_t<turno>_<uf>.parquet`, 58 arquivos, 4.720.093 linhas) fica fora do git, como em 2026.
- Registro do flag `verify_hashes` de 2022 em `data/parquet/metadados.parquet` (`scripts/ele2022/registrar_metadados_integridade.py`), lido pelo `build_db`.
- Documento `docs/integridade-2022.md`, gerado por `scripts/docs/gerar_relatorio_integridade_2022.py`, com totais por turno e UF, divergências por categoria, UF e turno e a lista dos 173 arquivos assinados pela urna e ausentes do pacote do TSE (64 seções, 162 deles no exterior).
- Cadeia de certificados das urnas de 2022 numa amostra estratificada de 5% por turno e UF (`scripts/ele2022/analisar_certificados.py`, semente 20221002, sorteio pelo SHA-256 da chave da seção): 47.230 seções de 944.051, com o `.vscmr` (ou o `.vscsa`, nas 5 seções do sistema de apuração) lido por faixas de bytes, em memória. Todos os 47.230 certificados foram emitidos pela AC indicada (AC URNA, ECDSA P-521, em 27.972 seções; AC UE2020, Ed521, em 19.258), estavam válidos no dia do turno, têm uso de chave de entidade final e validam a assinatura de hardware do arquivo; nenhuma falha. A conferência vai até a AC intermediária, porque as raízes (AC RAIZ UE, AC RAIZ UE v2) e a AC URNA v2 não estão disponíveis para download (HTTP 403 em 15/10/2026). Resultado em `data/parquet/2022/integridade/certificados_amostra.json` e `certificados_amostra.parquet`, e seção nova em `docs/integridade-2022.md`.
- Parser do Registro Digital do Voto de 2026 (`parsers/rdv.py`, spec v2) e recontagem do RDV contra o BU da mesma seção em todos os cargos (`scripts/ele2026/fetch_rdv.py`, `analyzer/rdv_recontagem.py`), com conferência dos registros contra o comparecimento, da estrutura do RDV e do SHA-512 contra o catálogo de integridade. Rodada nacional concluída: 749.119.391 registros em 499.206 seções, todos os cargos conferem com o BU, nenhuma divergência (a seção restante é a do RDV não publicado).
- Auditoria de BU e log de 2026 regerada no mesmo download, com o log de contingência lido por inteiro, substituindo a publicada em `data/parquet/2026/auditoria/` (mesmo esquema; `comparacao_versao_anterior.json` traz as diferenças por coluna e por código em relação à versão anterior).
- Linha do tempo dos votos no log por seção: votos computados x comparecimento do BU, votos antes das 8h de Brasília, fora da sequência de abertura e encerramento, pico por minuto, intervalos e lacunas. Resultados em `data/parquet/2026/rdv/`. Log e BU conferem em todas as seções de urna, exceto 9 (soma -59), todas explicadas em `docs/investigacao-log-bu-2026.md`; nas 31 seções com BU do Sistema de Apuração a comparação não se aplica.
- Confronto dos BUs do TSE com leituras independentes do QR Code dos boletins impressos (Totalização Paralela do CMInd), com verificação da assinatura da urna no QR Code: 38 de 38 conferem (`scripts/externo/confrontar_bu_externo.py`, `docs/confronto-fontes-externas.md`).
- Pedido ao TSE ampliado com os logs de urna ausentes ou trocados no pacote publicado (BA 39934/0183/0175, SP 71072/0002/0035, RS 89036/0083/0044).

### Corrigido

- Log de 2026 com troca de urna: o `-log.jez` traz o log da urna substituída como `.jez` aninhado, e o parser lia esse ZIP aninhado como texto em vez do `logd.dat`. Agora lê os dois logs, o da urna substituída primeiro. A auditoria de BU e log já publicada (`secoes_log_2026.parquet`) registra `votos_log` 0 em 7.675 seções com log; nas 21 de AC e RR conferidas, a causa é essa. A versão corrigida substitui a publicada.
- RDV de BU do Sistema de Apuração com a eleição em blocos repetidos (um por urna ou mídia): os blocos são somados antes da comparação com o BU. Gerava falso positivo em 2 seções de MG.
- Log com o mesmo log repetido no pacote (cópia da memória interna e da mídia externa, ou a mesma mídia copiada por duas urnas de contingência): os `.jez` aninhados passam a ser ordenados pela data e hora do nome e as linhas idênticas repetidas entre cópias são descartadas. Inflava votos, aberturas e reinícios em 7 seções e gerava inversões de relógio; a ordenação também corrige a hora de abertura de 19 seções.
- Comparação log x BU nas seções com BU do Sistema de Apuração, que só têm o log do SA: marcada como não aplicável em vez de divergência.

## [0.2.1] - 2026-10-14

### Adicionado

- Verificação de integridade dos arquivos de urna de 2026 em todas as seções (`scripts/ele2026/fetch_integridade.py`): SHA-512 do BU, do RDV e do log recalculado a partir dos arquivos publicados e comparado ao valor assinado no `.vsc`, verificação da assinatura de hardware de cada urna (Ed521 da ICP-Brasil, em `parsers/ed521.py`, e ECDSA P-521) e comparação dos votos do BU assinado com os do BU coletado. Resultado em 499.207 seções: 1.497.620 SHA-512 iguais ao assinado, nenhum divergente, 499.207 assinaturas válidas e nenhuma inválida.
- Catálogo por arquivo (`arquivos_<uf>.parquet`, com MD5, SHA-256, SHA-512, SHA-512 assinado, token, `disponivel` e `http_status`), resumo por seção (`secoes.parquet`) e `resumo.json` em `data/parquet/2026/integridade`. O catálogo de 1.999.485 arquivos é publicado como anexos desta versão, um Parquet por UF com `SHA256SUMS` (`scripts/ele2026/publicar_catalogo.py`), e o painel baixa sob demanda a UF consultada.
- Auditoria de BU e log de 2026 (`data/parquet/2026/auditoria/issues_2026.parquet` e `secoes_log_2026.parquet`): nenhuma ocorrência do grupo 1 nas 499.207 seções.
- Grupos de leitura dos códigos de ocorrência (indício direto de adulteração, inconsistência a investigar, operacional ou estatístico), com fonte única em `dashboard/reference.py`, filtro no painel e resumo em três quadros; inclui as categorias da conferência de integridade de 2026.
- Análise dos certificados das urnas (`scripts/ele2026/analisar_certificados.py`): unicidade, CN igual ao número interno da urna, emissor e algoritmo por modelo e validação da cadeia até a AC intermediária com os certificados públicos das AC em `data/certificados/`. Validação da cadeia concluída na amostra de 5%, sorteio determinístico pelo SHA-256 da chave da seção (24.846 seções, todas com cadeia conferida e certificado válido no dia da eleição); resultado em `certificados_resumo.json` e `certificados.parquet`.
- Registro de lacunas de publicação (`ocorrencias_publicacao.jsonl`, `scripts/ele2026/registrar_ocorrencias_publicacao.py`): arquivos listados no `aux.json` que o servidor do TSE responde com HTTP 404. Na passagem final, 2.658 imagens do BU em seções com status "Recebida"; e um RDV assinado pela urna e não publicado (`divergencias.jsonl`, categoria `arquivo_ausente_tse`).
- Página **Integridade dos arquivos (2026)** no painel, com consulta por seção e totais por UF.
- Documentos `docs/relatorio-integridade-2026.md` (gerado por `scripts/docs/gerar_relatorio_integridade.py`), `docs/investigacao-secoes-recebidas-2026.md` e `docs/relatorio-tse-ocorrencias-2026.md`.

### Corrigido

- Verificação de integridade: um arquivo listado no `aux.json` que responde HTTP 404 não derruba mais a seção; vira linha com `disponivel = false`, e o restante da seção continua sendo conferido.
- Deploy: o Space passa a receber os agregados do painel pré-calculados, e o build deixa de estourar o tempo limite.
- Relatório de integridade: o passo a passo de conferência manual usa o diretório de publicação correto (o campo `hash` do `aux.json`, que é o token em hexadecimal) e o leitor de assinatura de 2026 (`verificar_vsc`).

## [0.2.0] - 2026-10-13

### Adicionado

- Eleições 2026 (Presidente, 1º turno, 04/10/2026): resultado oficial agregado do Brasil, das 27 UFs, do exterior e de 5.757 municípios em `data/parquet/2026/` (`candidatos`, `resultado_uf`, `resultado_municipio`, `resumo_br.json`).
- Coleta dos Boletins de Urna de 2026 por seção (`scripts/ele2026/fetch_secoes.py`), com checkpoint, retomada, gravação em partes Parquet e consolidação deduplicada em `secoes_2026.parquet` e `votos_presidente_2026.parquet`.
- Reconciliação da soma dos BUs com o resultado oficial por UF (`scripts/ele2026/reconcile.py`).
- Módulo `downloader/ele2026.py` com URLs e transformações da API de 2026 (spec ASN.1 v2).
- Página inicial do painel com o resultado do 1º turno de 2026 e painel reorganizado em várias páginas, componentes e estado compartilhado.
- Novos códigos de ocorrência: E01 (assinatura não verificável), E02 (BU não decodificável, seção excluída dos totais) e E03 (duração negativa no log).
- Módulo `analyzer/timezones.py` com o fuso de cada UF e `database/rows.py` com a montagem única das linhas do banco.
- Suíte de testes com fixtures sintéticas geradas a partir das especificações ASN.1 (parsers, analisadores, banco, CLI, downloader e transformações de 2026).
- Integração contínua (`ci.yml`) com ruff e pytest em Python 3.11 e 3.12; o deploy passa a depender dela.
- `requirements-dev.txt`, extras `dashboard` e `dev` no `pyproject.toml` e configuração do ruff.
- `.dockerignore`, configuração do Streamlit em `.streamlit/config.toml`, `HEALTHCHECK` e usuário sem privilégios na imagem Docker.
- `Makefile` com os alvos de uso comum (instalação, lint, testes, banco, painel, coleta e reconciliação de 2026, Docker) e opção `dataurnas --version`.
- Documentação em `docs/` (índice, metodologia, arquitetura, dados de 2026 e perguntas frequentes), identidade visual, licença, guia de contribuição, código de conduta, política de segurança, `CITATION.cff`, modelos de issue e PR e Dependabot.

### Alterado

- Downloader: retry com backoff exponencial e jitter para 5xx, 408, 429 e erros de transporte (incluindo `ConnectTimeout` e `RemoteProtocolError`), respeitando `Retry-After`; escrita atômica via arquivo `.part` e `os.replace`; resultado explícito por arquivo (`DownloadResult`); padrões de concorrência (50) e taxa (200 req/s) conservadores e configuráveis por `DATAURNAS_MAX_CONCURRENT` e `DATAURNAS_RATE_LIMIT`.
- Compilação do DuckDB em transações por lote, com remoção das linhas filhas antes de reprocessar uma seção e modo incremental (`dataurnas db build --incremental`).
- `scripts/rebuild_parallel.py` passa a reutilizar a montagem de linhas do pacote em vez de duplicá-la.
- CLI valida a UF com a lista oficial de estados.
- Metadados do pacote completos no `pyproject.toml` (autor, palavras-chave, classificadores e links do projeto).
- Acentuação corrigida em mensagens, textos de ajuda, comentários e docstrings.
- Dockerfile copia uma lista explícita de arquivos e constrói o banco durante o build.
- Workflow de deploy envia o token por cabeçalho HTTP e roda a CI antes de publicar.

### Corrigido

- Verificação de hash: o parser de assinatura lia um campo com nome errado e nenhuma comparação era feita. Agora usa `arquivosAssinados` e localiza o arquivo assinado no diretório da seção.
- Hash não verificável (arquivo ausente ou ilegível) deixa de ser reportado como C01 e passa a ser E01.
- `tipoVoto` desconhecido no BU deixa de ser contado como voto nominal; o BU é rejeitado e a seção recebe E02.
- Modelo da urna lido corretamente do arquivo de assinatura, em todas as variantes de codificação.
- Contagem de arquivos ignorados no relatório de download, que nunca era incrementada.
- Cliente HTTP falhava ao ser criado quando o pacote opcional `h2` não estava instalado.
- Leitura do log em memória, com limite de tamanho descompactado.
- Números de candidato tratados conforme a circunscrição do cargo (nacional, estadual ou municipal).

### Segurança

- `.env` e arquivos locais não entram mais na imagem Docker.
- Ações do GitHub fixadas por hash de commit e permissões mínimas nos workflows.

## 0.1.0 - 2026-02-19

### Adicionado

- Auditoria independente das Eleições Presidenciais de 2022: 941.987 seções dos dois turnos, em todas as UFs.
- Downloader assíncrono da API hierárquica do TSE.
- Parsers de BU e assinatura (ASN.1/BER, specs v1 e v2) e de log (7z).
- Verificações de integridade, consistência, log e estatística, com códigos de ocorrência e base legal.
- Correção do acúmulo de eventos do 1º turno nos logs do 2º turno.
- Banco DuckDB, exportação Parquet com ZSTD e painel Streamlit com filtros e exportação.
- Deploy no Hugging Face Spaces via GitHub Actions.

[Não publicado]: https://github.com/alissonlinneker/DataUrnas-BR/compare/v0.4.0...HEAD
[0.4.0]: https://github.com/alissonlinneker/DataUrnas-BR/compare/v0.3.0...v0.4.0
[0.3.0]: https://github.com/alissonlinneker/DataUrnas-BR/compare/v0.2.2...v0.3.0
[0.2.2]: https://github.com/alissonlinneker/DataUrnas-BR/compare/v0.2.1...v0.2.2
[0.2.1]: https://github.com/alissonlinneker/DataUrnas-BR/compare/v0.2.0...v0.2.1
[0.2.0]: https://github.com/alissonlinneker/DataUrnas-BR/releases/tag/v0.2.0
