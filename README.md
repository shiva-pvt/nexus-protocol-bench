# Nexus Protocol Bench

<p align="left">
  <img src="https://img.shields.io/badge/Domain-Performance_Engineering-EC4899?style=flat-square" alt="Performance"/>
  <img src="https://img.shields.io/badge/Java-21%2B-ED8B00?style=flat-square" alt="Java"/>
  <img src="https://img.shields.io/badge/Python-3.11%2B-3776AB?style=flat-square" alt="Python"/>
  <img src="https://img.shields.io/badge/License-MIT-10B981?style=flat-square" alt="MIT"/>
</p>

**Nexus Protocol Bench** pairs a **Java nanosecond JIT-warmed microbenchmark harness** (`p50`/`p95`/`p99` + throughput) with a **Python CI regression gate** that blocks pull requests when tail latency regresses beyond an SLA threshold.

```mermaid
flowchart LR
  JVM["Java MicroBench (Warmup + NanoTime)"] -->|JSON Metrics| Gate["Python p99 Regression Gate"]
  Gate -->|Delta <= Threshold| Pass["CI Approved"]
  Gate -->|Delta > Threshold| Fail["Block Merge"]
```

## Quickstart

```bash
PYTHONPATH=python python -m unittest discover -s tests -v
```
