# Alerta: falhas de controle na eleição de 2026

Atualizado em 19/12/2026. Auditoria independente de arquivos públicos. O autor não é advogado e este texto não é orientação jurídica.

**O que está provado:** há pontos da cadeia eletrônica em que uma manipulação não seria percebida por quem só tem os dados públicos, e há controles que falharam ou não foram explicados.

**O que não está provado:** que alguém tenha usado essas falhas. Nenhum teste deste projeto encontrou voto, boletim ou soma alterados. Quem citar este documento deve citar as duas frases.

A gravidade é uma avaliação deste projeto. **Crítica:** impede detectar uma adulteração na origem. **Alta:** enfraquece ou retira um controle que deveria detectar. **Média:** dificulta a conferência, com outras provas disponíveis.

| # | Falha | Gravidade | Situação |
|---|---|---|---|
| 1 | Não dá para provar qual software rodou em cada urna | **Crítica** | Provado |
| 2 | Autoridade certificadora vencida continuou valendo | **Alta** | Provado |
| 3 | Não há registro público do que essa autoridade emitiu | **Alta** | Provado |
| 4 | O teste de integridade tem um ponto cego, e seus arquivos são vedados | **Alta** | Provado |
| 5 | Urnas destruídas sem lista pública de números de série | **Alta** | Nenhuma lista localizada |
| 6 | Hashes oficiais do software sem assinatura digital e com lacunas | **Média** | Provado |
| 7 | Pacotes de resultados trocados sem aviso | **Média** | Provado |
| 8 | Três seções assinadas por urna diferente da registrada | **Média** | Provado, sem explicação oficial |

## 1. Não dá para provar qual software rodou (crítica)

- **Fato:** o arquivo de assinatura prova que uma urna certificada gerou o boletim. Não traz nenhuma medida do programa que estava rodando. O log registra o nome de cada pacote e "SUCESSO", nunca o hash.
- **Fato:** a assinatura de software usa chave com o mesmo identificador em todas as urnas e não tem chave pública divulgada. Ninguém de fora consegue conferi-la.
- **Consequência:** um programa adulterado na origem geraria boletim, registro de votos e log coerentes e assinados. Se a alteração fosse igual em todas as urnas, nenhuma estatística a detectaria.
- **O que existe contra isso:** inspeção do código dentro do TSE, cerimônia de lacração, testes por amostragem e o boletim impresso.
- **Correção possível:** atestado assinado pela urna com a medida do software em execução, compilação reproduzível e chave pública divulgada.
- **Prova:** [hash do software](hash-software-urna-2026.md), [cadeia de confiança](cadeia-de-confianca-2026.md).

## 2. Autoridade certificadora vencida continuou valendo (alta)

- **Fato:** o certificado da AC URNA venceu em 18/07/2026. Dele dependem 199.942 boletins nos dois turnos, um quinto do total.
- **Fato:** 54 certificados de urna foram emitidos depois do vencimento e usados em 98 boletins, que foram totalizados.
- **Consequência:** a validade da autoridade não funcionou como barreira. Quem controla a chave dela poderia criar a identidade de uma urna que passa na conferência da cadeia (inferência técnica, não fato observado).
- **Prova:** [certificado vencido da AC URNA](ac-urna-vencida-2026.md).

## 3. Sem registro público do que a autoridade emitiu (alta)

- **Fato:** entre o primeiro e o último certificado tardio vistos há 946 números de série. Só 54 aparecem em boletins. Os outros 892 não têm explicação pública.
- **Fato:** não há lista pública de certificados revogados nem os certificados das raízes.
- **Contexto:** nas autoridades válidas, a maior parte dos números de série do mesmo período também não aparece em boletins. O padrão pode ser rotina, mas só o registro de emissão esclarece.

## 4. Ponto cego do teste de integridade (alta)

- **Fato:** as urnas do teste encerram às 17h (art. 69 da Res. TSE 23.673/2021). No 2º turno, 75% das urnas reais encerraram a partir de 17:01:00 de Brasília.
- **Fato:** a norma veda fornecer a imagem do boletim, o registro de votos e os logs das urnas do teste (art. 66-J).
- **Consequência:** uma rotina ativada depois das 17h não seria vista no teste, e ninguém de fora pode reconferir o teste.
- **O que já foi verificado:** nas urnas reais, o horário de encerramento não muda o voto dentro do mesmo local de votação.
- **Prova:** [encerramento x voto](encerramento-minuto-t2-2026.md).

## 5. Urnas destruídas sem lista pública (alta)

