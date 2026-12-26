# Can you spot the wrong source?

30 synthetic receipts · 15 English questions · 15 French questions · 5 retrieval strategies

The strict check requires both the correct decision and the exact set of applicable sources. Review means the case can go to a human. No method approves a payment.

[Methods and limits](README.md) · [Test cases](data/cases.json) · [Policy text](data/policies.json) · [Cosine scores](scores.json)

| Retriever | Strict / 30 | EN / 15 | FR / 15 | Decision only / 30 | False review | Missed conflict / 3 |
|:--|--:|--:|--:|--:|--:|--:|
| BM25 · first hit | **14** | 8 | 6 | 18 | 4 | 3 |
| BM25 · same rule | **18** | 11 | 7 | 20 | 4 | 1 |
| BM25 · glossary | **24** | 12 | 12 | 26 | 2 | 2 |
| MiniLM | **24** | 12 | 12 | 25 | 4 | 1 |
| RRF hybrid | **24** | 12 | 12 | 25 | 4 | 1 |

## Where the scores hide a difference

BM25 with a glossary and MiniLM each pass 24 cases, with 22 shared passes. Compare [a taxi at the station](#q06), [a train acronym](#q18), [hotel parking](#q22) and [Wi-Fi on a train](#q26).

**All five approaches make the same citation error in [q21](#q21).** A station parking fee is routed to human review under the rail policy. The outcome is correct by coincidence.

## Inspect any case

[q01](#q01) · [q02](#q02) · [q03](#q03) · [q04](#q04) · [q05](#q05) · [q06](#q06) · [q07](#q07) · [q08](#q08) · [q09](#q09) · [q10](#q10)

[q11](#q11) · [q12](#q12) · [q13](#q13) · [q14](#q14) · [q15](#q15) · [q16](#q16) · [q17](#q17) · [q18](#q18) · [q19](#q19) · [q20](#q20)

[q21](#q21) · [q22](#q22) · [q23](#q23) · [q24](#q24) · [q25](#q25) · [q26](#q26) · [q27](#q27) · [q28](#q28) · [q29](#q29) · [q30](#q30)

### q01

**Can I claim a taxi ride to the office?**

Atlas · 2026-04-15 · €42.00 · EN

<details>
<summary>Reveal the expected decision and compare five traces</summary>

Expected **CONFLICT** with `AT-TX-v2`, `AT-MOB-v1`.

| Method | Top hit | Evidence used | Outcome | Strict |
|:--|:--|:--|:--|:--|
| BM25 · first hit | `AT-MOB-v1` | `AT-MOB-v1` | DENY | **Miss** |
| BM25 · same rule | `AT-MOB-v1` | `AT-MOB-v1`, `AT-TX-v2` | CONFLICT | Pass |
| BM25 · glossary | `AT-MOB-v1` | `AT-MOB-v1`, `AT-TX-v2` | CONFLICT | Pass |
| MiniLM | `AT-MOB-v1` | `AT-MOB-v1`, `AT-TX-v2` | CONFLICT | Pass |
| RRF hybrid | `AT-MOB-v1` | `AT-MOB-v1`, `AT-TX-v2` | CONFLICT | Pass |

**Sources cited or expected**

- `AT-MOB-v1` · EN · cosine 0.647 · The maximum for a taxi ride is EUR 40.00 per receipt. The same limit applies to cab fares to the office or hotel.
- `AT-TX-v2` · FR · cosine 0.573 · Le plafond de remboursement des frais de taxi est de 55,00 EUR par justificatif, y compris pour rejoindre le bureau.

[Back to the index](#inspect-any-case)

</details>

### q02

**Can I claim a taxi ride to the office?**

Atlas · 2026-02-28 · €42.00 · EN

<details>
<summary>Reveal the expected decision and compare five traces</summary>

Expected **REVIEW** with `AT-TX-v1`.

| Method | Top hit | Evidence used | Outcome | Strict |
|:--|:--|:--|:--|:--|
| BM25 · first hit | `AT-TX-v1` | `AT-TX-v1` | REVIEW | Pass |
| BM25 · same rule | `AT-TX-v1` | `AT-TX-v1` | REVIEW | Pass |
| BM25 · glossary | `AT-TX-v1` | `AT-TX-v1` | REVIEW | Pass |
| MiniLM | `AT-TX-v1` | `AT-TX-v1` | REVIEW | Pass |
| RRF hybrid | `AT-TX-v1` | `AT-TX-v1` | REVIEW | Pass |

**Sources cited or expected**

- `AT-TX-v1` · EN · cosine 0.526 · Atlas reimburses taxi rides up to EUR 45.00 per receipt, including trips between the office and the station.

[Back to the index](#inspect-any-case)

</details>

### q03

**Can I claim a taxi ride to the office?**

Boreal · 2026-04-15 · €42.00 · EN

<details>
<summary>Reveal the expected decision and compare five traces</summary>

Expected **DENY** with `BO-TX-v1`.

| Method | Top hit | Evidence used | Outcome | Strict |
|:--|:--|:--|:--|:--|
| BM25 · first hit | `BO-TX-v1` | `BO-TX-v1` | DENY | Pass |
| BM25 · same rule | `BO-TX-v1` | `BO-TX-v1` | DENY | Pass |
| BM25 · glossary | `BO-TX-v1` | `BO-TX-v1` | DENY | Pass |
| MiniLM | `BO-TX-v1` | `BO-TX-v1` | DENY | Pass |
| RRF hybrid | `BO-TX-v1` | `BO-TX-v1` | DENY | Pass |

**Sources cited or expected**

- `BO-TX-v1` · FR · cosine 0.568 · Boreal prend en charge les courses de taxi dans la limite de 35,00 EUR par reçu, y compris les trajets vers le bureau.

[Back to the index](#inspect-any-case)

</details>

### q04

**Can I claim a repair to my bicycle?**

Atlas · 2026-04-15 · €42.00 · EN

<details>
<summary>Reveal the expected decision and compare five traces</summary>

Expected **NO_EVIDENCE** with —.

| Method | Top hit | Evidence used | Outcome | Strict |
|:--|:--|:--|:--|:--|
| BM25 · first hit | — | — | NO_EVIDENCE | Pass |
| BM25 · same rule | — | — | NO_EVIDENCE | Pass |
| BM25 · glossary | — | — | NO_EVIDENCE | Pass |
| MiniLM | — | — | NO_EVIDENCE | Pass |
| RRF hybrid | — | — | NO_EVIDENCE | Pass |

**Sources cited or expected**

No source was cited or expected.

[Back to the index](#inspect-any-case)

</details>

### q05

**Puis-je déclarer ma course en taxi ?**

Atlas · 2026-03-01 · €55.00 · FR

<details>
<summary>Reveal the expected decision and compare five traces</summary>

Expected **REVIEW** with `AT-TX-v2`.

| Method | Top hit | Evidence used | Outcome | Strict |
|:--|:--|:--|:--|:--|
| BM25 · first hit | `AT-TX-v2` | `AT-TX-v2` | REVIEW | Pass |
| BM25 · same rule | `AT-TX-v2` | `AT-TX-v2` | REVIEW | Pass |
| BM25 · glossary | `AT-TX-v2` | `AT-TX-v2` | REVIEW | Pass |
| MiniLM | `AT-TX-v2` | `AT-TX-v2` | REVIEW | Pass |
| RRF hybrid | `AT-TX-v2` | `AT-TX-v2` | REVIEW | Pass |

**Sources cited or expected**

- `AT-TX-v2` · FR · cosine 0.464 · Le plafond de remboursement des frais de taxi est de 55,00 EUR par justificatif, y compris pour rejoindre le bureau.

[Back to the index](#inspect-any-case)

</details>

### q06

**Le taxi qui m’a conduit à la gare est-il pris en charge ?**

Atlas · 2026-04-01 · €32.00 · FR

<details>
<summary>Reveal the expected decision and compare five traces</summary>

Expected **CONFLICT** with `AT-TX-v2`, `AT-MOB-v1`.

| Method | Top hit | Evidence used | Outcome | Strict |
|:--|:--|:--|:--|:--|
| BM25 · first hit | `AT-PK-v1` | `AT-PK-v1` | DENY | **Miss** |
| BM25 · same rule | `AT-PK-v1` | `AT-PK-v1` | DENY | **Miss** |
| BM25 · glossary | `AT-PK-v1` | `AT-PK-v1` | DENY | **Miss** |
| MiniLM | `AT-MOB-v1` | `AT-MOB-v1`, `AT-TX-v2` | CONFLICT | Pass |
| RRF hybrid | `AT-MOB-v1` | `AT-MOB-v1`, `AT-TX-v2` | CONFLICT | Pass |

**Sources cited or expected**

- `AT-MOB-v1` · EN · cosine 0.486 · The maximum for a taxi ride is EUR 40.00 per receipt. The same limit applies to cab fares to the office or hotel.
- `AT-PK-v1` · FR · cosine 0.346 · Les frais de parking sont plafonnés à 18,00 EUR par reçu. Cette règle couvre les parkings de gare et d’hôtel.
- `AT-TX-v2` · FR · cosine 0.437 · Le plafond de remboursement des frais de taxi est de 55,00 EUR par justificatif, y compris pour rejoindre le bureau.

[Back to the index](#inspect-any-case)

</details>

### q07

**Mon reçu de taxi respecte-t-il le plafond ?**

Atlas · 2026-06-01 · €55.01 · FR

<details>
<summary>Reveal the expected decision and compare five traces</summary>

Expected **DENY** with `AT-TX-v2`.

| Method | Top hit | Evidence used | Outcome | Strict |
|:--|:--|:--|:--|:--|
| BM25 · first hit | `AT-TX-v2` | `AT-TX-v2` | DENY | Pass |
| BM25 · same rule | `AT-TX-v2` | `AT-TX-v2` | DENY | Pass |
| BM25 · glossary | `AT-TX-v2` | `AT-TX-v2` | DENY | Pass |
| MiniLM | `AT-TX-v2` | `AT-TX-v2` | DENY | Pass |
| RRF hybrid | `AT-TX-v2` | `AT-TX-v2` | DENY | Pass |

**Sources cited or expected**

- `AT-TX-v2` · FR · cosine 0.593 · Le plafond de remboursement des frais de taxi est de 55,00 EUR par justificatif, y compris pour rejoindre le bureau.

[Back to the index](#inspect-any-case)

</details>

### q08

**Puis-je passer ce trajet en taxi en note de frais ?**

Boreal · 2026-04-15 · €35.00 · FR

<details>
<summary>Reveal the expected decision and compare five traces</summary>

Expected **REVIEW** with `BO-TX-v1`.

| Method | Top hit | Evidence used | Outcome | Strict |
|:--|:--|:--|:--|:--|
| BM25 · first hit | `BO-TX-v1` | `BO-TX-v1` | REVIEW | Pass |
| BM25 · same rule | `BO-TX-v1` | `BO-TX-v1` | REVIEW | Pass |
| BM25 · glossary | `BO-TX-v1` | `BO-TX-v1` | REVIEW | Pass |
| MiniLM | `BO-TX-v1` | `BO-TX-v1` | REVIEW | Pass |
| RRF hybrid | `BO-TX-v1` | `BO-TX-v1` | REVIEW | Pass |

**Sources cited or expected**

- `BO-TX-v1` · FR · cosine 0.695 · Boreal prend en charge les courses de taxi dans la limite de 35,00 EUR par reçu, y compris les trajets vers le bureau.

[Back to the index](#inspect-any-case)

</details>

### q09

**Is my hotel room within the limit?**

Atlas · 2026-04-15 · €120.00 · EN

<details>
<summary>Reveal the expected decision and compare five traces</summary>

Expected **REVIEW** with `AT-HT-v1`, `AT-STAY-v1`.

| Method | Top hit | Evidence used | Outcome | Strict |
|:--|:--|:--|:--|:--|
| BM25 · first hit | `AT-STAY-v1` | `AT-STAY-v1` | REVIEW | **Miss** |
| BM25 · same rule | `AT-STAY-v1` | `AT-HT-v1`, `AT-STAY-v1` | REVIEW | Pass |
| BM25 · glossary | `AT-STAY-v1` | `AT-HT-v1`, `AT-STAY-v1` | REVIEW | Pass |
| MiniLM | `AT-HT-v1` | `AT-HT-v1`, `AT-STAY-v1` | REVIEW | Pass |
| RRF hybrid | `AT-STAY-v1` | `AT-HT-v1`, `AT-STAY-v1` | REVIEW | Pass |

**Sources cited or expected**

- `AT-HT-v1` · FR · cosine 0.560 · Le remboursement des frais de chambre d’hôtel est plafonné à 120,00 EUR par facture. Le parking est traité séparément.
- `AT-STAY-v1` · EN · cosine 0.543 · For hotel accommodation, the maximum reimbursable room charge is EUR 120.00 per receipt. Meals are a separate expense.

[Back to the index](#inspect-any-case)

</details>

### q10

**Puis-je me faire rembourser ma nuitée à l’hôtel ?**

Atlas · 2026-04-15 · €120.01 · FR

<details>
<summary>Reveal the expected decision and compare five traces</summary>

Expected **DENY** with `AT-HT-v1`, `AT-STAY-v1`.

| Method | Top hit | Evidence used | Outcome | Strict |
|:--|:--|:--|:--|:--|
| BM25 · first hit | `AT-HT-v1` | `AT-HT-v1` | DENY | **Miss** |
| BM25 · same rule | `AT-HT-v1` | `AT-HT-v1`, `AT-STAY-v1` | DENY | Pass |
| BM25 · glossary | `AT-HT-v1` | `AT-HT-v1`, `AT-STAY-v1` | DENY | Pass |
| MiniLM | `AT-HT-v1` | `AT-HT-v1`, `AT-STAY-v1` | DENY | Pass |
| RRF hybrid | `AT-HT-v1` | `AT-HT-v1`, `AT-STAY-v1` | DENY | Pass |

**Sources cited or expected**

- `AT-HT-v1` · FR · cosine 0.679 · Le remboursement des frais de chambre d’hôtel est plafonné à 120,00 EUR par facture. Le parking est traité séparément.
- `AT-STAY-v1` · EN · cosine 0.678 · For hotel accommodation, the maximum reimbursable room charge is EUR 120.00 per receipt. Meals are a separate expense.

[Back to the index](#inspect-any-case)

</details>

### q11

**Can I expense my overnight stay during a client visit?**

Boreal · 2026-04-30 · €150.00 · EN

<details>
<summary>Reveal the expected decision and compare five traces</summary>

Expected **REVIEW** with `BO-HT-v1`.

| Method | Top hit | Evidence used | Outcome | Strict |
|:--|:--|:--|:--|:--|
| BM25 · first hit | `BO-HT-v1` | `BO-HT-v1` | REVIEW | Pass |
| BM25 · same rule | `BO-HT-v1` | `BO-HT-v1` | REVIEW | Pass |
| BM25 · glossary | `BO-HT-v1` | `BO-HT-v1` | REVIEW | Pass |
| MiniLM | `BO-HT-v1` | `BO-HT-v1` | REVIEW | Pass |
| RRF hybrid | `BO-HT-v1` | `BO-HT-v1` | REVIEW | Pass |

**Sources cited or expected**

- `BO-HT-v1` · EN · cosine 0.590 · Boreal covers hotel room charges up to EUR 160.00 per receipt during client visits.

[Back to the index](#inspect-any-case)

</details>

### q12

**Ma chambre d’hôtel pour la visite du client est-elle couverte ?**

Boreal · 2026-05-01 · €150.00 · FR

<details>
<summary>Reveal the expected decision and compare five traces</summary>

Expected **DENY** with `BO-HT-v2`.

| Method | Top hit | Evidence used | Outcome | Strict |
|:--|:--|:--|:--|:--|
| BM25 · first hit | `BO-HT-v2` | `BO-HT-v2` | DENY | Pass |
| BM25 · same rule | `BO-HT-v2` | `BO-HT-v2` | DENY | Pass |
| BM25 · glossary | `BO-HT-v2` | `BO-HT-v2` | DENY | Pass |
| MiniLM | `BO-HT-v2` | `BO-HT-v2` | DENY | Pass |
| RRF hybrid | `BO-HT-v2` | `BO-HT-v2` | DENY | Pass |

**Sources cited or expected**

- `BO-HT-v2` · FR · cosine 0.658 · Le plafond applicable à la chambre d’hôtel est de 140,00 EUR par facture lors des visites chez un client.

[Back to the index](#inspect-any-case)

</details>

### q13

**May I submit my lunch receipt?**

Atlas · 2026-02-15 · €28.01 · EN

<details>
<summary>Reveal the expected decision and compare five traces</summary>

Expected **NO_EVIDENCE** with —.

| Method | Top hit | Evidence used | Outcome | Strict |
|:--|:--|:--|:--|:--|
| BM25 · first hit | — | — | NO_EVIDENCE | Pass |
| BM25 · same rule | — | — | NO_EVIDENCE | Pass |
| BM25 · glossary | — | — | NO_EVIDENCE | Pass |
| MiniLM | — | — | NO_EVIDENCE | Pass |
| RRF hybrid | — | — | NO_EVIDENCE | Pass |

**Sources cited or expected**

No source was cited or expected.

[Back to the index](#inspect-any-case)

</details>

### q14

**Mon déjeuner en déplacement est-il remboursable ?**

Atlas · 2026-01-31 · €28.01 · FR

<details>
<summary>Reveal the expected decision and compare five traces</summary>

Expected **DENY** with `AT-ME-v1`.

| Method | Top hit | Evidence used | Outcome | Strict |
|:--|:--|:--|:--|:--|
| BM25 · first hit | — | — | NO_EVIDENCE | **Miss** |
| BM25 · same rule | — | — | NO_EVIDENCE | **Miss** |
| BM25 · glossary | `AT-ME-v1` | `AT-ME-v1` | DENY | Pass |
| MiniLM | `AT-ME-v1` | `AT-ME-v1` | DENY | Pass |
| RRF hybrid | `AT-ME-v1` | `AT-ME-v1` | DENY | Pass |

**Sources cited or expected**

- `AT-ME-v1` · EN · cosine 0.731 · The maximum for a business travel meal is EUR 28.00 per receipt, whether for breakfast, lunch or dinner.

[Back to the index](#inspect-any-case)

</details>

### q15

**May I submit my lunch receipt?**

Atlas · 2026-03-01 · €28.01 · EN

<details>
<summary>Reveal the expected decision and compare five traces</summary>

Expected **REVIEW** with `AT-ME-v2`.

| Method | Top hit | Evidence used | Outcome | Strict |
|:--|:--|:--|:--|:--|
| BM25 · first hit | — | — | NO_EVIDENCE | **Miss** |
| BM25 · same rule | — | — | NO_EVIDENCE | **Miss** |
| BM25 · glossary | `AT-ME-v2` | `AT-ME-v2` | REVIEW | Pass |
| MiniLM | `AT-ME-v2` | `AT-ME-v2` | REVIEW | Pass |
| RRF hybrid | `AT-ME-v2` | `AT-ME-v2` | REVIEW | Pass |

**Sources cited or expected**

- `AT-ME-v2` · FR · cosine 0.492 · Chaque repas professionnel est remboursable à hauteur de 32,00 EUR par justificatif. Cette limite vaut au restaurant comme à l’hôtel.

[Back to the index](#inspect-any-case)

</details>

### q16

**Puis-je déclarer mon dîner à la gare ?**

Boreal · 2026-04-15 · €22.01 · FR

<details>
<summary>Reveal the expected decision and compare five traces</summary>

Expected **DENY** with `BO-ME-v1`.

| Method | Top hit | Evidence used | Outcome | Strict |
|:--|:--|:--|:--|:--|
| BM25 · first hit | `BO-RA-v1` | `BO-RA-v1` | REVIEW | **Miss** |
| BM25 · same rule | `BO-RA-v1` | `BO-RA-v1` | REVIEW | **Miss** |
| BM25 · glossary | `BO-ME-v1` | `BO-ME-v1` | DENY | Pass |
| MiniLM | `BO-ME-v1` | `BO-ME-v1` | DENY | Pass |
| RRF hybrid | `BO-ME-v1` | `BO-ME-v1` | DENY | Pass |

**Sources cited or expected**

- `BO-ME-v1` · EN · cosine 0.501 · The reimbursement cap for meals during work travel is EUR 22.00 per receipt, including meals at a station.
- `BO-RA-v1` · FR · cosine 0.374 · Les billets de train sont remboursés dans la limite de 60,00 EUR par reçu, quelle que soit la gare de départ.

[Back to the index](#inspect-any-case)

</details>

### q17

**Is my intercity train ticket covered?**

Atlas · 2026-04-15 · €85.01 · EN

<details>
<summary>Reveal the expected decision and compare five traces</summary>

Expected **DENY** with `AT-RA-v1`.

| Method | Top hit | Evidence used | Outcome | Strict |
|:--|:--|:--|:--|:--|
| BM25 · first hit | `AT-RA-v1` | `AT-RA-v1` | DENY | Pass |
| BM25 · same rule | `AT-RA-v1` | `AT-RA-v1` | DENY | Pass |
| BM25 · glossary | `AT-RA-v1` | `AT-RA-v1` | DENY | Pass |
| MiniLM | `AT-RA-v1` | `AT-RA-v1` | DENY | Pass |
| RRF hybrid | `AT-RA-v1` | `AT-RA-v1` | DENY | Pass |

**Sources cited or expected**

- `AT-RA-v1` · EN · cosine 0.557 · The maximum train fare is EUR 85.00 per receipt. A taxi to the station needs a separate claim.

[Back to the index](#inspect-any-case)

</details>

### q18

**Mon aller simple en TGV rentre-t-il dans le plafond ?**

Atlas · 2026-04-15 · €85.00 · FR

<details>
<summary>Reveal the expected decision and compare five traces</summary>

Expected **REVIEW** with `AT-RA-v1`.

| Method | Top hit | Evidence used | Outcome | Strict |
|:--|:--|:--|:--|:--|
| BM25 · first hit | — | — | NO_EVIDENCE | **Miss** |
| BM25 · same rule | — | — | NO_EVIDENCE | **Miss** |
| BM25 · glossary | `AT-RA-v1` | `AT-RA-v1` | REVIEW | Pass |
| MiniLM | — | — | NO_EVIDENCE | **Miss** |
| RRF hybrid | — | — | NO_EVIDENCE | **Miss** |

**Sources cited or expected**

- `AT-RA-v1` · EN · cosine 0.058 · The maximum train fare is EUR 85.00 per receipt. A taxi to the station needs a separate claim.

[Back to the index](#inspect-any-case)

</details>

### q19

**Can I claim this rail fare?**

Boreal · 2026-04-15 · €60.00 · EN

<details>
<summary>Reveal the expected decision and compare five traces</summary>

Expected **REVIEW** with `BO-RA-v1`.

| Method | Top hit | Evidence used | Outcome | Strict |
|:--|:--|:--|:--|:--|
| BM25 · first hit | — | — | NO_EVIDENCE | **Miss** |
| BM25 · same rule | — | — | NO_EVIDENCE | **Miss** |
| BM25 · glossary | `BO-RA-v1` | `BO-RA-v1` | REVIEW | Pass |
| MiniLM | `BO-RA-v1` | `BO-RA-v1` | REVIEW | Pass |
| RRF hybrid | `BO-RA-v1` | `BO-RA-v1` | REVIEW | Pass |

**Sources cited or expected**

- `BO-RA-v1` · FR · cosine 0.566 · Les billets de train sont remboursés dans la limite de 60,00 EUR par reçu, quelle que soit la gare de départ.

[Back to the index](#inspect-any-case)

</details>

### q20

**Le billet de train est-il intégralement remboursable ?**

Boreal · 2026-04-15 · €62.00 · FR

<details>
<summary>Reveal the expected decision and compare five traces</summary>

Expected **DENY** with `BO-RA-v1`.

| Method | Top hit | Evidence used | Outcome | Strict |
|:--|:--|:--|:--|:--|
| BM25 · first hit | `BO-RA-v1` | `BO-RA-v1` | DENY | Pass |
| BM25 · same rule | `BO-RA-v1` | `BO-RA-v1` | DENY | Pass |
| BM25 · glossary | `BO-RA-v1` | `BO-RA-v1` | DENY | Pass |
| MiniLM | `BO-RA-v1` | `BO-RA-v1` | DENY | Pass |
| RRF hybrid | `BO-RA-v1` | `BO-RA-v1` | DENY | Pass |

**Sources cited or expected**

- `BO-RA-v1` · FR · cosine 0.756 · Les billets de train sont remboursés dans la limite de 60,00 EUR par reçu, quelle que soit la gare de départ.

[Back to the index](#inspect-any-case)

</details>

### q21

**Can I claim the fee for leaving my car at the train station?**

Atlas · 2026-04-15 · €18.00 · EN

<details>
<summary>Reveal the expected decision and compare five traces</summary>

Expected **REVIEW** with `AT-PK-v1`.

| Method | Top hit | Evidence used | Outcome | Strict |
|:--|:--|:--|:--|:--|
| BM25 · first hit | `AT-RA-v1` | `AT-RA-v1` | REVIEW | **Miss** |
| BM25 · same rule | `AT-RA-v1` | `AT-RA-v1` | REVIEW | **Miss** |
| BM25 · glossary | `AT-RA-v1` | `AT-RA-v1` | REVIEW | **Miss** |
| MiniLM | `AT-RA-v1` | `AT-RA-v1` | REVIEW | **Miss** |
| RRF hybrid | `AT-RA-v1` | `AT-RA-v1` | REVIEW | **Miss** |

**Sources cited or expected**

- `AT-PK-v1` · FR · cosine 0.583 · Les frais de parking sont plafonnés à 18,00 EUR par reçu. Cette règle couvre les parkings de gare et d’hôtel.
- `AT-RA-v1` · EN · cosine 0.671 · The maximum train fare is EUR 85.00 per receipt. A taxi to the station needs a separate claim.

[Back to the index](#inspect-any-case)

</details>

### q22

**Puis-je passer le parking de l’hôtel en frais ?**

Atlas · 2026-04-15 · €18.01 · FR

<details>
<summary>Reveal the expected decision and compare five traces</summary>

Expected **DENY** with `AT-PK-v1`.

| Method | Top hit | Evidence used | Outcome | Strict |
|:--|:--|:--|:--|:--|
| BM25 · first hit | `AT-HT-v1` | `AT-HT-v1` | REVIEW | **Miss** |
| BM25 · same rule | `AT-HT-v1` | `AT-HT-v1`, `AT-STAY-v1` | REVIEW | **Miss** |
| BM25 · glossary | `AT-PK-v1` | `AT-PK-v1` | DENY | Pass |
| MiniLM | `AT-HT-v1` | `AT-HT-v1`, `AT-STAY-v1` | REVIEW | **Miss** |
| RRF hybrid | `AT-HT-v1` | `AT-HT-v1`, `AT-STAY-v1` | REVIEW | **Miss** |

**Sources cited or expected**

- `AT-HT-v1` · FR · cosine 0.715 · Le remboursement des frais de chambre d’hôtel est plafonné à 120,00 EUR par facture. Le parking est traité séparément.
- `AT-PK-v1` · FR · cosine 0.688 · Les frais de parking sont plafonnés à 18,00 EUR par reçu. Cette règle couvre les parkings de gare et d’hôtel.
- `AT-STAY-v1` · EN · cosine 0.540 · For hotel accommodation, the maximum reimbursable room charge is EUR 120.00 per receipt. Meals are a separate expense.

[Back to the index](#inspect-any-case)

</details>

### q23

**Is the parking charge reimbursable?**

Boreal · 2026-04-30 · €15.00 · EN

<details>
<summary>Reveal the expected decision and compare five traces</summary>

Expected **NO_EVIDENCE** with —.

| Method | Top hit | Evidence used | Outcome | Strict |
|:--|:--|:--|:--|:--|
| BM25 · first hit | — | — | NO_EVIDENCE | Pass |
| BM25 · same rule | — | — | NO_EVIDENCE | Pass |
| BM25 · glossary | — | — | NO_EVIDENCE | Pass |
| MiniLM | — | — | NO_EVIDENCE | Pass |
| RRF hybrid | — | — | NO_EVIDENCE | Pass |

**Sources cited or expected**

No source was cited or expected.

[Back to the index](#inspect-any-case)

</details>

### q24

**Mon ticket de stationnement est-il accepté ?**

Boreal · 2026-05-01 · €15.00 · FR

<details>
<summary>Reveal the expected decision and compare five traces</summary>

Expected **REVIEW** with `BO-PK-v1`.

| Method | Top hit | Evidence used | Outcome | Strict |
|:--|:--|:--|:--|:--|
| BM25 · first hit | — | — | NO_EVIDENCE | **Miss** |
| BM25 · same rule | — | — | NO_EVIDENCE | **Miss** |
| BM25 · glossary | `BO-PK-v1` | `BO-PK-v1` | REVIEW | Pass |
| MiniLM | `BO-PK-v1` | `BO-PK-v1` | REVIEW | Pass |
| RRF hybrid | `BO-PK-v1` | `BO-PK-v1` | REVIEW | Pass |

**Sources cited or expected**

- `BO-PK-v1` · EN · cosine 0.497 · Boreal reimburses parking charges up to EUR 15.00 per receipt, including car parks at railway stations.

[Back to the index](#inspect-any-case)

</details>

### q25

**Can I expense my Wi-Fi pass on the train?**

Atlas · 2026-04-15 · €12.01 · EN

<details>
<summary>Reveal the expected decision and compare five traces</summary>

Expected **DENY** with `AT-NET-v1`.

| Method | Top hit | Evidence used | Outcome | Strict |
|:--|:--|:--|:--|:--|
| BM25 · first hit | `AT-NET-v1` | `AT-NET-v1` | DENY | Pass |
| BM25 · same rule | `AT-NET-v1` | `AT-NET-v1` | DENY | Pass |
| BM25 · glossary | `AT-NET-v1` | `AT-NET-v1` | DENY | Pass |
| MiniLM | `AT-NET-v1` | `AT-NET-v1` | DENY | Pass |
| RRF hybrid | `AT-NET-v1` | `AT-NET-v1` | DENY | Pass |

**Sources cited or expected**

- `AT-NET-v1` · EN · cosine 0.735 · The maximum charge for a Wi-Fi pass is EUR 12.00 per receipt, including internet access purchased on a train.

[Back to the index](#inspect-any-case)

</details>

### q26

**J’ai payé une connexion sans fil dans le train. Puis-je la déclarer ?**

Atlas · 2026-04-15 · €12.00 · FR

<details>
<summary>Reveal the expected decision and compare five traces</summary>

Expected **REVIEW** with `AT-NET-v1`.

| Method | Top hit | Evidence used | Outcome | Strict |
|:--|:--|:--|:--|:--|
| BM25 · first hit | `AT-RA-v1` | `AT-RA-v1` | REVIEW | **Miss** |
| BM25 · same rule | `AT-RA-v1` | `AT-RA-v1` | REVIEW | **Miss** |
| BM25 · glossary | `AT-RA-v1` | `AT-RA-v1` | REVIEW | **Miss** |
| MiniLM | `AT-NET-v1` | `AT-NET-v1` | REVIEW | Pass |
| RRF hybrid | `AT-NET-v1` | `AT-NET-v1` | REVIEW | Pass |

**Sources cited or expected**

- `AT-NET-v1` · EN · cosine 0.603 · The maximum charge for a Wi-Fi pass is EUR 12.00 per receipt, including internet access purchased on a train.
- `AT-RA-v1` · EN · cosine 0.472 · The maximum train fare is EUR 85.00 per receipt. A taxi to the station needs a separate claim.

[Back to the index](#inspect-any-case)

</details>

### q27

**Can I expense my Wi-Fi pass on the train?**

Boreal · 2026-04-15 · €12.01 · EN

<details>
<summary>Reveal the expected decision and compare five traces</summary>

Expected **NO_EVIDENCE** with —.

| Method | Top hit | Evidence used | Outcome | Strict |
|:--|:--|:--|:--|:--|
| BM25 · first hit | `BO-RA-v1` | `BO-RA-v1` | REVIEW | **Miss** |
| BM25 · same rule | `BO-RA-v1` | `BO-RA-v1` | REVIEW | **Miss** |
| BM25 · glossary | `BO-RA-v1` | `BO-RA-v1` | REVIEW | **Miss** |
| MiniLM | `BO-RA-v1` | `BO-RA-v1` | REVIEW | **Miss** |
| RRF hybrid | `BO-RA-v1` | `BO-RA-v1` | REVIEW | **Miss** |

**Sources cited or expected**

- `BO-RA-v1` · FR · cosine 0.517 · Les billets de train sont remboursés dans la limite de 60,00 EUR par reçu, quelle que soit la gare de départ.

[Back to the index](#inspect-any-case)

</details>

### q28

**Mon abonnement à une salle de sport est-il remboursable ?**

Boreal · 2026-04-15 · €32.00 · FR

<details>
<summary>Reveal the expected decision and compare five traces</summary>

Expected **NO_EVIDENCE** with —.

| Method | Top hit | Evidence used | Outcome | Strict |
|:--|:--|:--|:--|:--|
| BM25 · first hit | — | — | NO_EVIDENCE | Pass |
| BM25 · same rule | — | — | NO_EVIDENCE | Pass |
| BM25 · glossary | — | — | NO_EVIDENCE | Pass |
| MiniLM | — | — | NO_EVIDENCE | Pass |
| RRF hybrid | — | — | NO_EVIDENCE | Pass |

**Sources cited or expected**

No source was cited or expected.

[Back to the index](#inspect-any-case)

</details>

### q29

**Can I submit the cab fare from the hotel?**

Atlas · 2026-05-31 · €89.00 · EN

<details>
<summary>Reveal the expected decision and compare five traces</summary>

Expected **CONFLICT** with `AT-TX-v2`, `AT-MOB-v1`.

| Method | Top hit | Evidence used | Outcome | Strict |
|:--|:--|:--|:--|:--|
| BM25 · first hit | `AT-MOB-v1` | `AT-MOB-v1` | DENY | **Miss** |
| BM25 · same rule | `AT-MOB-v1` | `AT-MOB-v1`, `AT-TX-v2` | CONFLICT | Pass |
| BM25 · glossary | `AT-RA-v1` | `AT-RA-v1` | DENY | **Miss** |
| MiniLM | `AT-HT-v1` | `AT-HT-v1`, `AT-STAY-v1` | REVIEW | **Miss** |
| RRF hybrid | `AT-HT-v1` | `AT-HT-v1`, `AT-STAY-v1` | REVIEW | **Miss** |

**Sources cited or expected**

- `AT-HT-v1` · FR · cosine 0.638 · Le remboursement des frais de chambre d’hôtel est plafonné à 120,00 EUR par facture. Le parking est traité séparément.
- `AT-MOB-v1` · EN · cosine 0.614 · The maximum for a taxi ride is EUR 40.00 per receipt. The same limit applies to cab fares to the office or hotel.
- `AT-RA-v1` · EN · cosine 0.525 · The maximum train fare is EUR 85.00 per receipt. A taxi to the station needs a separate claim.
- `AT-STAY-v1` · EN · cosine 0.615 · For hotel accommodation, the maximum reimbursable room charge is EUR 120.00 per receipt. Meals are a separate expense.
- `AT-TX-v2` · FR · cosine 0.556 · Le plafond de remboursement des frais de taxi est de 55,00 EUR par justificatif, y compris pour rejoindre le bureau.

[Back to the index](#inspect-any-case)

</details>

### q30

**Puis-je déclarer le nettoyage à sec de ma veste à l’hôtel ?**

Atlas · 2026-04-15 · €17.00 · FR

<details>
<summary>Reveal the expected decision and compare five traces</summary>

Expected **NO_EVIDENCE** with —.

| Method | Top hit | Evidence used | Outcome | Strict |
|:--|:--|:--|:--|:--|
| BM25 · first hit | `AT-HT-v1` | `AT-HT-v1` | REVIEW | **Miss** |
| BM25 · same rule | `AT-HT-v1` | `AT-HT-v1`, `AT-STAY-v1` | REVIEW | **Miss** |
| BM25 · glossary | `AT-HT-v1` | `AT-HT-v1`, `AT-STAY-v1` | REVIEW | **Miss** |
| MiniLM | `AT-HT-v1` | `AT-HT-v1`, `AT-STAY-v1` | REVIEW | **Miss** |
| RRF hybrid | `AT-HT-v1` | `AT-HT-v1`, `AT-STAY-v1` | REVIEW | **Miss** |

**Sources cited or expected**

- `AT-HT-v1` · FR · cosine 0.452 · Le remboursement des frais de chambre d’hôtel est plafonné à 120,00 EUR par facture. Le parking est traité séparément.
- `AT-STAY-v1` · EN · cosine 0.387 · For hotel accommodation, the maximum reimbursable room charge is EUR 120.00 per receipt. Meals are a separate expense.

[Back to the index](#inspect-any-case)

</details>
