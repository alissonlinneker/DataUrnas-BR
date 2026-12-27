# Arquitetura

Visão dos módulos, do fluxo de dados e das decisões que sustentam o DataUrnas-BR.

## Visão geral

```mermaid
flowchart LR
    subgraph externo["TSE"]
        API[("API de resultados<br/>JSON e arquivos de urna")]
    end

    subgraph pacote["src/dataurnas"]
        direction TB
        CLI["cli.py"]
        DLR["downloader/<br/>client, tse_api, manager,<br/>ele2026, zip_remoto"]
        PAR["parsers/<br/>bu, rdv, log, imgbu,<br/>signature, ed521, asn1_helper"]
        ANA["analyzer/<br/>batch, integrity, log_analyzer,<br/>rdv_recontagem, statistical, timezones"]
        DBM["database/<br/>duckdb_store, rows, metadados"]
        DSH["dashboard/<br/>app, páginas, componentes, análises SQL"]
    end

    subgraph scripts["scripts/"]
        BLD["build_db.py"]
        RBD["rebuild_*.py"]
        E26["ele2026/"]
    end

    PQ[("data/parquet")]
    DUCK[("data/db/*.duckdb")]
    RAW[("data/raw<br/>(local, fora do git)")]

    API --> DLR --> RAW
    API --> E26 --> PQ
    RAW --> PAR --> ANA --> DBM --> DUCK
    RBD --> DBM
    DUCK --> PQ
    PQ --> BLD --> DUCK
    DUCK --> DSH
    CLI --> DLR & ANA & DBM & DSH
```

## Módulos

| Módulo | Responsabilidade |
|---|---|
| `cli.py` | Comandos de terminal: `download`, `analyze`, `db` e `dashboard` |
| `config.py` | URLs da API, diretórios, UFs, eleições conhecidas (2022, 2024, 2026) e limites de rede |
| `models.py` | Modelos de domínio: seção, metadados de urna, BU, entradas de log, ocorrências e severidades |
| `downloader/client.py` | Cliente HTTP assíncrono: limite de taxa, retry com backoff e jitter, `Retry-After`, escrita atômica |
| `downloader/tse_api.py` | Navegação da API hierárquica (configuração, UF, seção, arquivos) |
| `downloader/manager.py` | Orquestração de downloads por UF ou amostra, com concorrência limitada e estatísticas |
| `downloader/ele2026.py` | URLs, parsing dos JSON e conversão de BU em linhas para 2026 |
| `downloader/zip_remoto.py` | Leitura dos pacotes zip do portal de dados abertos por faixas de bytes, sem gravar em disco |
| `parsers/asn1_helper.py` | Compilação das especificações de `spec/` e decodificação ASN.1 |
| `parsers/bu.py` | Decodificação do BU (v1 e v2) para o modelo de domínio |
| `parsers/rdv.py` | Decodificação do RDV e recontagem por cargo |
| `parsers/imgbu.py` | Leitura do texto da imagem do BU impresso (`-imgbu.dat`) |
| `parsers/log.py` | Extração do log em memória (7z em 2022, zip em 2026) e identificação de eventos |
| `parsers/signature.py` | Leitura dos hashes assinados, verificação SHA-512, verificação da assinatura de hardware e modelo da urna. `formato_mldsa87` reconhece o formato da assinatura de software, sem verificá-la |
| `parsers/ed521.py` | Verificação de assinaturas Ed521 em Python puro |
| `analyzer/batch.py` | Análise completa de uma seção e de lotes de seções |
| `analyzer/integrity.py` | Hashes e consistência do BU |
| `analyzer/log_analyzer.py` | Horários, reinícios, erros, divergência log x BU |
| `analyzer/rdv_recontagem.py` | Recontagem do RDV contra o BU e linha do tempo dos votos no log (2026) |
| `analyzer/statistical.py` | Nulos, brancos, abstenção, biometria, outliers |
| `analyzer/timezones.py` | Fuso de cada UF, com exceções por município (oeste do Amazonas em UTC-5 e Fernando de Noronha em UTC-2) |
| `database/rows.py` | Conversão do resultado de uma seção em linhas das quatro tabelas |
| `database/duckdb_store.py` | Esquema, inserção em lote com transação, consultas |
| `database/metadados.py` | Tabela `metadados`, que registra se a base passou pela conferência de hashes |
| `dashboard/` | Painel Streamlit: 4 páginas de 2026 (Presidente 2º turno, Presidente 1º turno, Veredicto da auditoria 2026 e Integridade dos arquivos) e as páginas da auditoria de 2022, com componentes reutilizáveis, filtros e consultas SQL. As páginas são registradas em `dashboard/navigation.py` |

