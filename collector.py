"""Collect scheduler stats from a vLLM scheduler instance."""


def collect(scheduler) -> dict:
    return {
        "num_waiting": len(scheduler.waiting),
        "num_running": len(scheduler.running),
    }
