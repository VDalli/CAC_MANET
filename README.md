# CAC_MANET
Mobile Ad Hoc Networks (MANETs) support communication in environments that lack fixed infrastructure, but their dynamic topology, unreliable links, and unpredictable node mobility make consistent, relevant message delivery difficult. Large Language Models (LLMs) have separately demonstrated a strong capacity to interpret unstructured data and generate context-appropriate responses. This paper examines how the two technologies can be combined so that routing and information dissemination in a MANET are guided by semantic context extracted through an LLM rather than by topology metrics alone. We describe a context-aware architecture in which MANET nodes forward locally sensed data to a context-aware module that interfaces with an LLM server, which returns recommendations used to adapt routing and content delivery in real time.

## Simulation starter
This repository now includes a minimal Python simulation scaffold to evaluate:
- baseline MANET forwarding (topology-driven) vs
- context-aware forwarding (semantic relevance driven)

Scenario matrix:
- Mobility: low, medium, high
- Node density: 20, 35, 50 nodes
- Policy: baseline, context_aware

Metrics reported:
- delivery_ratio
- avg_delay_hops
- overhead
- context_relevance
- energy_proxy

Run:
```bash
python run_simulation.py
```

Run tests:
```bash
python -m unittest discover -s tests -p "test_*.py"
```
