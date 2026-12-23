"""Binary, note-level retrieval metrics with unique ranked IDs."""


def unique_notes(ranking):
    return list(dict.fromkeys(ranking))


def top_k(ranking, k):
    if type(k) is not int or k < 1:
        raise ValueError("k must be a positive integer")
    return unique_notes(ranking)[:k]


def precision_at_k(ranking, relevant, k):
    return len(set(top_k(ranking, k)) & set(relevant)) / k


def recall_at_k(ranking, relevant, k):
    relevant = set(relevant)
    retrieved = set(top_k(ranking, k))
    return len(retrieved & relevant) / len(relevant) if relevant else 0.0


def reciprocal_rank(ranking, relevant, k=10):
    relevant = set(relevant)
    return next((1 / rank for rank, note in enumerate(top_k(ranking, k), 1)
                 if note in relevant), 0.0)


def mrr_at_k(rankings, relevant_sets, k=10):
    pairs = list(zip(rankings, relevant_sets, strict=True))
    return sum(reciprocal_rank(ranking, relevant, k) for ranking, relevant in pairs) / len(pairs) if pairs else 0.0