## Scripts

| Script | Função |
|---|---|
| `scripts/build_db.py` | Reconstrói o DuckDB a partir dos Parquet e cria as tabelas agregadas do painel (`--no-live` dispensa a cópia de leitura) |
| `scripts/download_full.py`, `scripts/download_full_2t.py` | Download completo dos arquivos de urna de 2022 (1º e 2º turnos) para `data/raw` |
| `scripts/download_and_build.py` | Download e compilação simultâneos, com cópia periódica do banco para leitura pelo painel |
| `scripts/rebuild_db.py`, `scripts/rebuild_parallel.py` | Recompilação do banco a partir de `data/raw`, com backup prévio; a versão paralela usa vários processos e retoma de onde parou |
| `scripts/ele2026/fetch_resultados.py` | Resultado agregado oficial de 2026 (Brasil, UFs e municípios) |
| `scripts/ele2026/fetch_secoes.py` | Coleta e decodificação dos BUs de 2026 por seção, com checkpoint |
| `scripts/ele2026/reconcile.py` | Reconciliação da soma dos BUs com o resultado oficial por UF |
| `scripts/ele2026/fetch_integridade.py`, `scripts/ele2026/analisar_certificados.py` | Hashes, assinaturas e certificados das urnas de 2026 |
| `scripts/ele2026/fetch_rdv.py` | Recontagem do RDV e linha do tempo do log |
| `scripts/ele2026/versionar_t2.py` | Coleta versionada do 2º turno durante a apuração |
| `scripts/ele2026/ac_urna_vencida.py` | Alcance do certificado vencido da AC URNA e comparação do voto nas urnas que dependem dele |
| `scripts/ele2026/conferir_regras_ac.py` | Cadeia das autoridades até a raiz, listas de bloqueio e as regras da AC URNA |
| `scripts/ele2026/alcance_falhas.py` | Boletins e votos que dependem de cada controle que falhou |
| `scripts/ele2026/cenarios_inversao.py` | Cenários de inversão do resultado do 2º turno, nos dois sentidos |
| `scripts/ele2026/recontagem_independente/` | Recontagem dos BUs com um segundo leitor, escrito do zero |
| `scripts/ele2026/comparar_pacotes_arquivados.py` | Pacotes do 1º turno guardados no Internet Archive x versão atual |
| `scripts/ele2022/` | Integridade e certificados dos arquivos de 2022; `corrigir_aptos.py` recalcula o eleitorado de 2022 pela eleição de Presidente |
| `scripts/externo/confrontar_bu_externo.py` | QR Code do boletim impresso x BU publicado |
| `scripts/historico/viradas_segundo_turno.py` | Base histórica de viradas em 2º turno |
| `scripts/ch/` | Banco ClickHouse das versões de 2026 ([banco-clickhouse.md](banco-clickhouse.md)) |
| `scripts/docs/` | Ilustrações, capturas de tela e relatórios de integridade |

A API de resultados não serve mais os arquivos de urna de 2022 (HTTP 404). Os scripts `download_full*.py` e `download_and_build.py` ficam como registro de como a base foi montada. Os arquivos continuam nos pacotes de dados abertos, lidos por `scripts/ele2022/fetch_integridade.py`.

Os demais scripts de `scripts/ele2026/` atendem a um estudo cada. O documento do estudo, listado no [índice](README.md), mostra como rodar.

`fetch_resultados.py`, `fetch_secoes.py`, `reconcile.py`, `fetch_integridade.py`, `fetch_rdv.py` e `analisar_certificados.py` aceitam `--turno 2`; o padrão é o 1º turno. `reconcile.py --turno 2` lê direto a tabela publicada, `secoes_t2.parquet`.

