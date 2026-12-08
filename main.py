"""Exact hybrid 0/1 knapsack solver for the make.fun file protocol."""

import bisect
import os


def meet_middle(items, capacity):
    n = len(items)
    cut = n // 2

    def sums(part):
        out = [(0, 0)]
        for weight, value in part:
            out += [(w + weight, v + value) for w, v in out if w + weight <= capacity]
        return out

    left = sums(items[:cut])
    right = sums(items[cut:])
    right.sort()
    best_value = -1
    best_at_weight = []
    max_value = -1
    for weight, value in right:
        if value > max_value:
            max_value = value
            best_at_weight.append((weight, value))
    weights = [x[0] for x in best_at_weight]
    for weight, value in left:
        i = bisect.bisect_right(weights, capacity - weight) - 1
        if i >= 0:
            best_value = max(best_value, value + best_at_weight[i][1])
    return best_value


def capacity_dp(items, capacity):
    total_weight = min(capacity, sum(w for w, _ in items))
    dp = [0] * (total_weight + 1)
    for weight, value in items:
        if weight <= total_weight:
            for room in range(total_weight, weight - 1, -1):
                candidate = dp[room - weight] + value
                if candidate > dp[room]:
                    dp[room] = candidate
    return dp[total_weight]


def value_dp(items, capacity):
    total_value = sum(v for _, v in items)
    inf = 10**30
    dp = [inf] * (total_value + 1)
    dp[0] = 0
    reachable = 0
    for weight, value in items:
        for old_value in range(reachable, -1, -1):
            new_value = old_value + value
            new_weight = dp[old_value] + weight
            if new_weight < dp[new_value]:
                dp[new_value] = new_weight
        reachable += value
    for answer in range(total_value, -1, -1):
        if dp[answer] <= capacity:
            return answer
    return 0


def solve_case(items, capacity):
    if capacity == 0:
        return 0
    usable = [(w, v) for w, v in items if w <= capacity and v > 0]
    if not usable:
        return 0
    if sum(w for w, _ in usable) <= capacity:
        return sum(v for _, v in usable)
    n = len(usable)
    total_value = sum(v for _, v in usable)
    cap_work = n * min(capacity, sum(w for w, _ in usable))
    val_work = n * total_value
    if n <= 30:
        return meet_middle(usable, capacity)
    if cap_work <= 2_000_000 and cap_work <= val_work:
        return capacity_dp(usable, capacity)
    if val_work <= 2_000_000:
        return value_dp(usable, capacity)
    # The published bounds guarantee one of the choices above.  This fallback
    # is useful for malformed local experiments, while remaining exact.
    return capacity_dp(usable, capacity)


def main():
    input_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    input_name = next(name for name in os.listdir(input_dir) if name.endswith(".in"))
    with open(os.path.join(input_dir, input_name), "rb") as source:
        tokens = source.read().split()
    at = 0
    cases = int(tokens[at]); at += 1
    answers = []
    for _ in range(cases):
        count = int(tokens[at]); capacity = int(tokens[at + 1]); at += 2
        items = []
        for _ in range(count):
            weight = int(tokens[at]); value = int(tokens[at + 1]); at += 2
            items.append((weight, value))
        answers.append(str(solve_case(items, capacity)))
    os.makedirs(output_dir, exist_ok=True)
    output_name = os.path.splitext(input_name)[0] + ".out"
    with open(os.path.join(output_dir, output_name), "w") as target:
        target.write("\n".join(answers) + "\n")


if __name__ == "__main__":
    main()
