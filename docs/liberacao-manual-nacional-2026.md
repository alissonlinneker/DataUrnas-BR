# Liberação manual sem mesário identificado: o que falta para contar em todas as seções

**Estado:** não executada. Os logs nacionais não estão guardados e precisariam ser baixados de novo do TSE. Este documento registra o custo, o método e o que o resultado poderia provar.

## O que já se sabe

- **Total de liberações manuais:** 8.342.249 no 1º turno e 8.632.488 no 2º, contadas nos BUs do Brasil (campo de habilitação por biografia).
- **Quantas foram feitas com digital que não é de mesário registrado:** só há amostra, de 500 seções por turno: 35,9% no 1º turno e 31,8% no 2º, com margens de 3,8 e 3,2 pontos ([falha 6](falhas-de-controle-2026.md#6-biometria-que-aceita-digital-errada-e-liberação-sem-responsável-alta)).
- **Aplicando a fração ao total:** cerca de 3,0 milhões no 1º turno (de 2,7 a 3,3) e 2,7 milhões no 2º (de 2,5 a 3,0). É estimativa, não contagem.
- **A amostra não pode ser refeita com o que está no repositório.** Nem o script nem a lista das 500 seções foram publicados.

## Por que os dados não estão à mão

A leitura nacional de novembro baixou cada zip para a memória do servidor, processou e apagou ([método](pacote-nacional-imgbu-logs-2026.md#fonte-e-método)). Conferimos o servidor de análise em 21/12/2026:

- **Pacotes e logs:** nenhum está lá.
- **Resultados por seção:** estão guardados, mas contam só o total de liberações manuais.
- **Eventos guardados:** só linhas fora do nível INFO. As duas mensagens que interessam são INFO.
- **ClickHouse:** o contêiner está parado, e o esquema do banco não tem tabela de logs.

## Custo

| Item | Valor |
|---|---|
| Logs dos dois turnos | 143,8 GB, em 998.354 arquivos |
| Velocidade medida em 21/12, 1 conexão, arquivo fora do cache | 0,38 a 0,47 MB/s |
| Tempo com 1 conexão nessa velocidade | de 3,5 a 4,4 dias |
| Referência com 4 conexões e arquivos no cache do TSE | 40 minutos, a cerca de 90 MB/s ([zerésima](zeresima-2026.md)) |
| Disco | nenhum além do resultado por seção: os logs são lidos na memória |

O tempo depende do cache do TSE, que não controlamos. A leitura por blocos já existe em `scripts/ele2026/zeresima.py`. Falta trocar a métrica contada.

## Método proposto

1. **Contar por seção e turno**, só nas linhas do dia da votação:
   - liberações manuais ("Mesário N habilitou o eleitor" ou dado pessoal confirmado);
   - as que têm "Não encontrou digital coletada em nenhum dos arquivos, vai salvar a digital em novo arquivo" ou "Não é possível associar a habilitação a um mesário".
2. **Validar antes de usar.** O total de liberações manuais tem de bater com o campo do BU em cada seção.
3. **Comparar dentro do mesmo local de votação.** Seções vizinhas têm eleitorado parecido e a mesma equipe de cartório. Isso separa o efeito da urna e da mesa do efeito da região.
4. **Perguntas, fixadas antes de olhar o resultado:**
   - a fração sem mesário identificado tem relação com o comparecimento?
   - tem relação com o voto no 13 ou no 22, ou com a mudança entre os turnos?
   - há seções com concentração muito acima das vizinhas, sobretudo na última hora?
5. **Controles:** modelo da urna, número de mesários registrados e troca de urna, que mudam a fração sem nenhuma irregularidade.

## O que provaria e o que não provaria

- **Provaria** quantas liberações ficaram sem responsável identificado, e onde.
- **Mostraria** se elas andam junto com mais comparecimento ou com um candidato.
- **Não provaria voto falso.** Mesário que não registrou a digital produz a mesma mensagem.
- **Não identificaria o eleitor.** O log não traz esse dado.
