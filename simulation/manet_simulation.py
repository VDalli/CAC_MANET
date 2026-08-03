from __future__ import annotations

import math
import random
from collections import deque
from dataclasses import dataclass
from typing import Dict, Iterable, List, Tuple

TOPICS = ("emergency", "weather", "status")


@dataclass(frozen=True)
class MobilityProfile:
    name: str
    speed: float
    packet_loss: float


@dataclass(frozen=True)
class SimulationConfig:
    area_size: float = 100.0
    radio_range: float = 35.0
    message_count: int = 150
    ttl: int = 6
    relevance_threshold: float = 0.5


@dataclass
class Node:
    idx: int
    x: float
    y: float
    interests: Dict[str, float]


@dataclass
class SimulationResult:
    policy: str
    mobility: str
    node_count: int
    delivery_ratio: float
    avg_delay_hops: float
    overhead: float
    context_relevance: float
    energy_proxy: float


def _distance(a: Node, b: Node) -> float:
    return math.hypot(a.x - b.x, a.y - b.y)


def _initialize_nodes(node_count: int, config: SimulationConfig, rng: random.Random) -> List[Node]:
    nodes: List[Node] = []
    for idx in range(node_count):
        interests = {topic: rng.random() for topic in TOPICS}
        nodes.append(
            Node(
                idx=idx,
                x=rng.uniform(0, config.area_size),
                y=rng.uniform(0, config.area_size),
                interests=interests,
            )
        )
    return nodes


def _move_nodes(nodes: Iterable[Node], profile: MobilityProfile, config: SimulationConfig, rng: random.Random) -> None:
    for node in nodes:
        node.x = min(max(node.x + rng.uniform(-profile.speed, profile.speed), 0.0), config.area_size)
        node.y = min(max(node.y + rng.uniform(-profile.speed, profile.speed), 0.0), config.area_size)


def _build_neighbors(nodes: List[Node], config: SimulationConfig) -> Dict[int, List[int]]:
    neighbors: Dict[int, List[int]] = {node.idx: [] for node in nodes}
    for i, a in enumerate(nodes):
        for b in nodes[i + 1 :]:
            if _distance(a, b) <= config.radio_range:
                neighbors[a.idx].append(b.idx)
                neighbors[b.idx].append(a.idx)
    return neighbors


def _forward_targets(
    policy: str,
    current_idx: int,
    topic: str,
    neighbors: Dict[int, List[int]],
    nodes: List[Node],
) -> List[int]:
    candidates = neighbors[current_idx]
    if policy == "baseline":
        return candidates
    scored = sorted(
        candidates,
        key=lambda idx: (nodes[idx].interests[topic], len(neighbors[idx])),
        reverse=True,
    )
    return scored[: max(1, len(scored) // 2)]


def run_single(
    policy: str,
    node_count: int,
    mobility: MobilityProfile,
    seed: int,
    config: SimulationConfig | None = None,
) -> SimulationResult:
    cfg = config or SimulationConfig()
    rng = random.Random(seed)
    nodes = _initialize_nodes(node_count=node_count, config=cfg, rng=rng)

    useful_targets_total = 0
    useful_deliveries = 0
    delays: List[int] = []
    relevance_scores: List[float] = []
    transmissions = 0
    retransmissions = 0

    for _ in range(cfg.message_count):
        _move_nodes(nodes, profile=mobility, config=cfg, rng=rng)
        neighbors = _build_neighbors(nodes, cfg)
        topic = rng.choice(TOPICS)
        src = rng.randrange(node_count)
        useful_targets = {
            n.idx for n in nodes if n.idx != src and n.interests[topic] >= cfg.relevance_threshold
        }
        useful_targets_total += len(useful_targets)

        queue: deque[Tuple[int, int]] = deque([(src, 0)])
        seen = {src}

        while queue:
            current, depth = queue.popleft()
            if depth >= cfg.ttl:
                continue
            targets = _forward_targets(policy, current, topic, neighbors, nodes)
            for target in targets:
                if target in seen:
                    continue
                transmissions += 1
                if rng.random() < mobility.packet_loss:
                    retransmissions += 1
                    continue
                seen.add(target)
                queue.append((target, depth + 1))
                if target in useful_targets:
                    useful_deliveries += 1
                    delays.append(depth + 1)
                    relevance_scores.append(nodes[target].interests[topic])

    delivery_ratio = useful_deliveries / useful_targets_total if useful_targets_total else 0.0
    avg_delay_hops = sum(delays) / len(delays) if delays else 0.0
    overhead = float(transmissions + retransmissions)
    context_relevance = sum(relevance_scores) / len(relevance_scores) if relevance_scores else 0.0
    energy_proxy = transmissions / useful_deliveries if useful_deliveries else float("inf")

    return SimulationResult(
        policy=policy,
        mobility=mobility.name,
        node_count=node_count,
        delivery_ratio=delivery_ratio,
        avg_delay_hops=avg_delay_hops,
        overhead=overhead,
        context_relevance=context_relevance,
        energy_proxy=energy_proxy,
    )


def run_experiment(seed: int = 2026) -> List[SimulationResult]:
    mobility_profiles = (
        MobilityProfile(name="low", speed=2.0, packet_loss=0.05),
        MobilityProfile(name="medium", speed=5.0, packet_loss=0.10),
        MobilityProfile(name="high", speed=9.0, packet_loss=0.18),
    )
    node_counts = (20, 35, 50)
    policies = ("baseline", "context_aware")

    results: List[SimulationResult] = []
    counter = 0
    for mobility in mobility_profiles:
        for node_count in node_counts:
            for policy in policies:
                result = run_single(
                    policy=policy,
                    node_count=node_count,
                    mobility=mobility,
                    seed=seed + counter,
                )
                results.append(result)
                counter += 1
    return results


def as_table_rows(results: Iterable[SimulationResult]) -> List[Dict[str, float | str | int]]:
    rows: List[Dict[str, float | str | int]] = []
    for r in results:
        rows.append(
            {
                "mobility": r.mobility,
                "nodes": r.node_count,
                "policy": r.policy,
                "delivery_ratio": round(r.delivery_ratio, 4),
                "avg_delay_hops": round(r.avg_delay_hops, 4),
                "overhead": round(r.overhead, 2),
                "context_relevance": round(r.context_relevance, 4),
                "energy_proxy": round(r.energy_proxy, 4) if math.isfinite(r.energy_proxy) else float("inf"),
            }
        )
    return rows
