<a href="https://klaam.ai/"><img src="https://raw.githubusercontent.com/Erik786/Erik786/main/media/eric-en.svg" width="100%" alt="Eric G. — AI systems engineer and founder of Klaam Studio"></a>

**[Discuss a project on GitHub ↗](https://github.com/Erik786/Erik786/issues/new?template=project.yml)** &nbsp; · &nbsp; [Klaam Studio](https://klaam.ai/) &nbsp; · &nbsp; [Python & Docker CI](https://github.com/Erik786/Erik786/actions/workflows/verify.yml) &nbsp; · &nbsp; [Version française](https://github.com/Erik786/Erik786/blob/main/FR.md)

I build AI agents and test what happens when they get things wrong. At **[Klaam Studio](https://klaam.ai/)**, we run [around 30 specialized agents](https://klaam.ai/work/agent-fleet/). They share a knowledge graph and exchange messages over NATS. They can propose code changes, but every merge into `main` needs review.

## Selected work

**[Solventis](https://klaam.ai/work/solventis/) · Switzerland** &nbsp; *In-house product in development*  
Five agents handle steps in healthcare debt recovery. A state machine and a Rust rules engine determine which action is allowed next.

**[LeFinancement.re](https://klaam.ai/work/lefinancement-re/) · France** &nbsp; *Client project*  
A mortgage platform for borrowers, brokers and referral partners. The studio built an [AI assistant](https://klaam.ai/work/ayo/), an iOS partner app and integrations with SharePoint and Outlook.

**[Frame](https://klaam.ai/work/frame/) · United States** &nbsp; *Client project*  
The studio built live AI demos so visitors could try the startup’s productivity software directly on its website.

## Would you ship this release?

In this simulation, the global p95 latency holds at **400 ms** across two releases. Break down the same 2,000 requests by language and a different picture emerges.

<a href="https://github.com/Erik786/Erik786/tree/main/canary"><img src="https://raw.githubusercontent.com/Erik786/Erik786/main/media/p95-en.svg" width="100%" alt="Candidate p95 latency is 400 ms overall, 400 ms in English and 1,200 ms in French. The limit is 800 ms."></a>

**Roll back.** French traffic makes up just 10% of requests. Its p95 tripled, and its failure rate rose from 1% to 10%. [Run the release check](https://github.com/Erik786/Erik786/tree/main/canary) or [replay a false rollback and test the fix](https://github.com/Erik786/Erik786/blob/main/canary/BOUNDARY.md).

### Three more problems you can reproduce

- **[Agent evaluation](https://github.com/Erik786/Erik786/tree/main/evals)** · A refund looks successful. Check the recorded tool calls for missing approval, a duplicate write or the wrong currency.
- **[Bilingual retrieval](https://github.com/Erik786/Erik786/tree/main/retrieval)** · One policy says 24 hours, another says 48. Filter by workspace and date, cite both sources and flag the conflict.
- **[Reliable API delivery](https://github.com/Erik786/Erik786/tree/main/outbox)** · The CRM saves a ticket just before the worker crashes. Retry the request and verify that exactly one ticket exists.

<details>
<summary><strong>Run all four examples and 35 tests</strong> · Python 3.10+ · Standard library</summary>

These AI-assisted examples use synthetic data. After cloning, all checks run offline without API keys or a live model.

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

I take on **agent evaluations, private document search and AWS integrations** in English and French. Tell me what you want the system to do and one mistake it must never make.

**[Start a project conversation on GitHub ↗](https://github.com/Erik786/Erik786/issues/new?template=project.yml)**  
Issues are public. Please leave out names, customer data, logs and credentials.
