"""Shared helpers for chapter 03: Persian name benchmark (ArmanPersoNER), Abt-Buy loading, evaluation."""
from __future__ import annotations

import re
import sys
from dataclasses import dataclass

import numpy as np
import pandas as pd

from ch02_common import SEED, ZWNJ, normalize_fa, to_arabic_keyboard  # Persian normalization from chapter 02
from common import dataset_dir, dataset_file

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


def pair_metrics(pred: set[tuple], truth: set[tuple]) -> tuple[float, float, float]:
    """Pairwise precision, recall, F1 of a set of predicted pairs against the true pairs."""
    tp = len(pred & truth)
    p = tp / len(pred) if pred else 0.0
    r = tp / len(truth) if truth else 0.0
    f = 2 * p * r / (p + r) if p + r else 0.0
    return p, r, f


# ====================================================================== Persian benchmark
def load_arman_names() -> list[tuple[str, str]]:
    """Unique entity names (type, name) from all ArmanPersoNER folds.

    The corpus is IOB-tagged: one `token TAG` pair per line, a blank line between sentences.
    We glue every B-x I-x ... run into one name. Names that differ only in Arabic/Persian letter
    variants are ONE entity, so we deduplicate on the normalized form (this keeps the truth exact).
    """
    root = dataset_dir("arman-ner")
    spans: list[tuple[str, str]] = []
    for path in sorted(root.glob("*_fold*.txt")):
        kind, tokens = None, []
        for line in path.read_text(encoding="utf-8").split("\n") + [""]:
            line = line.strip()
            tag = line.rsplit(" ", 1)[-1] if " " in line else "O"
            token = line.rsplit(" ", 1)[0] if " " in line else ""
            starts = tag.startswith("B-")
            continues = tag.startswith("I-") and kind == tag[2:]
            if kind and not continues:  # the run that was open ends here
                spans.append((kind, " ".join(tokens)))
                kind, tokens = None, []
            if starts:
                kind, tokens = tag[2:], [token]
            elif continues:
                tokens.append(token)
    seen: dict[str, tuple[str, str]] = {}
    for kind, name in spans:
        norm = normalize_fa(name)
        if len(norm) < 4 or any(ch in name for ch in "()"):
            continue
        seen.setdefault(norm, (kind, name))
    return sorted(seen.values(), key=lambda kv: normalize_fa(kv[1]))


_DIGIT_STYLES = {
    "ascii": "0123456789",
    "arabic_indic": "".join(chr(0x0660 + i) for i in range(10)),
    "persian": "".join(chr(0x06F0 + i) for i in range(10)),
}
_ANY_DIGIT = re.compile("[0-9" + chr(0x06F0) + "-" + chr(0x06F9) + chr(0x0660) + "-" + chr(0x0669) + "]")


def make_variant(name: str, kind: str, rng: np.random.Generator) -> tuple[str, list[str]]:
    """Write `name` the way a careless user or another system might. Returns (variant, ops applied)."""
    for _ in range(20):
        s, ops = name, []
        if rng.random() < 0.4 and ("ی" in s or "ک" in s):
            s, ops = to_arabic_keyboard(s), ops + ["arabic_keys"]
        if ZWNJ in s and rng.random() < 0.5:
            s, ops = s.replace(ZWNJ, "" if rng.random() < 0.5 else " "), ops + ["zwnj"]
        if _ANY_DIGIT.search(s) and rng.random() < 0.7:
            style = rng.choice(list(_DIGIT_STYLES))
            table = {ord(c): _DIGIT_STYLES[style][int(normalize_fa(c))] for c in s if _ANY_DIGIT.match(c)}
            s, ops = s.translate(table), ops + ["digits"]
        words = s.split(" ")
        if len(words) >= 2 and rng.random() < 0.25:
            i = int(rng.integers(0, len(words) - 1))
            words[i], words[i + 1] = words[i + 1], words[i]
            s, ops = " ".join(words), ops + ["reorder"]
        words = s.split(" ")
        if len(words) >= 3 and rng.random() < 0.25:
            del words[int(rng.integers(1, len(words)))]
            s, ops = " ".join(words), ops + ["drop_word"]
        if kind == "org" and rng.random() < 0.15 and not normalize_fa(s).startswith("شرکت"):
            s, ops = "شرکت " + s, ops + ["add_prefix"]
        if rng.random() < 0.35:
            words = s.split(" ")
            long_words = [i for i, w in enumerate(words) if len(w) >= 4]
            if long_words:
                i = int(rng.choice(long_words))
                w, j = words[i], int(rng.integers(1, len(words[i]) - 1))
                words[i] = w[:j] + w[j + 1:] if rng.random() < 0.5 else w[:j] + w[j + 1] + w[j] + w[j + 2:]
                s, ops = " ".join(words), ops + ["typo"]
        if ops and s != name:
            return s, ops
    return name, ["none"]


