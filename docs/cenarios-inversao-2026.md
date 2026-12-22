# O 22 pode ter ganhado? Cenários, simulações e limites

Estudo de 19/12/2026 com os dados das 499.207 seções do 2º turno. Todas as simulações foram feitas nos dois sentidos, a favor do 13 e a favor do 22. Auditoria independente, não orientação jurídica.

## Resposta curta

**Com os arquivos públicos, não dá para descartar por completo que o vencedor tenha sido outro. Também não há nenhuma evidência de que tenha sido.** As duas frases precisam andar juntas.

Testamos as formas de inverter o resultado. Quase todas deixariam rastro, e o rastro não aparece. Sobra um tipo de cenário: **um programa adulterado na origem, igual em quase todas as urnas, que soubesse quando estava sendo testado.** Ele exigiria participação interna. Não encontramos sinal dele, mas os dados publicados não permitem excluí-lo.

Esse cenário não tem lado. O mesmo programa poderia ter aumentado a votação do 22, e a vitória real do 13 ter sido maior.

## Quantos votos seriam necessários

A margem foi de 4.430.191 votos.

| Mecanismo | Votos necessários | Média por seção |
|---|---:|---:|
| Trocar voto de um candidato para o outro | 2.215.096 | 4,4 |
| Criar votos de quem não compareceu | 4.430.192 | 8,9 |

## Cenário 1: troca de votos dentro da urna

### 1a. Só em parte das urnas

Uma urna só pode trocar os votos que tem. Por isso há um mínimo de urnas, e elas poderiam cair no teste de integridade, que examinou 648 urnas no 2º turno.

| Parte dos votos do vencedor trocada em cada urna | Votos por urna | Mínimo de urnas | Chance de nenhuma cair entre as 648 | Entre as 51 com biometria |
|---|---:|---:|---:|---:|
| 100% (impossível de esconder) | 128,7 | 17.210 (3,4%) | 1 em 7,6 bilhões | 16,7% |
| 50% | 64,4 | 34.419 (6,9%) | praticamente zero | 2,6% |
| 25% | 32,2 | 68.837 (13,8%) | praticamente zero | 0,05% |
| 10% | 12,9 | 172.091 (34,5%) | praticamente zero | praticamente zero |

A conta supõe sorteio simples. No teste real, parte das urnas foi escolhida por entidades, e algumas seções foram excluídas do sorteio. A coluna da biometria importa porque é o teste mais parecido com a votação real.

