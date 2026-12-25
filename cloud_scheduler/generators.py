import random
from .dag import Task
from .scheduling import Job

def generate_dag(n=20, edge_probability=0.12, seed=42, inject_cycle=False):
    rng = random.Random(seed)
    tasks = [Task(f"T{i}", rng.randint(5, 50), []) for i in range(n)]
    for u in range(n):
        for v in range(u + 1, n):
            if rng.random() < edge_probability:
                tasks[v].dependencies.append(tasks[u].task_id)
    if inject_cycle and n >= 2:
        tasks[0].dependencies.append(tasks[-1].task_id)
    return tasks

def generate_bookings(n=100, seed=42):
    rng = random.Random(seed)
    jobs = []
    for i in range(n):
        start = rng.randint(0, max(10, n))
        duration = rng.randint(1, 20)
        jobs.append(Job(f"B{i}", start, start + duration, round(rng.uniform(10, 500), 2)))
    return jobs

def generate_batch_jobs(n=20, seed=42):
    rng = random.Random(seed)
    return [Job(f"J{i}", 0, 0, 0, rng.randint(1, 100)) for i in range(n)]
