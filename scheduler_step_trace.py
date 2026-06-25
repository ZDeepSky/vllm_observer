"""Analyze SchedulerOutput for block-table dual-path risk signals."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from vllm.v1.core.sched.output import SchedulerOutput


def analyze_scheduler_output(scheduler_output: SchedulerOutput) -> dict[str, Any]:
    new_req_ids = [req.req_id for req in scheduler_output.scheduled_new_reqs]
    cached_req_ids = list(scheduler_output.scheduled_cached_reqs.req_ids)
    new_set = set(new_req_ids)
    cached_set = set(cached_req_ids)
    dual_listed = sorted(new_set & cached_set)
    resumed = sorted(scheduler_output.scheduled_cached_reqs.resumed_req_ids)

    return {
        "scheduled_new_req_ids": new_req_ids,
        "scheduled_cached_req_ids": cached_req_ids,
        "scheduler_dual_listed_req_ids": dual_listed,
        "resumed_req_ids": resumed,
        "num_scheduled_tokens": dict(scheduler_output.num_scheduled_tokens),
        "has_dual_listing": bool(dual_listed),
    }
