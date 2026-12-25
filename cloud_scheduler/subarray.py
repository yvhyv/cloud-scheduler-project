def maximum_subarray_divide_conquer(values):
    """Return (start_index, end_index, sum), inclusive indices. O(n log n)."""
    if not values:
        return None

    def solve(lo, hi):
        if lo == hi:
            return lo, hi, values[lo]
        mid = (lo + hi) // 2
        left = solve(lo, mid)
        right = solve(mid + 1, hi)

        total, best_left_sum, best_left_idx = 0, float("-inf"), mid
        for i in range(mid, lo - 1, -1):
            total += values[i]
            if total > best_left_sum:
                best_left_sum, best_left_idx = total, i

        total, best_right_sum, best_right_idx = 0, float("-inf"), mid + 1
        for i in range(mid + 1, hi + 1):
            total += values[i]
            if total > best_right_sum:
                best_right_sum, best_right_idx = total, i

        crossing = (best_left_idx, best_right_idx, best_left_sum + best_right_sum)
        return max((left, right, crossing), key=lambda x: x[2])

    return solve(0, len(values) - 1)

def maximum_subarray_kadane(values):
    """Return (start_index, end_index, sum), inclusive indices. O(n)."""
    if not values:
        return None
    best_sum = current_sum = values[0]
    best_start = best_end = current_start = 0
    for i in range(1, len(values)):
        if values[i] > current_sum + values[i]:
            current_sum = values[i]
            current_start = i
        else:
            current_sum += values[i]
        if current_sum > best_sum:
            best_sum = current_sum
            best_start, best_end = current_start, i
    return best_start, best_end, best_sum

def load_cpu_deltas_csv(path):
    import csv
    with open(path, newline="", encoding="utf-8") as f:
        return [int(row["delta"]) for row in csv.DictReader(f)]
