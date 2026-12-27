# O certificado vencido, explicado para quem não é da área

O TSE usou nos dois turnos de 2026 uma autoridade de certificação vencida em 18/07/2026. Esta página explica, sem exigir conhecimento técnico, para que ela serve, o que o vencimento muda e o que não muda. Os números e as fontes completas estão em [certificado vencido da AC URNA](ac-urna-vencida-2026.md).

![Onde o certificado vencido entra na votação, o que continua funcionando e o que se perde](assets/2026-certificado-vencido.svg)

## Resposta curta

- **É grave?** Sim, como falha de controle. Um prazo de segurança venceu, nada parou, não localizamos aviso público, e o TSE ainda não mostrou o ato que autorizou.
- **Prova fraude?** Não. Nenhum voto, boletim ou soma alterados foi encontrado.
- **Dava para perceber?** Sim. Um comando de uma linha acusa o vencimento, e o TSE tinha a data desde 2011.
- **Todas as urnas?** Não. São as dos modelos UE2013 e UE2015: 199.942 boletins nos dois turnos, um em cada cinco.

## Para que serve esse certificado

Pense em um documento com firma reconhecida em cartório:

| Na vida comum | Na eleição |
|---|---|
| O documento | O boletim de urna, com os votos da seção |
| A assinatura de quem fez o documento | A assinatura digital da urna |
| O reconhecimento de firma, que diz de quem é a assinatura | O certificado da urna |
| O cartório | A autoridade certificadora: a **AC URNA**, do próprio TSE |
| A autorização do cartório, com prazo | A validade da AC URNA, **vencida em 18/07/2026** |

A assinatura protege o boletim: se alguém mudar um número, ela deixa de conferir. O certificado responde a outra pergunta: **essa assinatura é mesmo de uma urna da Justiça Eleitoral?** O prazo existe para que uma chave antiga não valha para sempre. Se ela vazar ou for copiada, o prazo limita o estrago.

A comparação tem um limite: aqui o "cartório", a urna e a contagem são da mesma instituição.

## "Se não compromete a segurança, para que serve o certificado?"

É a pergunta certa, e a resposta está no material do próprio TSE. O manual de 2026 diz que é o certificado que "permite a validação independente das assinaturas dos arquivos". Para quem está fora do tribunal, não existe outra assinatura que dê para conferir ([detalhes](resposta-tse-certificado-2026.md)).

As duas coisas são verdadeiras ao mesmo tempo:

