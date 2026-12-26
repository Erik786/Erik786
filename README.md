# AI agents & production reliability

I'm Eric, founder of **[Klaam Studio](https://klaam.ai/)** and a former CTO. I help engineering teams build agents that work with private documents, call business APIs and recover when a request fails halfway through.

**[Discuss a project on GitHub](https://github.com/Erik786/Erik786/issues/new?template=project.yml)** · [En français](https://github.com/Erik786/Erik786/blob/main/FR.md) · Remote consulting · France, Switzerland & the US

## Three failures worth testing

| Engineering problem | What the demo catches |
| :--- | :--- |
| [**A model update slows down French requests**](https://github.com/Erik786/Erik786/tree/main/canary) | Global p95 latency stays at 400 ms. For French requests it jumps to 1,200 ms. The release check recommends a rollback. |
| [**An agent reports success before approval**](https://github.com/Erik786/Erik786/tree/main/evals) | A trace evaluator catches premature writes, duplicate calls and refunds routed to the wrong workspace or currency. |
| [**A CRM saves a ticket but the worker crashes**](https://github.com/Erik786/Erik786/tree/main/outbox) | The worker retries after its lease expires. The CRM keeps one ticket and rejects conflicting data. A late acknowledgement cannot close the new job. |

These AI-assisted demos use synthetic data. **23 tests** run offline with Python 3.10+ and its standard library.

```sh
git clone https://github.com/Erik786/Erik786.git
cd Erik786
python3 verify.py
```

## Work with Klaam Studio

I take on **agent evaluations, private retrieval (RAG), AWS integrations and production debugging**. A good starting point is one failing workflow and the behavior you expect. I can turn that into a reproducible test, a focused fix and a rollout plan.

[Start a conversation in English or French](https://github.com/Erik786/Erik786/issues/new?template=project.yml) · GitHub issues are public. Please leave out customer data, logs and credentials.
