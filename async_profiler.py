"""Core asyncio task and event-loop lag profiler for TachyonPulse."""

from __future__ import annotations

import asyncio
import time
from dataclasses import dataclass, field
from typing import Any, Callable, Coroutine


@dataclass
class TaskMetric:
    """Stores execution and scheduling latency metrics for a single coroutine task."""

    name: str
    created_at: float
    started_at: float | None = None
    finished_at: float | None = None
    step_count: int = 0
    active_cpu_ns: int = 0

    @property
    def queue_wait_ms(self) -> float:
        if self.started_at is None:
            return 0.0
        return (self.started_at - self.created_at) * 1000.0

    @property
    def total_wall_ms(self) -> float:
        if self.finished_at is None:
            return 0.0
        return (self.finished_at - self.created_at) * 1000.0


class AsyncLoopProfiler:
    """Non-blocking asyncio task factory wrapper to measure coroutine step durations."""

    def __init__(self, slow_step_threshold_ms: float = 25.0) -> None:
        self.slow_step_threshold_ms = slow_step_threshold_ms
        self.metrics: dict[int, TaskMetric] = {}
        self.slow_steps: list[dict[str, Any]] = []
        self._original_factory: Callable[..., asyncio.Task[Any]] | None = None

    def install(self, loop: asyncio.AbstractEventLoop | None = None) -> None:
        target_loop = loop or asyncio.get_running_loop()
        self._original_factory = target_loop.get_task_factory()
        target_loop.set_task_factory(self._task_factory)

    def uninstall(self, loop: asyncio.AbstractEventLoop | None = None) -> None:
        target_loop = loop or asyncio.get_running_loop()
        target_loop.set_task_factory(self._original_factory)

    def _task_factory(
        self,
        loop: asyncio.AbstractEventLoop,
        coro: Coroutine[Any, Any, Any],
        **kwargs: Any,
    ) -> asyncio.Task[Any]:
        task = (
            self._original_factory(loop, coro, **kwargs)
            if self._original_factory is not None
            else asyncio.Task(coro, loop=loop, **kwargs)
        )
        metric = TaskMetric(name=task.get_name(), created_at=time.perf_counter())
        self.metrics[id(task)] = metric

        orig_step = task._step  # type: ignore[attr-defined]

        def instrumented_step(exc: BaseException | None = None) -> None:
            now = time.perf_counter()
            if metric.started_at is None:
                metric.started_at = now
            t0 = time.perf_counter_ns()
            try:
                orig_step(exc)
            finally:
                elapsed_ns = time.perf_counter_ns() - t0
                metric.step_count += 1
                metric.active_cpu_ns += elapsed_ns
                step_ms = elapsed_ns / 1_000_000.0
                if step_ms >= self.slow_step_threshold_ms:
                    self.slow_steps.append(
                        {
                            "task": metric.name,
                            "step_ms": round(step_ms, 3),
                            "step_index": metric.step_count,
                        }
                    )
                if task.done():
                    metric.finished_at = time.perf_counter()

        task._step = instrumented_step  # type: ignore[attr-defined]
        return task
