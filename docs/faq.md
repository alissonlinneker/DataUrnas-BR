# Perguntas frequentes

Respostas curtas para as dúvidas mais comuns sobre o DataUrnas-BR. Os detalhes técnicos estão em [metodologia.md](metodologia.md), [arquitetura.md](arquitetura.md) e [dados-2026.md](dados-2026.md).

## O que o projeto faz?

Baixa os arquivos públicos da urna eletrônica que o TSE divulga (Boletim de Urna, log e arquivo de assinatura), decodifica cada um deles, refaz a soma dos votos a partir dos dados brutos e aplica verificações determinísticas de integridade, consistência, log e estatística. Cada achado vira uma ocorrência com código, severidade e descrição. Os resultados ficam em Parquet e podem ser explorados no painel.

## O que o projeto prova?

Prova apenas o que pode ser conferido nos arquivos publicados:

- que a soma dos BUs decodificados confere, ou não, com a totalização oficial divulgada pelo TSE;
- que cada BU é internamente coerente (votos, comparecimento e eleitores aptos);
- que os eventos do log de cada urna têm os horários e as contagens registrados;
- quando a conferência de hashes é executada, que os arquivos publicados correspondem aos hashes que a própria urna assinou.

## O que o projeto não prova?

- **Não prova fraude nem ausência de fraude.** Uma ocorrência é um indicador para investigar, e a severidade expressa a prioridade dessa investigação, não a probabilidade de irregularidade.
- **Não audita o software da urna** nem os sistemas do TSE. O projeto trabalha só com os arquivos que a urna produz.
- **A cadeia de certificados fecha até a raiz desde 26/12/2026.** O projeto verifica a assinatura de cada urna com o certificado que a acompanha, esse certificado com a autoridade que o emitiu e essa autoridade com a raiz ([regras da AC URNA](regras-ac-urna-2026.md#o-que-confere)). Isso prova quem assinou, não qual programa rodou. Em 2022 a conferência feita à parte comparou os hashes e verificou as 944.051 assinaturas de urna.
- **Não identifica eleitores.** Nenhum arquivo usado contém o voto associado a uma pessoa.
- **Não substitui a totalização oficial.** O índice de confiança do painel resume indicadores do projeto e depende dos pesos escolhidos.

## Quais são as falhas, e o que dá para fazer?

São 16 falhas de controle na avaliação deste projeto: 3 críticas, 10 altas e 3 médias ([lista com prova e limites](falhas-de-controle-2026.md)). Elas mostram o que poderia ocorrer sem ser percebido. **Nenhum voto, boletim ou soma alterados foi encontrado.**

- **Até 07/01/2027:** partidos, OAB, Ministério Público e outras entidades fiscalizadoras podem pedir a verificação das urnas (Res. TSE 23.673/2021, art. 51).
- **Até 12/01/2027:** as mesmas entidades podem pedir cópias dos logs da recepção e da totalização (arts. 46 e 48).
- **Qualquer cidadão** pode enviar antes disso a [representação ao Ministério Público Eleitoral](pedidos-lai-tse-2026.md#representação-ao-ministério-público-eleitoral-verificação-e-preservação-das-urnas).
- **A partir de 13/01/2027:** os lacres podem ser removidos e as mídias, formatadas, salvo processo judicial.

## O 22 pode ter ganhado?

**Com os arquivos públicos, não dá para descartar por completo que o vencedor tenha sido outro. Também não há nenhuma evidência de que tenha sido.** As duas frases precisam andar juntas.

A margem foi de 4.430.191 votos. Para invertê-la, seria preciso trocar 2.215.096 votos de lado ou criar 4.430.192. Simulamos as duas formas, a favor do 13 e a favor do 22.

- **Fato:** os cenários que deixariam rastro não têm rastro. É o caso da troca em parte das urnas, dos votos criados e da alteração depois da urna.
- **O que sobra:** um programa adulterado na origem, igual em quase todas as urnas ou em boa parte delas nos dois turnos ([limites de detecção](limites-deteccao-2026.md)), que reconhecesse quando estava sendo testado. Ele exigiria participação interna. Não há sinal dele, mas os dados publicados não permitem excluí-lo.
- **Esse cenário não tem lado.** O mesmo programa poderia ter aumentado a votação do 22.

Não ter como descartar não é indício de que aconteceu. Também não existe um número honesto para essa probabilidade. As contas e os limites estão em [cenários de inversão](cenarios-inversao-2026.md).

## O que os testes públicos deixam de fora?

Os seis editais do Teste Público de Segurança que lemos, de 2016 a 2025, excluem por escrito **a geração de chaves criptográficas, o ambiente de compilação e a totalização**. O edital de 2025 é o da eleição de 2026.

- **Chaves:** dão identidade a cada urna. A comissão avaliadora de 2019 recomendou incluí-las. O relatório de 2021 registra: "O TSE não atendeu esta recomendação".
- **Compilação:** é onde o código inspecionado vira o programa que vai para as urnas.
- **Totalização:** aqui há conferência por fora. Este projeto refez a soma dos boletins, e ela é igual à oficial.
- **Modelos de urna:** o teste de 2025 usou só a UE2022. Dos 998.414 boletins dos dois turnos, 600.909 (60%) saíram de outros modelos.

Isso não prova que as chaves foram mal usadas nem que o programa foi trocado. Prova que esses pontos não foram abertos ao teste público. Pode existir auditoria interna, mas não localizamos relatório público dela. Detalhes em [testes públicos de segurança](testes-publicos-seguranca.md).

## O que dizem os relatórios do TCU?

Auditores do Tribunal de Contas da União acompanharam o Teste de Integridade, em que urnas recebem votos de cédulas conhecidas e o boletim tem de bater com elas. Lemos os 54 relatórios de 2026, 27 por turno.

- **Divergências:** ao menos 82 urnas no 1º turno e 38 no 2º, de 648 por turno. Quase todas foram atribuídas a erro de digitação, muitas com conferência em vídeo.
- **Sem explicação concluída:** quatro urnas, duas no AP, uma em RR e uma no PA. Em três delas, falhou a gravação que deveria esclarecer o caso.
- **Biometria:** em SC, MA, DF e CE, a urna liberou o voto com a digital de quem operava o teste, como se fosse a do eleitor. Os relatórios não permitem calcular a taxa de erro na eleição real.
- **Horário:** parte das urnas do teste fechou bem depois das 17h, até 17:56 no PA, no 1º turno.

**Nenhum relatório atribui divergência a defeito ou adulteração da urna.** O limite é que a norma veda fornecer os arquivos dessas urnas, portanto ninguém de fora consegue refazer a conferência. Detalhes em [relatórios do Teste de Integridade](teste-integridade-tcu-2026.md).

## Todos os códigos indicam fraude?

Não. Cada código é classificado em um de três grupos de leitura, conforme o que ele pode dizer sobre manipulação:

1. **Indício direto de adulteração** (C01, C05, A02, A06 e, em 2026, hash divergente, assinatura inválida e arquivo publicado sem hash assinado): não deveria ocorrer num sistema íntegro, e uma única ocorrência exige explicação. Mesmo assim é um indício a apurar, não uma prova.
2. **Inconsistência a investigar** (A01, A03, E02, E03, M03 e, em 2026, votos do BU que não conferem com a coleta; em 2022 e 2026, arquivo assinado que o TSE não publicou): há explicações legítimas conhecidas, como a troca de urna, que divide o log entre equipamentos (A03). Só o contexto da seção permite concluir algo.
3. **Operacional ou estatístico** (C06, A04, A05, M01, M02, M04, M05, M06, I01 a I06, E01, Benford e outliers): descreve como o dia de votação transcorreu. Reinícios, atrasos, falhas de biometria e abstenção alta não são, sozinhos, evidência de manipulação, e os testes estatísticos têm alta taxa de falso positivo em dados eleitorais.

Os arquivos públicos também têm um limite: mostram se o que foi publicado é o que a urna assinou e se os números são coerentes, mas não alcançam uma manipulação feita dentro da urna antes da assinatura. Essa hipótese depende de outros mecanismos (inspeção do código-fonte, cerimônia de assinatura digital e lacração, teste de integridade no dia da eleição e Teste Público de Segurança), que têm [falhas de controle](falhas-de-controle-2026.md) conhecidas. Os critérios estão em [metodologia.md](metodologia.md#grupos-de-leitura); no painel, o grupo aparece ao lado de cada ocorrência e pode ser usado como filtro.

## Os certificados das urnas são confiáveis?

O que dá para conferir com dados públicos foi conferido, e não apareceu falha de assinatura nem de cadeia. Os números abaixo são do 1º turno; no 2º, a cadeia até a autoridade intermediária foi conferida em todas as 499.207 seções ([certificados do 2º turno](certificados-2turno-2026.md)). A coerência dos certificados cobre todas as 499.207 seções verificadas; a validação da cadeia foi **concluída na amostra de 5%, sorteio determinístico** (24.846 seções de todas as UFs). Os números estão no [relatório de integridade](relatorio-integridade-2026.md#certificados-das-urnas).

- **Um certificado por urna.** Nenhuma urna aparece com dois certificados e nenhum certificado aparece em urnas diferentes. São 499.179 certificados distintos para 499.207 seções porque um certificado de urna de apuração do exterior assina 29 BUs do sistema de apuração (votação por cédula).
- **O certificado é da urna da seção.** O nome no certificado (`UEAO` + 8 dígitos) segue o padrão em todas as seções e é igual ao número interno da urna registrado na carga do BU em 499.193. Nas 14 restantes, o hash e a assinatura conferem, e a correspondência oficial informa que o BU foi gerado pelo Recuperador de Dados (RED) em outra urna. Falta o TSE publicar o motivo de cada recuperação.
- **Emissor e algoritmo coerentes com o modelo.** UE2013 e UE2015 têm certificado da AC URNA com ECDSA P-521; UE2020 e UE2022, das AC UE2020 e AC UE2022 com Ed521, sem exceção.
- **Emitido pela AC indicada.** Nas 24.846 seções da amostra, a assinatura de todos os certificados de urna conferiu com a chave pública da AC emissora, e todos estavam válidos no dia da eleição.

A cadeia é conferida até a raiz. Os certificados intermediários usados nas rotinas estão em [`data/certificados/`](../data/certificados/README.md), e a cadeia completa, em [fontes oficiais](fontes-oficiais/README.md).

Há uma observação a esclarecer com o TSE: o certificado publicado da AC URNA venceu em 18/07/2026, antes da eleição, e 54 certificados de urna usados nos dois turnos têm data de emissão posterior (um deles, 03/08/2026) e conferem com a chave dessa mesma AC. O TSE afirma que o uso "foi uma decisão técnica deliberada" ([checagem](fontes-oficiais/comunicados/fato-ou-boato-certificado-2026.html), [o que a norma diz](regras-ac-urna-2026.md)). Segundo a imprensa, a Ouvidoria confirmou que o certificado não foi renovado e foi usado depois de vencido, e afirmou que não identificou comprometimento da autenticidade, da integridade ou da validação criptográfica dos arquivos (ver a [explicação para leigos](certificado-vencido-explicado.md) e o [estudo completo](ac-urna-vencida-2026.md)). É uma falha de procedimento que, sozinha, não indica adulteração: a assinatura de cada certificado de urna confere com a chave da AC, e a assinatura de cada arquivo confere com o certificado da urna.

## E a assinatura de software (CEPESC)?

Cada arquivo de assinatura (`.vsc`) tem duas assinaturas: a de **hardware**, feita pela própria urna com a chave do seu certificado (Ed521 ou ECDSA P-521), e a de **software**, feita com o algoritmo do CEPESC (Centro de Pesquisa e Desenvolvimento para a Segurança das Comunicações). O TSE informa no [manual de logs](fontes-oficiais/manuais/manual-log-do-ecossistema-2026.pdf) (p. 10) que o algoritmo junta Ed448 e Dilithium, mas não publica a chave; o formato é da família Dilithium, nível 5 (Dilithium5 ou ML-DSA-87), em 636 de 636 assinaturas testadas ([hash do software](hash-software-urna-2026.md)). Por isso, essa assinatura não pode ser verificada por quem só tem os arquivos públicos. O projeto lê a assinatura de software, mas a conferência de integridade se apoia na de hardware, que é verificável e cobre o BU, o RDV e o log.

## Como reproduzir os resultados?

Com Python 3.11 ou superior:

```bash
git clone https://github.com/alissonlinneker/DataUrnas-BR.git
cd DataUrnas-BR
make install      # cria o .venv e instala o pacote com painel e testes
make build-db     # reconstrói o DuckDB a partir dos Parquet versionados
make dashboard    # abre o painel em http://localhost:8501
```

Para refazer tudo a partir dos arquivos do TSE, a base foi montada com `dataurnas download state <uf>` (ou os scripts `scripts/download_full*.py`) e depois `dataurnas db build`. A API de resultados não serve mais os arquivos de urna de 2022 (responde HTTP 404); eles continuam nos pacotes por UF do portal de dados abertos ([integridade de 2022](integridade-2022.md)). O download completo de 2022 ocupa cerca de 181 GB e leva muitas horas; os limites de concorrência e de taxa são propositalmente conservadores para não sobrecarregar o servidor público.

Para 2026: `make fetch-2026` coleta o resultado oficial e os BUs por seção, e `make reconcile-2026` compara a soma dos BUs com o resultado oficial de cada UF. Esses alvos são do 1º turno. Para o 2º, rode os scripts de `scripts/ele2026/` com `--turno 2`, por exemplo `python scripts/ele2026/fetch_resultados.py --turno 2` ([roteiro](roteiro-2turno-2026.md)).

## Qual a diferença entre BU e RDV?

| | Boletim de Urna (BU) | Registro Digital do Voto (RDV) |
|---|---|---|
| Conteúdo | Totais da seção: votos por candidato, brancos, nulos, eleitores aptos, comparecimento, biometria e horários | Cada voto registrado individualmente, em ordem embaralhada, sem identificação do eleitor |
| Finalidade | É o documento usado na totalização | Permite recontar os votos da seção de forma independente |
| Uso no projeto | Base de todas as somas, verificações de consistência e reconciliações | Recontado e comparado com o BU em todas as seções com RDV dos dois turnos de 2026; em 2022 ainda não |

## O que são nulos técnicos?

São votos digitados para um número que não corresponde a candidato apto na totalização. O BU registra esses votos como `nominal` para o número digitado; o TSE os contabiliza como nulos técnicos. Em 2026, os votos no número 28 aparecem nos BUs como nominais e entram na totalização como nulos técnicos, que somaram 5.246 no Brasil. Por isso a soma de todos os votos nominais dos BUs de uma UF supera o total oficial de votos nominais exatamente por esse número, e a reconciliação filtra pelos números de `candidatos.parquet`. Os detalhes estão em [dados-2026.md](dados-2026.md#nulos-técnicos).

## Qual é a cobertura dos dados?

- **2022 (Presidente, 1º e 2º turnos):** 941.987 seções das 27 UFs nos dois turnos, com BU, log e assinatura decodificados. Seções do exterior não fazem parte dessa base.
- **2026 (Presidente, 1º turno):** o resultado agregado oficial do Brasil, das 27 UFs, do exterior e de 5.757 municípios está completo, e os BUs de todas as 499.207 seções instaladas foram coletados e somados (diferença zero nas 28 UFs). A integridade dos arquivos (SHA-512 e assinatura de cada urna) e a auditoria do BU e do log também cobrem as 499.207 seções; a validação da cadeia de certificados, uma amostra determinística de 5%.
- **2026 (Presidente, 2º turno):** os BUs das 499.207 seções instaladas foram coletados e somados, com resultado igual ao oficial. SHA-512 do BU, assinatura de cada urna e cadeia até a autoridade certificadora intermediária foram conferidos em todas ([certificados do 2º turno](certificados-2turno-2026.md)).

Seções sem BU decodificável (código E02) ficam fora dos totais e são listadas para conferência manual. Falhas de leitura são registradas como falhas de verificação (códigos E), nunca como evidência de adulteração.

## A ausência de ocorrências C01 em 2022 significa que os hashes foram conferidos?

Sozinha, não. A base de 2022 distribuída nos Parquet foi compilada sem a conferência de hashes, que é opcional por ser custosa. A conferência foi feita depois, à parte, com os pacotes de dados abertos do TSE: 3.776.042 hashes iguais e 0 divergentes em 944.051 seções ([integridade de 2022](integridade-2022.md)). O resultado está registrado em `data/parquet/metadados.parquet`, e o painel o usa depois de `make build-db`. Para repetir, rode `dataurnas analyze batch --hashes` ou `dataurnas analyze hashes <diretório da seção>` sobre os arquivos brutos.

## A urna usa MD5? Por que o catálogo de 2026 tem MD5?

A urna não usa MD5. O mecanismo oficial é o SHA-512: a urna calcula o SHA-512 do BU, do RDV e do log e grava esses valores num arquivo de assinatura (`.vsc`), assinado com a chave da própria urna. O projeto recalcula o SHA-512 dos arquivos publicados pelo TSE, compara com os valores assinados e verifica a assinatura. O catálogo de 2026 guarda também MD5 e SHA-256 de cada arquivo apenas por conveniência, para facilitar a comparação com outras fontes que usem esses algoritmos; eles não entram na conclusão. Os resultados estão no [relatório de integridade](relatorio-integridade-2026.md).

## Qual foi o resultado da verificação de integridade de 2026?

Nas 499.207 seções instaladas, os 1.497.620 SHA-512 de BU, RDV e log recalculados a partir dos arquivos publicados são iguais aos que as urnas assinaram: **nenhum divergente (C01)**. As 499.207 assinaturas de urna são válidas, nenhuma inválida, e os votos de cada BU assinado são os mesmos do BU lido na coleta. A auditoria do BU e do log não registrou nenhuma ocorrência do grupo 1.

Ficaram dois pontos de publicação, sem divergência de conteúdo: um RDV que a urna assinou e o TSE não publicou (seção 0228 da zona 0074, Lagoa Grande do Maranhão, MA) e 2.658 imagens do BU listadas no `aux.json` que o servidor responde com HTTP 404, todas em seções com status "Recebida". São lacunas a informar ao TSE, não evidência de adulteração. Os dois itens estão nos pacotes nacionais republicados em 22/10 e 03/11 e conferem com o BU; a relação está em [relatorio-tse-ocorrencias-2026.md](relatorio-tse-ocorrencias-2026.md). O catálogo com os hashes de cada um dos 1.999.485 arquivos está nos anexos da versão [v0.2.1](https://github.com/alissonlinneker/DataUrnas-BR/releases/tag/v0.2.1).

## Reinícios de urna indicam problema?

Não necessariamente. Um reinício durante a votação (código C06) pode ter causas operacionais, como falha de energia ou procedimento de contingência. O projeto conta os reinícios e testa se a distribuição de votos difere entre seções com e sem reinício; o resultado desse teste está no painel, junto com o tamanho do efeito (V de Cramér).

## A Lei de Benford serve para detectar fraude em eleições?

Não de forma isolada. Votos por seção não seguem Benford por natureza, porque o tamanho das seções é limitado. O projeto usa o teste para comparar candidatos, UFs e turnos entre si e reporta o V de Cramér como medida de efeito, já que, com centenas de milhares de seções, o qui-quadrado rejeita a hipótese nula com qualquer desvio mínimo.

## Encontrei um número diferente do oficial. O que fazer?

Abra uma issue com a UF, o município, a zona, a seção e o turno, o comando ou a página do painel usada e o valor esperado. Se a diferença vier do código do projeto, ela será corrigida e registrada no [CHANGELOG](../CHANGELOG.md). Veja também o [guia de contribuição](../CONTRIBUTING.md).