@dataclass
class Split:
    """One half of the benchmark: a master list, queries (noisy spellings) and the exact truth."""
    master: pd.DataFrame   # columns: id, kind, name  (the clean list we link to)
    queries: pd.DataFrame  # columns: qid, text, ops, entity (master id, or -1 = not in the master list)
    truth: set[tuple[int, int]]  # (qid, master id) for the queries that do belong to the master list


def build_benchmark(n_per_split: int = 1200, n_master: int = 1000, variants_per_entity: int = 2,
                    seed: int = SEED) -> tuple[Split, Split]:
    """Shuffle the entities, cut them into dev/test halves BY ENTITY, and write noisy variants.

    In each half, `n_master` entities form the master list (2 variants each) and the remaining
    `n_per_split - n_master` entities are 'unknown' (1 variant each): they must NOT be linked.
    """
    names = load_arman_names()
    rng = np.random.default_rng(seed)
    order = rng.permutation(len(names))[: 2 * n_per_split]
    halves = []
    for h in range(2):
        chosen = [names[i] for i in order[h * n_per_split:(h + 1) * n_per_split]]
        master = pd.DataFrame({"id": range(n_master), "kind": [c[0] for c in chosen[:n_master]],
                               "name": [c[1] for c in chosen[:n_master]]})
        rows = []
        for i, (kind, name) in enumerate(chosen):
            n_var = variants_per_entity if i < n_master else 1
            for _ in range(n_var):
                text, ops = make_variant(name, kind, rng)
                rows.append({"text": text, "ops": ops, "entity": i if i < n_master else -1})
        queries = pd.DataFrame(rows).sample(frac=1.0, random_state=seed + h).reset_index(drop=True)
        queries.insert(0, "qid", range(len(queries)))
        truth = {(int(q), int(e)) for q, e in zip(queries.qid, queries.entity) if e >= 0}
        halves.append(Split(master, queries, truth))
    return halves[0], halves[1]


# ====================================================================== Abt-Buy (English products)
def load_abt_buy() -> tuple[pd.DataFrame, pd.DataFrame, set[tuple[int, int]]]:
    """Return (abt, buy, truth) where truth is a set of (abt_id, buy_id) true matches."""
    abt = pd.read_csv(dataset_file("abt-buy", "Abt.csv"), encoding="latin-1")
    buy = pd.read_csv(dataset_file("abt-buy", "Buy.csv"), encoding="latin-1")
    mapping = pd.read_csv(dataset_file("abt-buy", "abt_buy_perfectMapping.csv"))
    truth = set(zip(mapping.idAbt, mapping.idBuy))
    return abt, buy, truth


_NON_ALNUM = re.compile(r"[^a-z0-9]+")
_CODE = re.compile(r"^(?=.*\d)(?=.*[a-z])[a-z0-9]{4,}$")  # >=4 chars, letters AND digits


def normalize_name(s: str) -> str:
    """Lowercase, replace punctuation by single spaces."""
    return _NON_ALNUM.sub(" ", str(s).lower()).strip()


def model_codes(s: str) -> set[str]:
    """Tokens that look like model numbers (mixed letters+digits), e.g. 'pslx350h'."""
    # also glue 'ln-52a650' style codes: remove dashes inside tokens before splitting
    tokens = re.sub(r"(?<=[a-z0-9])-(?=[a-z0-9])", "", str(s).lower())
    return {t for t in _NON_ALNUM.split(tokens) if _CODE.match(t)}


def _pairs_in_clusters(labels) -> int:
    counts = pd.Series(labels).value_counts().to_numpy()
    return int((counts * (counts - 1) // 2).sum())


def cluster_pair_metrics(pred_label, true_label) -> tuple[float, float, float]:
    """Pairwise precision/recall/F1 of a clustering: count record pairs that share a cluster."""
    both = pd.Series(list(zip(pred_label, true_label)))
    tp = _pairs_in_clusters(both)
    pred_pairs, true_pairs = _pairs_in_clusters(pred_label), _pairs_in_clusters(true_label)
    p = tp / pred_pairs if pred_pairs else 0.0  # all singletons: no predicted pair at all
    r = tp / true_pairs if true_pairs else 0.0
    return p, r, (2 * p * r / (p + r) if p + r else 0.0)
