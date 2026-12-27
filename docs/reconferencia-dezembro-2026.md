# Reconferência de dezembro de 2026

Em 19/12/2026 o projeto refez as conferências centrais, para responder a duas perguntas: **os arquivos do TSE mudaram desde outubro? E o próprio projeto pode ter errado ao lê-los?**

## Resumo

| Pergunta | Resultado |
|---|---|
| Os votos por seção mudaram? | Não. Boletins servidos hoje iguais aos guardados em outubro e novembro |
| Os totais oficiais mudaram? | Não. 23.144 arquivos iguais byte a byte |
| Os boletins servidos hoje são os mesmos de novembro? | Sim, nos dois turnos. 1.996.828 arquivos (998.414 por turno) com o SHA-512 igual ao do acervo |
| O projeto leu errado os boletins? | Não. Um segundo leitor, escrito do zero, chegou aos mesmos votos |
| O TSE trocou pacotes do 1º turno? | Sim, em 22/10 e 03/11, sem mudar nenhum boletim nos estados conferidos |
| O TSE excluiu algum arquivo dos dados abertos? | Nenhum encontrado |
| As assinaturas feitas com atraso escondem voto tardio? | Não. 184 seções conferidas no log, nenhum voto depois da emissão |

**Limite comum:** tudo isso vale do boletim em diante. Nada aqui prova o que ocorreu dentro da urna antes de ela gerar o boletim ([falhas de controle](falhas-de-controle-2026.md)).

## 1. Recontagem com um segundo leitor

Se o leitor de boletins do projeto tivesse um erro, todas as contas teriam o mesmo erro. Por isso um segundo leitor foi escrito a partir da especificação oficial (`spec/v2/bu.asn1`), sem usar nada do primeiro. Ele recusa qualquer campo inesperado ou byte sobrando.

- **998.414 boletins** lidos, 499.207 por turno, sem erro de estrutura.
- **Presidente: 0 diferença** por seção, município, UF e Brasil, nos dois turnos.
- **Soma de votos igual ao comparecimento** em todos os cargos (no Senado, dois votos por eleitor).
- **Sequência de hashes dos votos**, gravada em cada boletim, recalculada: nenhuma falha.
- **Teste do próprio leitor:** um voto alterado ou um byte a mais foi detectado nos 56 pacotes.

**Boletins iguais entre seções?** No 1º turno, com todos os cargos e 100 votantes ou mais, nenhum par dentro da mesma UF. No 2º turno, com uma só disputa, 10.662 pares da mesma UF têm votos iguais para presidente. O acaso daria cerca de 10.648.

**Detalhe a esclarecer:** dois boletins do 2º turno, ES 57932/0009/0112 e SP 61654/0014/0250, têm código de carga que não aparece no próprio histórico de cargas. São os únicos com urna do tipo "reserva encerrando seção".

Nos outros cargos, aptos, comparecimento e brancos são iguais ao arquivo oficial por município e zona ([coerência entre cargos](coerencia-cargos-2026.md)); o voto por candidato não foi comparado.

Código: `scripts/ele2026/recontagem_independente/`. Para refazer, em Linux e com o `uv` instalado: `bash scripts/ele2026/recontagem_independente/run.sh saida`. Baixa 5,26 GB do acervo, confere o `SHA512SUMS`, reconta e compara; termina com erro se algo diferir.

## 2. Totais oficiais baixados de novo

- **23.144 arquivos** (resultado e versão assinada, Brasil, 28 UFs e 5.757 municípios, dois turnos), todos iguais aos de outubro.
- **11.572 assinaturas válidas**, com a mesma chave.
- **12.775 versões** guardadas na noite do 2º turno: nenhuma contagem diminuiu. O número é menor que as 15.682 da análise de outubro porque as versões de um dos dois coletores não estavam disponíveis nesta releitura.
- **9.365 versões com votos** refeitas pela soma dos boletins: 9.279 batem exatamente, e 86 ficam dentro do intervalo das seções totalizadas no mesmo segundo. A hora usada vem do próprio TSE, portanto isso prova coerência, não independência.
- **Emissão depois da totalização:** 7 boletins do 2º turno e 48 do 1º têm hora de emissão posterior à própria totalização. Dos 48, 45 são de MT, onde [urnas estavam com o relógio adiantado](auditoria-consistencia-bu-2026.md).
- **Lista de revogação:** o TSE responde 403. Uma cópia da lista da AC DIVULGACAO, de 06/11/2026, está no Internet Archive: assinatura válida e nenhum certificado revogado. A da autoridade acima dela não foi obtida.

