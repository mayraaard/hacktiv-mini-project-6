import math
from collections import Counter

from src.text_utils import tokenize, cosine_from_counters


def bleu_like(reference: str, candidate: str) -> float:
    ref_tokens = tokenize(reference)
    cand_tokens = tokenize(candidate)

    if not cand_tokens:
        return 0.0

    cand_counter = Counter(cand_tokens)
    ref_counter = Counter(ref_tokens)

    matches = sum(min(cand_counter[token], ref_counter.get(token, 0)) for token in cand_counter)

    precision = matches / len(cand_tokens)

    ref_len = len(ref_tokens)
    cand_len = len(cand_tokens)
    if cand_len >= ref_len:
        bp = 1.0
    else:
        bp = math.exp(1 - ref_len / cand_len) if cand_len > 0 else 0.0

    return bp * precision


def rouge_l(reference: str, candidate: str) -> float:
    ref_tokens = tokenize(reference)
    cand_tokens = tokenize(candidate)

    m = len(ref_tokens)
    n = len(cand_tokens)

    if m == 0 or n == 0:
        return 0.0

    dp = [0.0] * (n + 1)
    for i in range(1, m + 1):
        prev = dp[0]
        dp[0] = 0.0
        for j in range(1, n + 1):
            temp = dp[j]
            if ref_tokens[i - 1] == cand_tokens[j - 1]:
                dp[j] = prev + 1
            else:
                dp[j] = max(dp[j], dp[j - 1])
            prev = temp

    lcs = dp[n]
    recall = lcs / m
    precision = lcs / n

    if recall + precision == 0:
        return 0.0

    return 2 * (recall * precision) / (recall + precision)


def meteor_like(reference: str, candidate: str) -> float:
    ref_tokens = tokenize(reference)
    cand_tokens = tokenize(candidate)

    if not ref_tokens or not cand_tokens:
        return 0.0

    ref_set = set(ref_tokens)
    matches = sum(1 for token in cand_tokens if token in ref_set)

    precision_val = matches / len(cand_tokens)
    recall_val = matches / len(ref_tokens)

    if precision_val + recall_val == 0:
        return 0.0

    f_score = 2 * precision_val * recall_val / (precision_val + recall_val)

    fragment = 1.0 - matches / len(cand_tokens)
    penalty = 0.5 * fragment * fragment

    return max(0.0, f_score * (1 - penalty))


def embedding_similarity_like(reference: str, candidate: str) -> float:
    ref_tokens = tokenize(reference)
    cand_tokens = tokenize(candidate)

    if not ref_tokens or not cand_tokens:
        return 0.0

    ref_counter = Counter(ref_tokens)
    cand_counter = Counter(cand_tokens)

    return cosine_from_counters(ref_counter, cand_counter)