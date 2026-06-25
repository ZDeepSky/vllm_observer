"""Collect scheduler stats from a vLLM scheduler instance."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from vllm.v1.core.sched.output import SchedulerOutput


def collect(scheduler) -> dict[str, Any]:
    return {
        "num_waiting": len(scheduler.waiting),
        "num_running": len(scheduler.running),
        "running_req_ids": [req.request_id for req in scheduler.running],
    }


def collect_scheduler_output(scheduler_output: SchedulerOutput) -> dict[str, Any]:
    from vllm_scheduler_observer.scheduler_step_trace import analyze_scheduler_output

    return analyze_scheduler_output(scheduler_output)