**Código desta conferência:** ainda não publicado. Os números vêm de execução de 19/12/2026. A verificação das assinaturas pode ser refeita com `scripts/ele2026/verificar_jws.py`.

## 3. Pacotes do 1º turno: o que mudou em 22/10

O Internet Archive guardou os pacotes de 23 das 28 UFs com data de 07/10. Os que o TSE serve hoje são de 22/10 ou depois. Não encontramos aviso da troca. Das outras cinco UFs (BA, GO, MG, RJ e RN) não há cópia antiga. Comparamos o índice de cada pacote: nome, tamanho e CRC-32 de cada arquivo.

**22 UFs comparadas, com o exterior** (AC, AL, AM, AP, CE, DF, ES, MA, MS, MT, PA, PB, PE, PI, PR, RO, RR, RS, SC, SE, TO e ZZ, o exterior). **SP não pôde ser comparado.** O Internet Archive tem uma única cópia do pacote de SP, capturada em 11/10/2026 às 19:14:45 UTC (18.978.325.642 bytes, digest `NRM2I2BM4Y7V6PC4Y3YAPVNRJVL3NQ2C` no índice CDX). Em 19/12 fizemos seis tentativas, uma a cada 25 minutos, e mais uma depois disso. Todas falharam: o servidor respondeu 502, 503 ou não respondeu. Sem o índice do arquivo não há como saber se o pacote de SP mudou. Quem quiser repetir: `python3 scripts/ele2026/comparar_pacotes_arquivados.py --ufs SP`.

| Arquivo | Comparados | Iguais | Diferentes ou removidos | Acrescentados |
|---|---:|---:|---:|---:|
| Boletim de urna (BU) | 246.537 | 246.537 | 0 | 0 |
| Registro Digital do Voto (RDV) | 246.536 | 246.536 | 0 | 1 |
| Log | 246.537 | 246.537 | 0 | 0 |
| Assinaturas | 246.537 | 246.537 | 0 | 0 |
| Imagem do BU | 0 | 0 | 0 | 246.537 |

**Conclusão:** a troca de 22/10 acrescentou as imagens dos boletins. No MA entrou também o registro de votos da seção 07846/0074/0228, que faltava.

**Limites:** o CRC-32 pega mudança acidental ou descuidada, mas não é um hash criptográfico. Para MG e MA, que foram trocados de novo em 03/11, não há cópia da versão que ficou no ar entre 22/10 e 03/11.

Código: `scripts/ele2026/comparar_pacotes_arquivados.py`.

## 4. Seções assinadas mais de uma hora depois

No 2º turno, 184 seções têm a assinatura da urna mais de uma hora depois da emissão do boletim. O log de cada uma foi lido e comparado com uma seção da mesma zona.

| O que o log mostra | Seções |
|---|---:|
| Urna ligada, parada na pergunta sobre a qualidade do boletim impresso | 142 |
| Urna desligada ou reiniciada, retomada depois | 23 |
| Falha na impressora | 8 |
| Resultado recuperado na mesma urna (Recuperador de Dados) | 6 |
| Mídia levada a outra urna | 3 |
| Urna de contingência assumiu | 1 |
| Bateria crítica durante a gravação | 1 |

Depois da emissão, **nenhum voto e nenhuma habilitação de eleitor**. Os votos no log são iguais ao comparecimento nas 184. O log não explica por que o mesário demorou a responder nas 142.

**Código desta conferência:** ainda não publicado. Os números vêm de execução de 19/12/2026.

## 5. Dados abertos

- **1.465 recursos** de 2022 e 2026 responderam normalmente. Nenhum recurso excluído foi encontrado. Um recurso criado e apagado entre duas capturas não seria visto.
- **Votos por seção, zona e município** iguais aos boletins, nos dois turnos.
- **Produtos regerados:** o perfil de comparecimento mudou em 13/11 e 27/11. É base de cadastro, não de urna. Não há mudança nos votos de presidente.

Detalhes em [dados abertos x BU](confronto-dados-abertos-2026.md).

**Código desta conferência:** ainda não publicado. Os números vêm de execução de 19/12/2026.

## 6. Releitura byte a byte dos boletins

Entre 19 e 22/12/2026, cada BU e cada arquivo de assinatura foi baixado de novo dos zips do TSE e teve o SHA-512 comparado com o [acervo de 05/11](acervo-bu-2026.md). Igualdade de SHA-512 significa os mesmos bytes, então a conferência de assinatura feita em novembro continua valendo para o que o TSE servia no momento em que cada UF foi lida. As UFs foram lidas em horas e dias diferentes.

