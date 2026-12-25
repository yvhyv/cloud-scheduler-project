from collections import deque, defaultdict
import csv
from dataclasses import dataclass
from pathlib import Path

@dataclass
class Task:
    task_id: str
    duration_ms: int
    dependencies: list[str]

def load_tasks_csv(path):
    tasks = []
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            deps = [x.strip() for x in row.get("dependencies", "").split(";") if x.strip()]
            tasks.append(Task(row["task_id"], int(row["duration_ms"]), deps))
    return tasks

def analyze_dag(tasks):
    """Kahn topological sort + critical path. Returns schedule or raises ValueError."""
    by_id = {t.task_id: t for t in tasks}
    if len(by_id) != len(tasks):
        raise ValueError("Duplicate task_id detected.")
    graph = defaultdict(list)
    indegree = {tid: 0 for tid in by_id}
    for task in tasks:
        for dep in task.dependencies:
            if dep not in by_id:
                raise ValueError(f"Task {task.task_id} depends on unknown task {dep}.")
            graph[dep].append(task.task_id)
            indegree[task.task_id] += 1

    queue = deque(tid for tid, deg in indegree.items() if deg == 0)
    order = []
    while queue:
        u = queue.popleft()
        order.append(u)
        for v in graph[u]:
            indegree[v] -= 1
            if indegree[v] == 0:
                queue.append(v)

    if len(order) != len(tasks):
        remaining = {tid for tid, deg in indegree.items() if deg > 0}
        cycle = _find_cycle(graph, remaining)
        raise ValueError("Dependency cycle detected: " + " -> ".join(cycle))

    est = {tid: 0 for tid in by_id}
    predecessor = {tid: None for tid in by_id}
    for u in order:
        for v in graph[u]:
            candidate = est[u] + by_id[u].duration_ms
            if candidate > est[v]:
                est[v] = candidate
                predecessor[v] = u

    finish = {tid: est[tid] + by_id[tid].duration_ms for tid in by_id}
    end_task = max(by_id, key=lambda tid: finish[tid]) if by_id else None
    makespan = finish[end_task] if end_task else 0
    critical_path = []
    cur = end_task
    while cur is not None:
        critical_path.append(cur)
        cur = predecessor[cur]
    critical_path.reverse()

    return {
        "order": order,
        "earliest_start": est,
        "earliest_finish": finish,
        "makespan_ms": makespan,
        "critical_path": critical_path,
    }

def _find_cycle(graph, nodes):
    """Return one cycle path for a readable diagnostic."""
    WHITE, GRAY, BLACK = 0, 1, 2
    color = {n: WHITE for n in nodes}
    parent = {}
    for start in nodes:
        if color[start] != WHITE:
            continue
        stack = [(start, iter(v for v in graph[start] if v in nodes))]
        color[start] = GRAY
        while stack:
            node, children = stack[-1]
            try:
                nxt = next(children)
            except StopIteration:
                color[node] = BLACK
                stack.pop()
                continue
            if color[nxt] == WHITE:
                parent[nxt] = node
                color[nxt] = GRAY
                stack.append((nxt, iter(v for v in graph[nxt] if v in nodes)))
            elif color[nxt] == GRAY:
                path = [nxt]
                cur = node
                while cur != nxt:
                    path.append(cur)
                    cur = parent[cur]
                path.append(nxt)
                path.reverse()
                return path
    return ["cycle exists; exact path unavailable"]