Além do teste, há os dados. A [simulação anterior](virada-2026-probabilidades.md#6-quanta-fraude-seria-necessária-e-se-ela-apareceria) mostra que trocas em 50% das seções ou menos espalhariam a variação entre os turnos muito além do observado. **Conclusão: não é compatível com os dados.**

### 1b. Só nas urnas do certificado vencido

Seria preciso desviar, em média, 8,88 pontos percentuais em todas as urnas UE2013 e UE2015. Nos mesmos locais de votação, a mudança delas entre os turnos difere das outras em -0,13 ponto, com intervalo de -0,42 a +0,17 ([estudo](ac-urna-vencida-2026.md#as-urnas-da-autoridade-vencida-votam-diferente)). Essa comparação cobre poucos locais, quase todos em SP. **Conclusão: muito improvável. O certificado vencido, sozinho, não explica uma inversão.**

### 1c. Em todas as urnas, pouco em cada uma

Esta forma não aparece na estatística dos resultados. Mas apareceria no teste de integridade, se o programa agisse também ali. Seria preciso trocar 3,57% dos votos do prejudicado. Com 83% do eleitorado em cédulas, o mínimo da norma, o esperado no 2º turno seria:

| Parte das cédulas de teste marcada para o prejudicado | Trocas esperadas | Urnas com divergência esperadas, de 648 |
|---:|---:|---:|
| 5% | 305 | 243 |
| 10% | 611 | 395 |
| 25% | 1.527 | 587 |
| 40% | 2.443 | 633 |

Os [relatórios do TCU](teste-integridade-tcu-2026.md) registram divergência em ao menos 38 urnas, quase todas atribuídas a erro de digitação, e os casos descritos vão nos dois sentidos. No 2º turno, uma ficou sem explicação concluída. **Conclusão: um programa que trocasse votos sempre, inclusive no teste, teria sido percebido.**

### 1d. Em todas as urnas, exceto quando testadas

É o cenário que sobra. O programa teria de agir na votação real e se comportar bem no teste.

**O que o dificulta:**

- exige acesso à compilação ou à geração dos programas, e silêncio de quem participou;
- o código é aberto à inspeção das entidades fiscalizadoras dentro do TSE;
- 51 urnas foram testadas com biometria de eleitores, o teste mais parecido com a votação real.

**O que o mantém aberto:**

- [a compilação e a geração de chaves estão fora dos testes públicos](testes-publicos-seguranca.md);
- [nenhum arquivo publicado prova qual programa rodou](hash-software-urna-2026.md);
- os arquivos das urnas do teste são vedados ao público;
- não existe registro do voto feito fora do programa.

**Conclusão: possível em teoria, sem nenhuma evidência, e impossível de descartar com dados públicos.**

## Cenário 2: criar votos de quem não compareceu

Houve 30.509.005 ausentes. Seria preciso que 12,7% dos ausentes verdadeiros aparecessem como votantes, todos para o mesmo candidato.

### 2a. Seções "enchidas" por mesários

Só 639 seções tiveram comparecimento de 95% ou mais. Nelas, o 13 teve 72.824 votos ao todo. Mesmo que **todos** fossem falsos, seriam 1,6% do necessário. Uma fraude mais leve, espalhada por muitas mesas, exigiria dezenas de milhares de mesas coniventes. **Conclusão: descartado como forma de inverter o resultado.**

### 2b. Votos criados pelo programa, espalhados

Quando uma seção tem eleitores a mais no 2º turno, esses votos se dividem entre os candidatos. Se fossem criados para um lado, iriam só para ele. Comparamos seções do mesmo local de votação:

| Dados | Votos do 13 por eleitor a mais | Votos do 22 | Diferença |
|---|---:|---:|---:|
| 2022, real | 0,500 | 0,410 | 0,090 |
| **2026, real** | **0,471** | **0,398** | **0,073** |
| 2022 com 500 mil votos criados para o 13 | 0,513 | 0,399 | 0,114 |
| 2022 com 1 milhão | 0,526 | 0,387 | 0,139 |
| 2022 com 4,43 milhões | 0,621 | 0,305 | 0,316 |

São 445.359 seções iguais nos dois anos, com erro padrão perto de 0,002 em cada inclinação. A vantagem do 13 entre os eleitores a mais foi **menor** em 2026 que em 2022. Nada parecido com o que 4,43 milhões de votos criados causariam.

Comparando por zona, e não por local, a diferença subiu de 0,110 em 2022 para 0,235 em 2026. Como ela some dentro do mesmo local, a leitura mais simples é que o comparecimento cresceu mais em bairros onde o 13 é mais forte. É uma interpretação, não uma prova.

**Limite:** a simulação supõe que os votos criados variam ao acaso de seção para seção. Um programa que acrescentasse a mesma quantidade exata em seções vizinhas escaparia deste teste. Ele ainda deixaria eleitores ausentes constando como votantes, o que pode ser conferido no caderno de votação.

**Conclusão: sem sinal nos dados, e verificável com documento de papel.**

## Cenário 3: alterar depois da urna

Trocar boletins ou mexer na soma deixaria diferença entre o boletim assinado, o impresso na seção e o total. Os 998.414 boletins dos dois turnos somam exatamente o resultado oficial. **Conclusão: descartado nos dados publicados.**

## Resumo

| Cenário | Inverteria o resultado? | Deixaria rastro? | Rastro encontrado? |
|---|---|---|---|
| 1a. Troca em parte das urnas | Sim | Sim | Não |
| 1b. Só nas urnas do certificado vencido | Sim, com 8,88 pontos | Sim | Não |
| 1c. Troca em todas, sem distinguir o teste | Sim | Sim, no teste de integridade | Não |
| **1d. Troca em todas, menos no teste** | **Sim** | **Não nos arquivos públicos** | **Não verificável** |
| 2a. Mesas enchendo seções | Não alcança | Sim | Não |
| 2b. Votos criados pelo programa | Sim | Sim, e no caderno de votação | Não |
| 3. Alteração depois da urna | Sim | Sim | Não |

## Qual é a probabilidade?

**Não existe um número honesto.** Seria preciso supor, antes de olhar os dados, a chance de alguém ter adulterado o programa. O resultado só repetiria essa suposição. O que os dados permitem dizer:

- os cenários que deixam rastro perdem força, porque o rastro não aparece;
- o cenário 1d não ganha nem perde força: os dados seriam iguais com ou sem ele;
- não ter como descartar não é indício de que aconteceu.

As pesquisas de véspera não decidem. Davam o 22 com 50,8% a 51% dos votos válidos, e o resultado foi 48,21%. O erro, de cerca de 2,8 pontos, é menor que outros já vistos no Brasil ([detalhes](virada-2026-probabilidades.md#4-pesquisas-de-véspera)).

## O que resolveria a dúvida

1. **Perícia em urnas usadas**, com o programa lido por equipamento externo. Exige preservá-las antes de [12/01/2027](ac-urna-vencida-2026.md#checklist-o-que-precisa-ser-preservado-e-respondido).
2. **Compilação refeita por terceiros** a partir do código inspecionado, para comparar com o que foi lacrado.
3. **Atas, vídeos e arquivos** das 648 urnas testadas em cada turno.
4. **Amostra do caderno de votação** comparada com a lista de quem consta como votante.

## Como refazer

```sh
uv run --no-project --with duckdb --with pandas --with numpy --with pytz \
  python scripts/ele2026/cenarios_inversao.py
```

Resultado em `data/parquet/2026/t2/cenarios_inversao.json`.
