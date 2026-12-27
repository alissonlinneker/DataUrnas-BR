# O 22 pode ter ganhado? Cenários, simulações e limites

Estudo de 19/12/2026 com os dados das 499.207 seções do 2º turno. Todas as simulações foram feitas nos dois sentidos, a favor do 13 e a favor do 22. Auditoria independente, não orientação jurídica.

## Resposta curta

**Com os arquivos públicos, não dá para descartar por completo que o vencedor tenha sido outro. Também não há nenhuma evidência de que tenha sido.** As duas frases precisam andar juntas.

Testamos as formas de inverter o resultado. Quase todas deixariam rastro, e o rastro não aparece. Sobra um tipo de cenário: **um programa adulterado na origem, que soubesse quando estava sendo testado e agisse igual em quase todas as urnas, ou, nos dois turnos, em boa parte delas ou só em São Paulo ou no Sudeste.** Ele exigiria participação interna. Não encontramos sinal dele, mas os dados publicados não permitem excluí-lo.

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

| Parte dos votos do vencedor trocada em cada urna | Votos por urna, em média | Mínimo de urnas | Chance de nenhuma cair entre as 648 | Entre as 51 com biometria |
|---|---:|---:|---:|---:|
| 100% (impossível de esconder) | 261,3 | 8.478 (1,7%) | 1 em 67 mil | 41,7% |
| 50% | 122,6 | 18.071 (3,6%) | 4 em 100 bilhões | 15,3% |
| 25% | 56,6 | 39.113 (7,8%) | praticamente zero | 1,6% |
| 10% | 19,3 | 114.651 (23,0%) | praticamente zero | praticamente zero |
| 5% | 7,6 | 293.344 (58,8%) | praticamente zero | praticamente zero |

**Regra do mínimo.** As urnas são tomadas da que tem mais votos do vencedor para a que tem menos. De cada uma sai a parte indicada, em votos inteiros, arredondada para baixo. A soma para quando chega a 2.215.096. É o caso mais favorável a quem quisesse alterar poucas urnas: se as urnas fossem as médias, e não as maiores, seriam 17.210 com 100% e 34.419 com 50%.

**As 51 urnas com biometria, sozinhas, não bastam.** Uma troca de 100% nas maiores urnas teria 41,7% de chance de não passar por nenhuma delas. Quem sustenta a conclusão são as 648.

A conta supõe sorteio simples. No teste real, parte das urnas foi escolhida por entidades, e algumas seções foram excluídas do sorteio. A coluna da biometria importa porque é o teste mais parecido com a votação real.

Além do teste, há os dados, e o que eles dizem depende de quando a troca teria sido feita:

