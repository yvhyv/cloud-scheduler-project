from dataclasses import dataclass
import csv
from bisect import bisect_right

@dataclass
class Job:
    job_id: str
    start_time: int
    end_time: int
    revenue_usd: float = 0.0
    duration: int = 0

def load_bookings_csv(path):
    jobs = []
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            start, end = int(row["start_time"]), int(row["end_time"])
            if end < start:
                raise ValueError(f"Booking {row['job_id']} ends before it starts.")
            jobs.append(Job(row["job_id"], start, end, float(row["revenue_usd"])))
    return jobs

def sjf(jobs):
    """Non-preemptive SJF for jobs available at time zero; returns execution order and mean wait."""
    ordered = sorted(jobs, key=lambda j: (j.duration, j.job_id))
    clock, waits = 0, []
    for job in ordered:
        waits.append(clock)
        clock += job.duration
    return {"order": [j.job_id for j in ordered],
            "waiting_times": dict(zip([j.job_id for j in ordered], waits)),
            "average_waiting_time": sum(waits) / len(waits) if waits else 0.0}

def fcfs(jobs):
    ordered = list(jobs)
    clock, waits = 0, []
    for job in ordered:
        waits.append(clock)
        clock += job.duration
    return {"order": [j.job_id for j in ordered],
            "average_waiting_time": sum(waits) / len(waits) if waits else 0.0}

def ljf(jobs):
    ordered = sorted(jobs, key=lambda j: (-j.duration, j.job_id))
    clock, waits = 0, []
    for job in ordered:
        waits.append(clock)
        clock += job.duration
    return {"order": [j.job_id for j in ordered],
            "average_waiting_time": sum(waits) / len(waits) if waits else 0.0}

def activity_selection(jobs):
    """Maximum number of mutually compatible intervals (touching endpoints are compatible)."""
    ordered = sorted(jobs, key=lambda j: (j.end_time, j.start_time))
    selected, last_end = [], float("-inf")
    for job in ordered:
        if job.start_time >= last_end:
            selected.append(job)
            last_end = job.end_time
    return selected

def weighted_interval_scheduling(jobs):
    """Optimal revenue subset. O(n log n) sorting + binary searches + DP."""
    ordered = sorted(jobs, key=lambda j: (j.end_time, j.start_time))
    ends = [j.end_time for j in ordered]
    # p[i] is number of compatible jobs among ordered[0:i], i.e. DP index.
    p = [bisect_right(ends, job.start_time, 0, i) for i, job in enumerate(ordered)]
    n = len(ordered)
    dp = [0.0] * (n + 1)
    for i in range(1, n + 1):
        job = ordered[i - 1]
        include = job.revenue_usd + dp[p[i - 1]]
        exclude = dp[i - 1]
        dp[i] = max(include, exclude)

    chosen = []
    i = n
    while i > 0:
        job = ordered[i - 1]
        include = job.revenue_usd + dp[p[i - 1]]
        if include > dp[i - 1]:
            chosen.append(job)
            i = p[i - 1]
        else:
            i -= 1
    chosen.reverse()
    return {"selected": chosen, "total_revenue": dp[n], "dp": dp, "p": p}