`ac_urna_vencida.py`, `alcance_falhas.py` e `cenarios_inversao.py` leem também arquivos derivados que não estão no git (por exemplo, `data/parquet/2026/t2/dados_abertos/` e `data/parquet/2026/t2/efeito_urna/`). Só com o repositório clonado, eles não rodam. Os resultados deles estão versionados em `data/parquet/2026/t2/`.

Os alvos do `Makefile` encapsulam os usos mais comuns desses scripts e da CLI.

## Fluxo de uma seção

```mermaid
sequenceDiagram
    participant M as DownloadManager
    participant C as TSEClient
    participant T as TSE
    participant B as BatchAnalyzer
    participant S as DuckDBStore

    M->>C: aux.json da seção
    C->>T: GET (com limite de taxa)
    T-->>C: hashes e arquivos
    loop cada arquivo
        M->>C: download_file
        C->>T: GET em streaming
        C-->>M: DOWNLOADED, SKIPPED, NOT_FOUND ou FAILED
    end
    B->>B: decodifica BU, log e assinatura
    B->>B: verificações e ocorrências
    B->>S: linhas (secoes, votos, issues, totais_cargo)
    S->>S: apaga linhas antigas da seção e insere em transação
```

## Banco de dados

| Tabela | Grão | Principais colunas |
|---|---|---|
| `secoes` | Seção e turno | `id`, `turno`, `uf`, `regiao`, `municipio`, `zona`, `secao`, `modelo_urna`, `tipo_urna`, `eleitores_aptos`, `comparecimento`, biometria, horários, `reboots`, `n_issues` |
| `votos` | Seção, cargo e candidato | `secao_id`, `cargo`, `tipo_voto`, `codigo_candidato`, `partido`, `quantidade` |
| `issues` | Ocorrência | `secao_id`, `codigo`, `severidade`, `descricao`, `base_legal`, `detalhes` |
| `totais_cargo` | Seção e cargo | `comparecimento`, `nominais`, `brancos`, `nulos`, `legenda`, `total` |
| `metadados` | Chave | `chave`, `valor` (por exemplo, `verify_hashes`) |

O DDL das quatro primeiras está em `data/parquet/schema.sql`; o de `metadados`, em `src/dataurnas/database/metadados.py`. Os dados de 2026 ficam em arquivos próprios, descritos em [dados-2026.md](dados-2026.md).

## Decisões

- **Parquet como formato de distribuição.** Os 181 GB de arquivos brutos de 2022 não cabem em um repositório; os Parquet com ZSTD somam cerca de 183 MB e reconstroem o DuckDB em segundos.
- **DuckDB como motor analítico.** Consultas colunares sobre dezenas de milhões de linhas sem servidor.
- **Escrita atômica nos downloads.** Um processo interrompido nunca deixa arquivo parcial com o nome final, que seria aceito como completo na retomada.
- **Padrões de rede conservadores.** 50 downloads simultâneos e 200 requisições por segundo por padrão, ajustáveis por `DATAURNAS_MAX_CONCURRENT` e `DATAURNAS_RATE_LIMIT`. O servidor é público e compartilhado.
- **Falha de verificação separada de achado.** Códigos E distinguem "não foi possível verificar" de "verificado e divergente".
- **Coleta de 2026 sem dados brutos em disco.** O BU é baixado e decodificado em memória; só as linhas derivadas são gravadas, com checkpoint para retomada.

## Deploy

```mermaid
flowchart LR
    PUSH["push na main"] --> CI["CI: ruff e pytest<br/>Python 3.11 e 3.12"]
    CI --> SYNC["deploy-hf.yml<br/>repositório limpo, Parquet, gz e imagens em LFS"]
    SYNC --> HF["Hugging Face Space<br/>Docker, porta 7860"]
    HF --> BUILD["build da imagem<br/>build_db.py --no-live"]
```

A imagem Docker roda com usuário sem privilégios, copia apenas a lista explícita de arquivos necessários e tem `HEALTHCHECK` no endpoint de saúde do Streamlit.