- **Só no 2º turno.** A [simulação](virada-2026-probabilidades.md#6-quanta-fraude-seria-necessária-e-se-ela-apareceria) mostra que uma troca em 50% das seções ou menos não combina com a dispersão da variação entre os turnos.
- **Nos dois turnos, nas mesmas urnas.** A variação entre turnos cancela a troca e não mostra nada. A comparação do 2º turno de 2022 com o de 2026 exclui a troca em 25% das seções ou menos, quando elas estão espalhadas pelo país. Não exclui a espalhada por metade delas, nem a feita só em São Paulo (20,8% das seções) ou só no Sudeste ([limites de detecção](limites-deteccao-2026.md)). Nesse caso, o argumento é o teste de integridade, que também houve no 1º turno.

**Conclusão: não combina com os dados se feita só no 2º turno. Se feita nos dois, é muito improvável pelo teste de integridade, desde que o programa não distinguisse o teste (ver 1d).**

### 1b. Só nas urnas do certificado vencido

Seria preciso desviar, em média, 8,88 pontos percentuais em todas as urnas UE2013 e UE2015 (sem o exterior). Nos mesmos locais de votação, a mudança delas entre os turnos difere das outras em -0,13 ponto, com intervalo de -0,42 a +0,17. Essa medida não vê uma troca feita nos dois turnos. A que vê é a mudança de 2022 para 2026: +0,09 ponto, de -0,35 a +0,53. No nível, elas deram ao 13 meio ponto a mais que as vizinhas (+0,66 no 1º turno e +0,53 no 2º), perto do que já ocorria em 2022 (+0,44) e muito abaixo de 8,88 ([estudo](ac-urna-vencida-2026.md#as-urnas-da-autoridade-vencida-votam-diferente)). Essa comparação cobre poucos locais, quase todos em SP. **Conclusão: muito improvável. O certificado vencido, sozinho, não explica uma inversão.**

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
| 2022, real | 0,499 | 0,411 | 0,088 |
| **2026, real** | **0,471** | **0,399** | **0,072** |
| 2022 com 500 mil votos criados para o 13 | 0,512 | 0,399 | 0,112 |
| 2022 com 1 milhão | 0,525 | 0,388 | 0,137 |
| 2022 com 4,43 milhões | 0,621 | 0,305 | 0,316 |

São 450.883 seções iguais nos dois anos, com erro padrão perto de 0,002 em cada inclinação. A vantagem do 13 entre os eleitores a mais foi **menor** em 2026 que em 2022. Nada parecido com o que 4,43 milhões de votos criados causariam.

Comparando por zona, e não por local, a diferença subiu de 0,108 em 2022 para 0,234 em 2026. Como ela some dentro do mesmo local, a leitura mais simples é que o comparecimento cresceu mais em bairros onde o 13 é mais forte. É uma interpretação, não uma prova.

**Limite:** a simulação supõe que os votos criados variam ao acaso de seção para seção. Um programa que acrescentasse a mesma quantidade exata em seções vizinhas escaparia deste teste. Ele ainda deixaria eleitores ausentes constando como votantes, o que pode ser conferido no caderno de votação.

**Conclusão: sem sinal nos dados, e verificável com documento de papel.**

## Cenário 3: alterar depois da urna

Trocar boletins ou mexer na soma deixaria diferença entre o boletim assinado, o impresso na seção e o total. Os 998.414 boletins dos dois turnos somam exatamente o resultado oficial, e as assinaturas conferem. **Conclusão: alteração na soma, descartada. Troca de boletins por quem não controla as chaves, descartada pela assinatura.** Troca por quem controla a emissão de chaves só apareceria no boletim impresso. Até agora, 38 boletins do 1º turno foram comparados com o papel, e todos conferem ([fontes externas](confronto-fontes-externas.md)). Do 2º turno, nenhum.

## Resumo

| Cenário | Inverteria o resultado? | Deixaria rastro? | Rastro encontrado? |
|---|---|---|---|
| 1a. Troca em parte das urnas, só no 2º turno | Sim | Sim, nos votos e no teste de integridade | Não |
| 1a. Troca em parte das urnas, nos dois turnos | Sim | Sim, no teste de integridade; nos votos, só se feita em cerca de 25% das seções ou menos, espalhadas pelo país; não se feita só em São Paulo ou só no Sudeste | Não |
| 1b. Só nas urnas do certificado vencido | Sim, com 8,88 pontos | Sim | Não |
| 1c. Troca em todas, sem distinguir o teste | Sim | Sim, no teste de integridade | Não |
| **1d. Troca em todas, ou, nos dois turnos, em metade delas ou só em São Paulo ou no Sudeste, menos no teste** | **Sim** | **Não nos arquivos públicos** | **Não verificável** |
| 2a. Mesas enchendo seções | Não alcança | Sim | Não |
| 2b. Votos criados pelo programa | Sim | Nos votos, só se desiguais entre seções e feitos só no 2º turno; no caderno, sempre | Não nos votos; caderno não conferido |
| 3. Alteração depois da urna | Sim | Na soma, sim; em boletim trocado por quem controla as chaves, só no papel | Não na soma nem nas assinaturas; papel conferido em 38 seções do 1º turno |

## Qual é a probabilidade?

**Não existe um número honesto.** Seria preciso supor, antes de olhar os dados, a chance de alguém ter adulterado o programa. O resultado só repetiria essa suposição. O que os dados permitem dizer:

- os cenários que deixam rastro perdem força, porque o rastro não aparece;
- o cenário 1d não ganha nem perde força: os dados seriam iguais com ou sem ele;
- não ter como descartar não é indício de que aconteceu.

As pesquisas de véspera não decidem. Davam o 22 com 50,8% a 51% dos votos válidos, e o resultado foi 48,21%. O erro, de cerca de 2,8 pontos, está entre os maiores já vistos num 2º turno presidencial, e sozinho não prova nada ([detalhes](virada-2026-probabilidades.md#4-pesquisas-de-véspera)).

## O que resolveria a dúvida

1. **Perícia em urnas usadas**, com o programa lido por equipamento externo. O pedido de verificação tem de ser feito até 07/01/2027, e os lacres só são obrigatórios até [12/01/2027](ac-urna-vencida-2026.md#checklist-o-que-precisa-ser-preservado-e-respondido).
2. **Compilação refeita por terceiros** a partir do código inspecionado, para comparar com o que foi lacrado.
3. **Atas, vídeos e arquivos** das 648 urnas testadas em cada turno.
4. **Amostra do caderno de votação** comparada com a lista de quem consta como votante.

## Como refazer

O script lê arquivos derivados que ficam fora do git, por serem grandes ([efeito da urna](efeito-urna-2026.md) explica como gerá-los). Num clone limpo, só o resultado está disponível.

```sh
uv run --no-project --with duckdb --with pandas --with numpy --with pytz \
  python scripts/ele2026/cenarios_inversao.py
```

Resultado em `data/parquet/2026/t2/cenarios_inversao.json`. As seções entram em ordem fixa e a semente é fixa, então duas execuções na mesma máquina dão o mesmo arquivo.

## Correções de 21/12/2026

- **Mínimo de urnas do cenário 1a.** A tabela dividia o total pela média de votos do vencedor por urna, e isso não é o mínimo. Agora parte das urnas com mais votos.

| Parte trocada | Urnas, antes e agora | Nenhuma entre as 648, antes e agora | Nenhuma entre as 51, antes e agora |
|---|---|---|---|
| 100% | 17.210; 8.478 | 1 em 7,6 bilhões; 1 em 67 mil | 16,7%; 41,7% |
| 50% | 34.419; 18.071 | praticamente zero; 4 em 100 bilhões | 2,6%; 15,3% |
| 25% | 68.837; 39.113 | praticamente zero nas duas | 0,05%; 1,6% |
| 10% | 172.091; 114.651 | praticamente zero nas duas | praticamente zero nas duas |

- **Premissa da simulação.** O texto dizia "não é compatível com os dados" sem avisar que a simulação supõe o 1º turno sem alteração. A conclusão do 1a foi separada em dois casos.
- **Tabela do 2b.** Dois motivos. As consultas não tinham ordem fixa, e o resultado mudava um pouco a cada execução. E os aptos de 2022 no 1º turno não somavam parte dos eleitores em trânsito, o que tirava seções da comparação (445.359; agora 450.883). A diferença de 2022 passa de 0,090 para 0,088, a de 2026 de 0,073 para 0,072, e as simulações mudam até 0,002. Por zona, de 0,110 e 0,235 para 0,108 e 0,234.
