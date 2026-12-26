# When the CRM commits and the worker crashes

An agent creates a support ticket. The CRM saves it, then the worker crashes before recording success. Simply retrying can open a second ticket. Marking the request complete before sending it can lose the ticket altogether.

This example splits the source application and a simulated CRM into **two independent SQLite databases**. Run it from this directory with Python 3.10+.

```sh
python3 delivery.py
python3 -m unittest -v
```

| Simulated time | Event | Observable result |
|---|---|---|
| 0 s | Submit and claim a request | The request and its delivery intent commit together |
| 0 s | CRM accepts the ticket, then the worker stops | One ticket exists, and the request remains unacknowledged |
| 30 s | A second worker retries after the lease expires | The CRM recognizes the same workspace and event ID |
| 30 s | Both workers try to acknowledge | Only the current attempt can close the request |

The program prints `Tickets in CRM: 1`. Its clock advances without waiting. The tests also race two threads, force a local transaction failure and check that conflicting payloads are rejected.

## Where the guarantee ends

The sender permits repeated delivery. A unique constraint **at the receiver** prevents a repeated effect. Each retry must carry the same stable business event ID, even if an agent generates a new tool call ID. The workspace must come from a trusted source.

A real integration needs equivalent receiver support or a reconciliation step when the remote result is unknown. A local lock alone cannot settle that question. This sample leaves retry budgets, backoff, alerting, dead-letter handling and retention policy to the deployment.
