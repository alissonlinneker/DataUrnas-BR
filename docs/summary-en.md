# Brazil 2026 election: independent audit, summary in English

This page summarizes an independent, open-source audit of the public files of Brazil's 2026 presidential election. The full documents are in Portuguese. If the two differ, the Portuguese version prevails.

**Deadline: January 7, 2027.** It is the last day for the accredited oversight entities (parties, the bar association, prosecutors, Congress and others) to ask the Superior Electoral Court (TSE) to verify the voting machines (TSE Resolution 23,673/2021, art. 51). Individual citizens are not on that list. Seals can be removed from January 13.

## What matches

- The sum of all **998,414** polling section tallies, over two rounds, equals the official result.
- A second reader, written from scratch, recounted every tally and found no different vote.
- The machine's own record of each vote (RDV) matches the tally in every section with votes.
- Runoff: 64,256,232 votes for candidate 13 (Lula) and 59,826,041 for candidate 22 (Flávio Bolsonaro).

**No altered vote, tally or sum was found.**

## What is proven, and what is not

**Proven:** tampering done at the source, inside the voting machine software, would not be noticed by someone who only has the public files. Several controls failed or were never explained.

**Not proven:** that anyone used these flaws. If you quote this audit, please quote both sentences.

**What the statistical tests cannot see:** a small swap applied equally to every machine, a swap spread over half of the sections in both rounds, or one made only in São Paulo or only in the Southeast in both rounds. These are [limits of the method](limites-deteccao-2026.md), not signs that it happened.

## The 16 control failures

Severity is this project's own assessment.

| # | Severity | Failure | Size |
|---|---|---|---|
| 1 | **Critical** | The public files cannot prove which software ran on each machine. On election day, 6 machines rejected the signature of the voting program itself; 5 of them were just restarted and took the votes, with no new load in the log. The cause is unknown and may be a memory read error | 998,414 tallies (100%) |
| 2 | **Critical** | No recount of the vote exists outside the machine's own software | 998,414 tallies (100%) |
| 5 | **Critical** | Key generation and software compilation were left out of the public security tests, from 2016 to 2025 | 998,414 tallies (100%) |
| 3 | **High** | The certificate authority of the older machines expired on July 18, 2026 and was used in both rounds. The TSE calls it "a deliberate technical decision". The opinion approving the rule that allows it was created [40 to 47 days after the expiry](regras-ac-urna-2026.md#o-parecer-foi-criado-depois-do-vencimento) | 199,942 tallies (1 in 5) |
| 4 | **High** | No public record of what that authority issued | 54 certificates dated after it expired |
| 6 | **High** | Votes released without a fingerprint and without an identified poll worker in the log. This does not prove a false vote | About 3.3 million in the 1st round and 2.8 million in the runoff, estimated from a sample |
| 7 | **High** | Official integrity test: differences left unexplained, and files closed to the public | 4 machines without a conclusion |
| 8 | **High** | Old machines shredded with no public list of serial numbers | 2010 and 2011 models, according to the TSE |
| 11 | **High** | The fingerprint reader accepted the wrong finger in the official test | Cases in four states |
| 12 | **High** | People released to vote without a fingerprint who did not sign the roll, according to local electoral offices | Few sections examined |
| 14 | **High** | The public security test for this election used only one machine model. The models that depend on the expired authority were left out | 124,442 machines in use (22%) |
| 15 | **High** | The media that activated the runoff has no public hash and logged an unexplained error. In 3 sections the machine rejected the media, asked for a new one, and accepted the same media minutes later | 497,702 of 499,178 sections with a log; 1 in the first round |
| 16 | **High** | The list of blocked machine certificates is almost empty | 3 entries, against 1,412 recorded motherboard repairs |
| 9 | **Medium** | The official software hash lists are not digitally signed and have gaps | Every list we obtained |
| 10 | **Medium** | Result packages were replaced without notice | Two dates; no vote changed |
| 13 | **Medium** | Systems adapted on the night of the runoff, with no public record of the change | Stated by the TSE |

Evidence, limits and the official answer for each one: [control failures](falhas-de-controle-2026.md) (in Portuguese).

## Common claims, checked

| Claim | What the public files show |
|---|---|
| "Millions voted after the polls closed" | The runoff logs show **34,747** votes after 5 p.m. Brasília time (abroad, by local time), 5,886 of them without a fingerprint. The margin was 4,430,191 votes ([count](pacote-nacional-imgbu-logs-2026.md)) |
| "The two extra hours decided the runoff" | The 7,581 sections that closed after 5:30 p.m. recorded 5,129 votes after 5 p.m. ([study](encerramento-tardio-2turno-2026.md)) |
| "The expired certificate changed the count" | Counting does not depend on it. What is lost is the assurance that the key was used within its lifetime ([explained](certificado-vencido-explicado.md)) |
| "The TSE never explained the certificate" | It did, on December 18, 2026. The act that authorized it, its date and where it was announced are still not public ([rule by rule](regras-ac-urna-2026.md)) |

## Check it yourself

```bash
git clone https://github.com/alissonlinneker/DataUrnas-BR.git && cd DataUrnas-BR
make install && . .venv/bin/activate
python scripts/ele2026/reconcile.py             # 1st round: sum of tallies x official result
python scripts/ele2026/reconcile.py --turno 2   # runoff
python scripts/ele2026/conferir_regras_ac.py --sem-t2   # expired certificate, chain and block lists
```

The official documents used as evidence are [stored here](fontes-oficiais/README.md), unchanged, with source, date and SHA-256.

Reviewers are welcome: open an [issue](https://github.com/alissonlinneker/DataUrnas-BR/issues) or a pull request, in English or Portuguese. This is an independent audit of public data, not legal advice.