- **O vencimento não estraga a conta.** A assinatura continua conferindo, porque a chave é a mesma.
- **O vencimento retira uma garantia.** Um prazo que pode ser estendido depois de vencido deixa de limitar o uso da chave. O TSE afirma que "revalidou o uso do certificado, sem alterar sua data", e a norma interna manda os sistemas aceitarem essa "validade estendida e excepcional" ([regra por regra](regras-ac-urna-2026.md#a-exceção)). O ato de revalidação, com data e autor, não foi mostrado.

## O que um programa comum acusa

Fizemos o teste em 22/12/2026 com o OpenSSL, programa livre usado no mundo todo, e com o certificado real de uma urna que votou em Alagoas no 2º turno (município 28894, zona 31, seção 139).

| Data usada na conferência | Resposta do programa |
|---|---|
| 01/07/2026, antes do vencimento | `OK` |
| **25/10/2026, dia do 2º turno** | **`error 10 at 1 depth lookup: certificate has expired`** |
| Sem olhar a data | `OK` |

Outra urna do mesmo município (zona 31, seção 159) tem certificado emitido em 09/09/2026, **53 dias depois** do vencimento da autoridade. Esse não passa em data nenhuma: antes dele o certificado ainda não existia, e depois a autoridade já estava vencida.

**O que isso prova:** o vencimento é fácil de detectar. O certificado só passa se o programa não comparar a validade da autoridade com a data da conferência. **O que não prova:** que o sistema do TSE tenha mostrado esse aviso a alguém. [Como repetir](#como-repetir-os-testes).

## Etapa por etapa: deveria ter parado?

| Etapa | O certificado entra aqui? | Funciona com ele vencido? | O que os dados mostram |
|---|---|---|---|
| **Compilar o programa** (31/08 a 04/09) | Não. Ele entra na conferência da partida da urna, mais abaixo | **Sim.** Compilador não confere validade de certificado | Compilamos um programa com o certificado vencido dentro, com todos os avisos ligados: 0 avisos |
| **Assinar e lacrar os sistemas** (04/09) | **Sim.** A norma da autoridade prevê certificados para o "encadeamento de segurança de software" das urnas de 2009 a 2015. Na UE2015, documento do TSE de 2021 mostra que eles conferem a partida e o sistema da urna | Sim | 48 dias depois do vencimento. Era a hora de informar as entidades presentes. Não há registro público de que isso foi feito |
| **Emitir o certificado de uma urna** | **Sim, é a função dele** | Depende do sistema. Um controle de validade deveria recusar | **54 certificados emitidos depois do vencimento.** É a falha mais clara |
| **Carregar a urna** (15/09 a 25/10, 2º turno) | Não sabemos se é conferido | Sim, foi o que ocorreu | 99.929 urnas (99.957 seções) carregadas de 59 a 99 dias depois; no 1º turno, as urnas das 99.985 seções também foram carregadas depois do vencimento. Nenhum aviso em 18,7 milhões de linhas de log (leitura única, sem script publicado) |
| **Ligar a urna e votar** | **Sim, na UE2015**: o módulo de segurança usa essas chaves para conferir o programa de partida, o carregador e o sistema. O documento não diz se ele olha a validade ([fonte](ac-urna-vencida-2026.md#o-certificado-vencido-e-o-software-da-urna)) | Sim, foi o que ocorreu | Nenhuma mensagem de vencimento nos logs das 183 urnas examinadas |
| **Assinar o boletim** | **Sim** | Sim. A chave da urna continua igual | 199.942 boletins assinados, com assinatura que confere |
| **Receber e somar no TSE** | Deveria conferir | Só se a data não for exigida, ou se bastar ela na emissão | Todos foram aceitos e somados. A norma manda os sistemas aceitarem o certificado vencido por exceção. Como a recepção foi configurada não é público |
| **Conferir de fora** | **Sim** | Só ignorando a data | O programa que o TSE oferece ao público não olha a data |

**Correção (26/12/2026).** A tabela dizia não haver sinal de que o certificado fosse usado na compilação ou para ligar a urna. O documento do TSE de 2021 mostra a ligação com a partida da UE2015.

**A contagem poderia ter acontecido?** Tecnicamente, sim, e aconteceu. Contar votos não depende do certificado. O que depende dele é a garantia de que o boletim saiu de uma urna reconhecida. Somamos de novo todos os boletins e o total é igual ao oficial.

**A eleição poderia ter ocorrido assim pela lei?** Não encontramos resolução que proíba. Uma norma interna do TSE permite, por exceção, usar o certificado vencido ([regra por regra](regras-ac-urna-2026.md#a-exceção), [leitura das normas](ac-urna-vencida-2026.md#a-eleição-poderia-ter-ocorrido-assim)).

## O que muda com o certificado vencido

| Continua valendo | Perde força | Já não dava para saber, mesmo com ele válido |
|---|---|---|
| A assinatura mostra se o boletim foi alterado depois de assinado | A garantia de procedimento: a chave foi usada fora do prazo | Qual programa rodou dentro da urna |
| A soma dos boletins pode ser refeita por qualquer pessoa | A confiança nos 98 boletins com certificado emitido depois do vencimento | Se alguém com acesso à chave da autoridade criou uma identidade falsa de urna |
| O boletim impresso pode ser comparado com o publicado | A credibilidade do controle: um prazo que não barra nada não é barreira | O que aconteceu na emissão das chaves, que não tem registro público |

## O que pode ter acontecido

Até 26/12/2026 os dados não escolhiam entre as duas primeiras. O TSE afirma que foi a B.

| Possibilidade | O que apoia | O que pesa contra | O que resolveria |
|---|---|---|---|
| **A. Ninguém percebeu** | O estudo que decidiu usar essas urnas não cita o vencimento | **O TSE afirma que o uso foi "uma decisão técnica deliberada"** ([checagem de 18/12](fontes-oficiais/comunicados/fato-ou-boato-certificado-2026.html)). | O registro de quando o assunto surgiu |
| **B. Perceberam e seguiram com o vencido** | **O TSE confirma a decisão.** A norma interna manda gerar novas chaves três meses antes, e a exceção está em um texto aprovado por parecer criado [de 40 a 47 dias depois do vencimento](regras-ac-urna-2026.md#o-parecer-foi-criado-depois-do-vencimento) | O TSE diz que a decisão foi "divulgada antes do pleito". Não localizamos onde | O Parecer CTTI nº 388, com data, e o lugar da divulgação |
| **C. Alguém usou a chave vencida para criar urna falsa** | É tecnicamente possível para quem controla a chave, com certificado vencido ou válido | 9 em cada 10 certificados já estavam em boletins de 2022, nenhuma urna aparece com dois, e as 53 seções do 2º turno com certificado tardio somam 13.458 votos nos dois candidatos, contra uma margem de 4.430.191. **Nenhum sinal encontrado** | O registro de emissão da autoridade e a comparação com os boletins impressos |

## O que se diz por aí e o que está provado

| Afirmação | Situação | Por quê |
|---|---|---|
| "O TSE tinha como saber" | **Provado** | A data está no certificado de 2011, que o tribunal distribuiu de novo em 2024. O plano de usar essas urnas em 2026 é de outubro de 2024 |
| "Sabiam, não foi esquecimento" | **Declarado pelo TSE** | O tribunal diz que foi decisão deliberada. Que tenha **escondido** não está provado: ele afirma que divulgou, e [não localizamos essa divulgação](regras-ac-urna-2026.md#divulgada-antes-do-pleito) |
| "A compilação nunca pôde ser testada pelo público" | **Provado de 2016 a 2025** | Os seis editais desse período excluem a geração de chaves e o ambiente de compilação. O de 2009 não traz lista de exclusões, e não localizamos o de 2012 ([editais](testes-publicos-seguranca.md)) |
| "A compilação teria acusado o vencimento" | **Não se sustenta** | Compilador não confere certificado. Testamos. O aviso deveria surgir na emissão, na carga e na recepção |
| "O TSE escondeu relatórios que acusavam o problema" | **Não provado** | Não achamos relatório assim. O que falta é resposta: emissão, recepção e totalização não têm log público. O [Pedido 7](pedidos-lai-tse-2026.md#pedido-7-quem-soube-do-vencimento-e-quando) cobra os alertas |
| "Mexeram no código depois dos testes para o vencido passar" | **Não provado, e há um dado contrário** | No programa de conferência do TSE, a função que valida o certificado é idêntica, byte a byte, na versão de 2024 e na de 2026. Ela já não olhava a data dois anos antes. Limite: é o programa público, não o de dentro da urna |
| "Ninguém estava na lacração para apontar" | **Falso** | Confea, Polícia Federal, CNMP, OAB, Defensoria Pública da União e Ministério Público Eleitoral assinaram os sistemas ([fontes](verificacoes-externas-2turno-2026.md)). A pergunta certa é: **eles foram avisados?** |
| "Os testes das equipes perderam todo o valor" | **Exagerado** | O certificado não muda o código testado. O limite real é outro: o teste público de 2025 usou só a UE2022, e não os modelos com a autoridade vencida |
| "Sem certificado válido, dá para manipular de ponta a ponta" | **Exagerado** | Mudar um boletim depois de assinado quebra a assinatura, com ou sem vencimento. O ponto cego é antes da assinatura, dentro da urna, e ele existe também nas urnas com certificado válido |
| "O certificado vencido prova fraude" | **Falso** | Prova falha de controle |

## As perguntas que o TSE precisa responder

1. Quem autorizou o uso depois do vencimento, em que data e por quê?
2. Que sistema emitiu 54 certificados com a autoridade vencida, e ele mostrou algum aviso?
3. A recepção dos boletins confere a validade? Se confere, por que aceitou? Se não confere, para que serve o prazo?
4. As entidades que assinaram os sistemas em 04/09/2026 foram informadas?
5. O módulo de segurança das UE2013 e UE2015 confere a validade da autoridade ao ligar a urna?
6. Houve mudança de código ligada à validade de certificados entre a inspeção das entidades e a lacração?

Os textos prontos para cobrar essas respostas estão em [pedidos de informação](pedidos-lai-tse-2026.md).

## Como repetir os testes

A partir da raiz do repositório, com o OpenSSL instalado. No macOS, o comando `openssl` do sistema é o LibreSSL e não aceita estas opções: instale o OpenSSL (`brew install openssl`) e use o caminho dele, por exemplo `/opt/homebrew/bin/openssl`. Os certificados são públicos: os das duas urnas foram extraídos dos arquivos `o03221al2889400310139-vota.vsc` e `o03221al2889400310159-vota.vsc`, publicados pelo TSE.

```sh
# Validade da autoridade
openssl x509 -in data/certificados/ac/acurna.pem -noout -subject -enddate

# Certificado de urna conferido em 25/10/2026, dia do 2º turno
openssl verify -partial_chain -trusted data/certificados/ac/acurna.pem \
  -attime 1792940400 data/certificados/exemplos/urna-al-28894-0031-0139.pem

# O mesmo certificado em 01/07/2026, antes do vencimento
openssl verify -partial_chain -trusted data/certificados/ac/acurna.pem \
  -attime 1782918000 data/certificados/exemplos/urna-al-28894-0031-0139.pem

# Sem olhar a data
openssl verify -partial_chain -no_check_time -trusted data/certificados/ac/acurna.pem \
  data/certificados/exemplos/urna-al-28894-0031-0139.pem

# Urna com certificado emitido depois do vencimento: falha em 25/10 e também em 01/07/2026
openssl verify -partial_chain -trusted data/certificados/ac/acurna.pem \
  -attime 1792940400 data/certificados/exemplos/urna-al-28894-0031-0159.pem
openssl verify -partial_chain -trusted data/certificados/ac/acurna.pem \
  -attime 1782918000 data/certificados/exemplos/urna-al-28894-0031-0159.pem
```

- **`-partial_chain`** permite conferir só com o certificado da AC URNA. A raiz (AC RAIZ UE) também é pública e está em [fontes oficiais](fontes-oficiais/README.md): com ela, o resultado é o mesmo.
- **Compilação:** o certificado foi colocado como texto dentro de um programa em C, compilado com `clang -Wall -Wextra -Werror`. Não reproduz o ambiente do TSE, que não é público.
- **Comparação do código do TSE:** função `valida_certificado`, em `python/lib/mr_util.py`. A versão de 2024 vem de um [espelho no GitHub](https://github.com/doccaz/urnas-br/tree/main/docv2) registrado em 15/10/2024. A de 2026 vem do [pacote oficial](https://www.tse.jus.br/eleicoes/eleicoes-2026-content/arquivos/formato-arquivos-de-bu-rdv-e-assinatura-digital/@@download/file/formato-arquivos-de-bu-rdv-e-assinatura-digital.zip). O arquivo mudou em outros trechos, como a retirada de modelos antigos.
