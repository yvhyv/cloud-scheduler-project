import unittest
from cloud_scheduler.dag import Task, analyze_dag
from cloud_scheduler.scheduling import Job, weighted_interval_scheduling, activity_selection, sjf
from cloud_scheduler.subarray import maximum_subarray_divide_conquer, maximum_subarray_kadane

class AlgorithmTests(unittest.TestCase):
    def test_dag_critical_path(self):
        tasks = [Task("A", 3, []), Task("B", 4, ["A"]), Task("C", 2, ["A"]), Task("D", 5, ["B", "C"])]
        r = analyze_dag(tasks)
        self.assertEqual(r["makespan_ms"], 12)
        self.assertEqual(r["critical_path"], ["A", "B", "D"])

    def test_cycle_detected(self):
        with self.assertRaises(ValueError):
            analyze_dag([Task("A", 1, ["B"]), Task("B", 1, ["A"])])

    def test_weighted_intervals(self):
        jobs = [Job("a", 1, 3, 5), Job("b", 2, 5, 10), Job("c", 4, 6, 7)]
        r = weighted_interval_scheduling(jobs)
        self.assertEqual(r["total_revenue"], 12)
        self.assertEqual([j.job_id for j in r["selected"]], ["a", "c"])

    def test_activity_selection(self):
        jobs = [Job("a", 1, 3), Job("b", 2, 4), Job("c", 3, 5)]
        self.assertEqual([j.job_id for j in activity_selection(jobs)], ["a", "c"])

    def test_maximum_subarray(self):
        a = [-2, 1, -3, 4, -1, 2, 1, -5, 4]
        self.assertEqual(maximum_subarray_divide_conquer(a)[2], 6)
        self.assertEqual(maximum_subarray_kadane(a)[2], 6)

if __name__ == "__main__":
    unittest.main()
