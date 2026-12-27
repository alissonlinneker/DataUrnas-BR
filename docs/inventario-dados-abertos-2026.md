# Inventário dos arquivos de dados abertos de 2026

Lista datada de tudo o que o TSE mantinha publicado sobre 2026 no portal de dados abertos em 21/12/2026. Serve para mostrar, no futuro, se um arquivo saiu do ar ou foi trocado.

**Arquivo:** [`inventario_tse_2026-12-22.csv`](../data/parquet/2026/inventario/inventario_tse_2026-12-22.csv). O nome usa a data em UTC. A consulta foi das 23h11 às 23h22 de 21/12, horário de Brasília.

| Item | Valor |
|---|---:|
| Conjuntos do catálogo com 2026 no nome | 15 |
| Arquivos distintos | 946 |
| Responderam 200 | 946 |
| Zips com os arquivos das urnas (28 por turno) | 56, com 219.202.414.224 bytes |

Cada linha traz conjunto, nome, endereço, status, tamanho, `ETag`, `Last-Modified`, data de criação no catálogo e hora da consulta. Em 51 arquivos o servidor não informou o tamanho; neles a comparação usa só `ETag` e data.

Os 56 zips das urnas têm o mesmo tamanho, `ETag` e `Last-Modified` registrados pelo projeto em 04 e 05/11/2026.

## Como comparar

```sh
python scripts/ele2026/inventario_tse.py coletar --saida novo.csv
python scripts/ele2026/inventario_tse.py comparar \
    data/parquet/2026/inventario/inventario_tse_2026-12-22.csv novo.csv
```

A comparação separa quatro casos: arquivo que saiu do catálogo, arquivo novo, arquivo que deixou de responder e arquivo alterado.

## O que a lista prova e o que não prova

- **Prova um registro nosso, com data.** O commit no GitHub fixa quando a lista foi publicada. Ela não tem assinatura do TSE.
- **Data nova não quer dizer conteúdo novo.** Alguns produtos são gerados de novo com frequência. Em 21/12, `votacao_candidato_munzona` e os relatórios de totalização tinham data do próprio dia. Neles, `ETag` e data podem mudar sem que o voto mude.
- **Não alcança o passado.** O que saiu do catálogo antes de 21/12/2026 não aparece aqui.
- **Não guarda o conteúdo.** Tamanho, `ETag` e data iguais indicam o mesmo arquivo, mas só o hash do conteúdo prova. Os hashes dos arquivos de urna estão no [acervo de BUs](acervo-bu-2026.md).