- **Fato:** urnas dos modelos 2010 e 2011 foram trituradas em novembro de 2026, semanas depois do 2º turno. Procuramos e não localizamos lista de números de série nem laudo.
- **Fato:** nenhum boletim de 2026 saiu de urna desses modelos.
- **Consequência:** a afirmação de que só esses modelos foram destruídos não pode ser conferida.
- **Prova:** [urnas destruídas](ac-urna-vencida-2026.md#as-urnas-destruídas).

## 6. Hashes oficiais sem assinatura e com lacunas (média)

- **Fato:** as listas de hashes do software foram publicadas em páginas sem assinatura digital. Há arquivos verificados na carga das urnas que não estão nas listas pelo nome.
- **Prova:** [hash do software](hash-software-urna-2026.md).

## 7. Pacotes de resultados trocados sem aviso (média)

- **Fato:** em 03/11/2026 três pacotes (MG e MA no 1º turno, SP no 2º) foram substituídos sem comunicado.
- **O que já foi verificado:** nenhum voto mudou. Em 19/12/2026, 1.996.828 arquivos servidos pelo TSE foram comparados, por tamanho e CRC-32, com o manifesto publicado por este projeto em 05/11, com 0 diferenças.
- **Prova:** [pacote nacional](pacote-nacional-imgbu-logs-2026.md), [republicação do MA](ma-republicacao-2026.md), [acervo](acervo-bu-2026.md).

## 8. Três seções assinadas por outra urna (média)

- **Fato:** SP 64777/0393/0312, RJ 58696/0027/0139 e ES 57932/0009/0085 têm boletim assinado por urna diferente da registrada na carga. As assinaturas são válidas e as urnas são de contingência da própria zona.
- **Prova:** [certificados do 2º turno](certificados-2turno-2026.md).

## O que o TSE diz sobre criptografia pós-quântica

O TSE divulgou em dezembro de 2026 que as urnas "já utilizam criptografia pós-quântica" ([rádio](https://www.tse.jus.br/comunicacao/radio/2026/Dezembro/urnas-eletronicas-ja-utilizam-criptografia-pos-quantica-para-reforcar-a-seguranca-digital), [notícia](https://www.tse.jus.br/comunicacao/noticias/2026/Dezembro/como-a-tecnologia-quantica-ajuda-a-proteger-as-eleicoes-brasileiras)). As duas páginas recusaram acesso automático, portanto as frases abaixo vêm do título e do trecho exibido pelo buscador.

| Afirmação | Avaliação | Evidência |
|---|---|---|
| As urnas já usam criptografia pós-quântica | **Verdadeira, mas incompleta** | A assinatura de software segue o formato ML-DSA-87 (Dilithium) em 636 de 636 assinaturas testadas, contra 0 de 200.000 sequências aleatórias |
| O uso começou em 2022 | **Compatível com os arquivos** | 24 de 24 assinaturas de 2022 das amostras do projeto têm o mesmo formato |
| É usada "em diferentes etapas do processo eleitoral" | **Não verificável por completo** | Só a assinatura nos arquivos publicados pode ser examinada |

**O que a divulgação não deixa claro:**

1. **A identidade da urna não é pós-quântica.** A assinatura feita com a chave própria de cada urna usa curvas elípticas (ECDSA P-521 ou Ed521) em todas as 499.207 seções do 2º turno. É essa assinatura que o público consegue conferir.
2. **Técnicos do TSE já descreveram isso.** Em artigo de 2025, escrevem que o módulo das urnas antigas tem "restrições severas de armazenamento, o que inviabiliza a inclusão de novos algoritmos", e que o módulo mais recente "possui margem para uma atualização de firmware" que inclua o algoritmo pós-quântico ([Monteiro et al., SBSeg 2025](https://doi.org/10.5753/sbseg_estendido.2025.14089)). Os arquivos de 2026 mostram que a assinatura das urnas continuou sem ele.
3. **A parte pós-quântica não pode ser conferida.** Sem a chave pública, só se reconhece o formato. Não se sabe se as assinaturas são válidas.
4. **Ela não resolve as falhas acima.** Criptografia pós-quântica protege contra computadores quânticos futuros. Não prova qual software rodou nem corrige uma autoridade vencida.

Não encontramos, nos trechos lidos, afirmação do TSE sobre esse tema que os arquivos provem ser falsa. O problema é de omissão.

## O que fazer

O [checklist com prazo em 12/01/2027](ac-urna-vencida-2026.md#checklist-o-que-precisa-ser-preservado-e-respondido) lista o que precisa ser preservado e publicado.