- **2º turno, concluído:** 998.414 arquivos nas 28 UFs (499.178 `-bu.dat`, 499.178 `-vota.vsc`, 29 `-busa.dat` e 29 `-sa.vsc`), o mesmo número de linhas do manifesto. **0 diferença, 0 ausente, 0 novo.**
- **1º turno, concluído em 22/12:** 998.414 arquivos nas 28 UFs (499.176 `-bu.dat`, 499.176 `-vota.vsc`, 31 `-busa.dat` e 31 `-sa.vsc`), com a contagem de cada UF igual à do manifesto. **0 diferença, 0 ausente, 0 novo.** De AC a PR, em ordem alfabética, a leitura foi entre 19 e 20/12; de RJ em diante, entre 21 e 22/12.

**Como essa leitura foi feita.** Um script de uso único leu só os trechos necessários de cada zip (requisições com `Range` e `If-Range`), com no máximo três conexões ao TSE, e comparou o SHA-512 com o manifesto. Ele não registrou o `ETag` de cada zip, e recomeçava a UF se o servidor respondesse com outra versão. Nomes fora do padrão `-bu.dat`, `-busa.dat`, `-vota.vsc` e `-sa.vsc` não eram contados. As linhas de registro de AC, AL, AM e AP do 2º turno (38.884 arquivos) foram refeitas à mão a partir da saída original, então não servem como registro bruto. Por isso essas quatro UFs, e também o exterior, foram lidas de novo com o comando abaixo entre 21 e 22/12: 41.504 arquivos, todos com o SHA-512 do manifesto e assinatura válida. As outras 23 UFs do 2º turno e todo o 1º turno ainda não foram relidos com ele.

**Nomes fora do padrão, conferidos em 21/12.** O índice dos 56 zips foi lido de novo com `conferir_acervo_bu.py confrontar`. Os 1.996.828 BUs e assinaturas têm o tamanho e o CRC-32 do manifesto, e os 56 `ETag` são os mesmos de novembro. Nenhum nome aparece repetido. O 1º turno não tem nenhum arquivo além dos esperados. O 2º turno tem **77 arquivos `.id`** de 47 bytes, em 19 UFs. Todos foram lidos: o conteúdo é só o próprio nome, que é o identificador do pacote de uma seção no portal de resultados. Não têm voto nem assinatura. Em 76 deles o identificador contém por acaso o trecho `-bu` e no outro `-log`, o que sugere que entraram por um filtro de nomes na montagem do zip. Isso é inferência, não informação do TSE.

**Como refazer.** O comando abaixo faz a mesma comparação, verifica de novo as assinaturas e não depende daquele script. A pasta `acervo` precisa dos dois manifestos, dos dois resumos e do `SHA512SUMS` da [versão `acervo-bu-2026`](acervo-bu-2026.md).

```sh
python scripts/ele2026/conferir_acervo_bu.py conferir --acervo acervo --tse --estado registros --conexoes 3
```

- **Registro por UF.** Cada turno e UF gera um JSON em `registros`, com `ETag`, `Last-Modified`, tamanho e número de membros do zip, hora da leitura, arquivos esperados, conferidos, novos, ausentes e diferentes, nomes fora do padrão e nomes repetidos.
- **Retomada.** Se a leitura parar, o mesmo comando continua. Uma UF só é pulada se o registro dela não tem problema, cobre todos os arquivos do manifesto e o zip ainda tem o mesmo `ETag` e tamanho.
- **Fechamento.** O código de saída é 0 só com as 28 UFs dos dois turnos conferidas e nenhum problema. UF não conferida, nome repetido ou nome fora do padrão conta como problema. Os `.id` só são aceitos quando têm o tamanho e o CRC-32 do próprio nome. Isso indica que o conteúdo é o nome, mas não prova, porque um CRC-32 pode ser forjado. Nos 77 de hoje, a prova é a leitura completa descrita acima.
- **Troca do zip.** Todas as requisições ficam presas ao `ETag` visto no começo, e ele é lido de novo no fim. Se o servidor responder com outra versão, a UF é abandonada e registrada como erro, sem misturar as duas. Uma troca feita depois da leitura de uma UF só aparece quando o comando roda de novo e compara os `ETag`.

Código: `scripts/ele2026/conferir_acervo_bu.py`.
