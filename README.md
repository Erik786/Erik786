<a href="https://klaam.ai/"><img src="https://raw.githubusercontent.com/Erik786/Erik786/main/media/ai-en.svg" width="100%" alt="Eric G. — Agentic AI and private RAG, founder of Klaam Studio"></a>

**[Discuss an AI project ↗](https://github.com/Erik786/Erik786/issues/new?template=project.yml)** &nbsp; · &nbsp; [Klaam Studio](https://klaam.ai/) &nbsp; · &nbsp; [Python & Docker CI](https://github.com/Erik786/Erik786/actions/workflows/verify.yml) &nbsp; · &nbsp; [Version française](https://github.com/Erik786/Erik786/blob/main/FR.md)

I build **AI agents that reason over private documents and act through APIs**. I define what each agent can read, which actions require approval and how to verify the result from its tool calls.

## Agentic AI, private RAG and evaluation

**[Multi-agent orchestration](https://klaam.ai/work/agent-fleet/)**  
At Klaam Studio, we run around **30 specialized agents**. I use NATS for messaging and Neo4j for shared knowledge. Supervisors enforce spending limits, and code changes require review before merge.

**[Private RAG and knowledge graphs](https://klaam.ai/work/private-knowledge/)**  
I use LangGraph, PostgreSQL and Neo4j to connect agents to private knowledge. I separate documents by client and business area. In bilingual retrieval, I filter by workspace and effective date before ranking. A perfect text match can still be the wrong policy.

**[LLM evaluation and tool calling](https://github.com/Erik786/Erik786/tree/main/evals)**  
I compare tool calls with the expected arguments, approval sequence and final outcome. In one test, the agent gets the refund amount right but switches to the wrong invoice. The pass rate stays flat. The evaluator flags the new error.

## When should a RAG system abstain?

An employee asks how quickly they must report damaged equipment. The English and French policies are both in force, but they give different deadlines.

<a href="https://github.com/Erik786/Erik786/tree/main/retrieval"><img src="https://raw.githubusercontent.com/Erik786/Erik786/main/media/policy-en.svg" width="100%" alt="IT-12 section 3 gives 24 hours. OPS-08 section 1.3 gives 48 hours. The retriever cites both policies and declines to choose."></a>

My [retrieval test](https://github.com/Erik786/Erik786/blob/main/retrieval/test_retrieve.py) checks that reversing the order of the documents leaves the decision unchanged. The system cites both sources and leaves the deadline unresolved.

### How I test agents before release

- **[Tool use](https://github.com/Erik786/Erik786/tree/main/evals)** · Replay six English and French refund traces. Catch a premature write, a duplicate attempt and a refund in the wrong workspace and currency.
- **[Recovery after a worker crash](https://github.com/Erik786/Erik786/tree/main/outbox)** · Simulate a crash after a CRM accepts a ticket. Retry with the same event ID and verify that only one ticket exists.
- **[Multilingual evaluation](https://github.com/Erik786/Erik786/tree/main/canary)** · Check 2,000 simulated requests by language. French p95 latency triples while global p95 stays at 400 ms.

The four AI-assisted examples use synthetic data, recorded traces and lexical retrieval. They test specific decisions offline without running a live model.

<details>
<summary><strong>Run all four examples and 35 tests</strong> · Python 3.10+ · Standard library</summary>

Clone the repository and run the checks without API keys.

```sh
git clone https://github.com/Erik786/Erik786.git
cd Erik786
python3 verify.py
```

To run the checks in a container after cloning, build the image from the repository root. The test process uses an unprivileged user and writes temporary SQLite files under `/tmp`.

```sh
docker build -t erik786-checks .
docker run --rm --network none --read-only --tmpfs /tmp:rw,nosuid,nodev,size=64m erik786-checks
```

[Read the verification script](https://github.com/Erik786/Erik786/blob/main/verify.py) · [Inspect the Python and Docker test run](https://github.com/Erik786/Erik786/actions/runs/51936275493)

</details>

## Work with me

I help teams design multi-agent workflows, build private RAG systems and evaluate LLMs in English and French. Tell me one decision your agent needs to make and what would make that decision unsafe.

**[Discuss an AI project on GitHub ↗](https://github.com/Erik786/Erik786/issues/new?template=project.yml)**  
Issues are public. Please leave out names, customer data, logs and credentials.
