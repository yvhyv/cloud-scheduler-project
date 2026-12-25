import argparse
from .dag import load_tasks_csv, analyze_dag
from .scheduling import (load_bookings_csv, weighted_interval_scheduling,
                         activity_selection, Job, sjf, fcfs, ljf)
from .subarray import load_cpu_deltas_csv, maximum_subarray_divide_conquer, maximum_subarray_kadane
from .generators import generate_dag, generate_bookings, generate_batch_jobs
from .benchmark import run_benchmark, save_benchmark

def main():
    parser = argparse.ArgumentParser(description="Cloud Data Center Task Scheduler & Resource Optimizer")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("dag", help="Analyze workflow DAG")
    p.add_argument("--csv", default="data/dag_tasks.csv")
    p.add_argument("--generate", type=int, metavar="N", help="Generate and analyze a random DAG")
    p.add_argument("--inject-cycle", action="store_true")

    p = sub.add_parser("greedy", help="Compare SJF, FCFS and LJF")
    p.add_argument("--jobs", type=int, default=20)

    p = sub.add_parser("activity", help="Unweighted activity selection")
    p.add_argument("--csv", default="data/bookings.csv")

    p = sub.add_parser("revenue", help="Optimal weighted interval scheduling")
    p.add_argument("--csv", default="data/bookings.csv")

    p = sub.add_parser("burst", help="Maximum CPU load surge")
    p.add_argument("--csv", default="data/cpu_deltas.csv")

    p = sub.add_parser("benchmark", help="Benchmark D&C vs Kadane")
    p.add_argument("--sizes", default="1000,5000,10000,50000,100000,500000")
    p.add_argument("--csv-out", default="benchmark_results.csv")
    p.add_argument("--plot-out", default="benchmark.png")

    p = sub.add_parser("all", help="Run all modules on sample data")

    args = parser.parse_args()

    if args.command == "dag":
        tasks = generate_dag(args.generate, inject_cycle=args.inject_cycle) if args.generate else load_tasks_csv(args.csv)
        try:
            result = analyze_dag(tasks)
            print("Topological order:", " -> ".join(result["order"]))
            print("Makespan:", result["makespan_ms"], "ms")
            print("Critical path:", " -> ".join(result["critical_path"]))
            print("Earliest start:", result["earliest_start"])
        except ValueError as e:
            print("ERROR:", e)
            raise SystemExit(2)

    elif args.command == "greedy":
        jobs = generate_batch_jobs(args.jobs)
        for name, result in (("FCFS", fcfs(jobs)), ("SJF", sjf(jobs)), ("LJF", ljf(jobs))):
            print(f"{name}: average waiting time = {result['average_waiting_time']:.2f}")
            print("  order:", " -> ".join(result["order"]))

    elif args.command == "activity":
        chosen = activity_selection(load_bookings_csv(args.csv))
        print("Accepted bookings:", [j.job_id for j in chosen])
        print("Count:", len(chosen))

    elif args.command == "revenue":
        result = weighted_interval_scheduling(load_bookings_csv(args.csv))
        print("Selected bookings:")
        for job in result["selected"]:
            print(f"  {job.job_id}: [{job.start_time}, {job.end_time}] revenue=${job.revenue_usd:.2f}")
        print(f"Maximum revenue: ${result['total_revenue']:.2f}")

    elif args.command == "burst":
        values = load_cpu_deltas_csv(args.csv)
        print("Divide & Conquer:", maximum_subarray_divide_conquer(values))
        print("Kadane:", maximum_subarray_kadane(values))

    elif args.command == "benchmark":
        sizes = tuple(int(x) for x in args.sizes.split(","))
        rows = run_benchmark(sizes)
        save_benchmark(rows, args.csv_out, args.plot_out)

    elif args.command == "all":
        print("\\n=== DAG ===")
        print(analyze_dag(load_tasks_csv("data/dag_tasks.csv")))
        bookings = load_bookings_csv("data/bookings.csv")
        print("\\n=== ACTIVITY SELECTION ===")
        print([j.job_id for j in activity_selection(bookings)])
        print("\\n=== WEIGHTED INTERVAL SCHEDULING ===")
        result = weighted_interval_scheduling(bookings)
        print([j.job_id for j in result["selected"]], "revenue =", result["total_revenue"])
        print("\\n=== BATCH JOBS ===")
        jobs = generate_batch_jobs(12)
        print("FCFS:", fcfs(jobs)["average_waiting_time"])
        print("SJF:", sjf(jobs)["average_waiting_time"])
        print("LJF:", ljf(jobs)["average_waiting_time"])
        print("\\n=== CPU BURST ===")
        values = load_cpu_deltas_csv("data/cpu_deltas.csv")
        print("D&C:", maximum_subarray_divide_conquer(values))
        print("Kadane:", maximum_subarray_kadane(values))

if __name__ == "__main__":
    main()
