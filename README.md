<a href="https://klaam.ai/"><img src="https://raw.githubusercontent.com/Erik786/Erik786/main/media/ai-en.svg" width="100%" alt="Eric G. — Agentic AI and private RAG. Founder of Klaam Studio."></a>

**[Explore the RAG lab ↗](https://github.com/Erik786/Erik786/tree/main/agent-lab)** &nbsp; · &nbsp; [Contact on GitHub](https://github.com/Erik786/Erik786/issues/new?template=project.yml) &nbsp; · &nbsp; [Klaam Studio](https://klaam.ai/) &nbsp; · &nbsp; [Français](https://github.com/Erik786/Erik786/blob/main/FR.md)

I build **multi-agent systems, private RAG pipelines and LLM evaluations**. At Klaam Studio, we run [around 30 specialized agents](https://klaam.ai/work/agent-fleet/). I design how they share knowledge, when they can call a tool and which decisions require human approval.

## What does a score of 24/30 hide?

I compared five retrieval strategies on 30 synthetic English and French expense claims. A pass requires the correct decision **and** the exact set of applicable sources. BM25 with a bilingual glossary and multilingual MiniLM each passed 24 cases. Only 22 passes overlapped.

<a href="https://github.com/Erik786/Erik786/blob/main/agent-lab/REPORT.md"><img src="https://raw.githubusercontent.com/Erik786/Erik786/main/media/score-en.svg" width="100%" alt="BM25 with a glossary and MiniLM both passed 24 of 30 cases. Their pass and fail results differ on cases 6, 18, 22 and 26."></a>

MiniLM missed **one conflict** between policies and sent **four claims** to review incorrectly. The glossary missed **two conflicts** and sent **two claims** to review incorrectly. I’d investigate the cost of each error before choosing a retriever.

<details>
<summary><strong>Try case 21</strong> · A driver pays €18 to park at a train station. All five methods send the claim to review. Did they pass?</summary>

**All five failed.** They cited the €85 rail allowance. The parking limit is €18. Both rules happen to produce the same decision for this receipt. At €18.01 the distinction changes the outcome.

[Inspect all five traces](https://github.com/Erik786/Erik786/blob/main/agent-lab/REPORT.md#q21) · [See the hotel parking case at €18.01](https://github.com/Erik786/Erik786/blob/main/agent-lab/REPORT.md#q22)

</details>

**[Inspect 150 predictions](https://github.com/Erik786/Erik786/blob/main/agent-lab/REPORT.md)** · [Ranking code](https://github.com/Erik786/Erik786/blob/main/agent-lab/benchmark.py) · [MiniLM inference run](https://github.com/Erik786/Erik786/actions/runs/51939134059) · [56 tests in CI](https://github.com/Erik786/Erik786/actions/runs/51939346482)

## How I design agents

**[Orchestration and shared memory](https://klaam.ai/work/agent-fleet/)**  
I use NATS for inter-agent messages and Neo4j for shared knowledge. Each agent has a defined role. Supervisors limit spending, and code changes require review before merge.

**[Private retrieval and knowledge graphs](https://klaam.ai/work/private-knowledge/)**  
I connect LangGraph workflows to PostgreSQL and Neo4j. I scope retrieval by client and effective date before ranking, then look for conflicting sources before the agent acts. [Inspect a bilingual abstention test](https://github.com/Erik786/Erik786/tree/main/retrieval).

**[Human approval and tool execution](https://github.com/Erik786/Erik786/blob/main/agent-lab/gate.py)**  
An approval binds the amount, evidence and request revision. A one-cent change invalidates the approval. A retry of the same approved event produces no duplicate in the SQLite simulation.

**[LLM evaluation and release decisions](https://github.com/Erik786/Erik786/tree/main/evals)**  
I score the order and arguments of tool calls, then check results by language. In a [2,000-request simulation](https://github.com/Erik786/Erik786/tree/main/canary), French p95 latency tripled while global p95 stayed at 400 ms.

<details>
<summary><strong>Reproduce the benchmark and approval checks</strong> · Python 3.11+ · Offline replay</summary>

```sh
git clone https://github.com/Erik786/Erik786.git
cd Erik786
python3 -B verify.py
cd agent-lab
python3 -B -m unittest discover
python3 -B benchmark.py --scores scores.json
python3 -B demo.py --simulate-approval
```

[Recompute embeddings on CPU](https://github.com/Erik786/Erik786/tree/main/agent-lab#recompute-embeddings-on-cpu) · [Test idempotent API delivery](https://github.com/Erik786/Erik786/tree/main/outbox)

These AI-assisted examples use synthetic data. The retrieval lab uses a real embedding model and deterministic policy rules. It does not evaluate generated answers or execute payments.

</details>

## Work with me

I work in English and French on agent architecture, private RAG and evaluation. Bring one decision your agent needs to make and one mistake it cannot afford.

**[Discuss an AI project on GitHub ↗](https://github.com/Erik786/Erik786/issues/new?template=project.yml)**  
Issues are public. Please leave out names, customer data, logs and credentials.
