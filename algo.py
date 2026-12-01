import math


def merge_sorted(a, b, key=None):
    result = []
    i = 0
    j = 0

    while i < len(a) and j < len(b):
        val_a = a[i] if key is None else key(a[i])
        val_b = b[j] if key is None else key(b[j])

        if val_a <= val_b:
            result.append(a[i])
            i += 1
        else:
            result.append(b[j])
            j += 1

    result.extend(a[i:])
    result.extend(b[j:])
    return result

def second_highest_fare(fares):
    first = 0
    second = 0

    for fare in fares:
        if fare > first:
            second = first
            first = fare
        elif fare > second:
            second = fare

    return None if second == 0 else second

def duplicate_bookings(bookings):
    counts = {}

    for b in bookings:
        key = (b["passenger_id"], b["trip_id"])
        counts[key] = counts.get(key, 0) + 1

    return sorted(key for key, count in counts.items() if count > 1)

def pairs_for_budget_nested(fares, budget):
    pairs = []
    comparisons = 0
    n = len(fares)

    for i in range(n):
        for j in range(i + 1, n):
            comparisons += 1
            if fares[i] + fares[j] == budget:
                pairs.append((i, j))

    return pairs, comparisons

def pairs_for_budget_hashed(fares, budget):
    seen = {}
    pairs = []
    lookups = 0

    for j in range(len(fares)):
        fare = fares[j]
        needed = budget - fare
        lookups += 1

        if needed in seen:
            for i in seen[needed]:
                pairs.append((i, j))

        if fare not in seen:
            seen[fare] = []
        seen[fare].append(j)

    return sorted(pairs), lookups



def cosine_similarity(a: list[float], b: list[float]) -> float:
    dot = sum(x * y for x, y in zip(a, b))
    norm_a = math.sqrt(sum(x * x for x in a))
    norm_b = math.sqrt(sum(y * y for y in b))
    if norm_a == 0.0 or norm_b == 0.0:
        return 0.0
    return dot / (norm_a * norm_b)
