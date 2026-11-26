"""
Fase 2: KMeans (solo numpy) y recomendaciones por cluster.
"""
import json
from pathlib import Path

import numpy as np


def run(
    results_dir: Path,
    k: int = 5,
    max_iters: int = 50,
    top_n: int = 10,
    seed: int = 42,
) -> Path:
    results_dir = Path(results_dir)

    rating_matrix = np.load(results_dir / "rating_matrix.npy")
    with open(results_dir / "book_ids.json", encoding="utf-8") as f:
        book_id_set = json.load(f)

    n_users, n_books = rating_matrix.shape
    rng = np.random.default_rng(seed)

    init_idx = rng.choice(n_users, size=min(k, n_users), replace=False)
    centroids = rating_matrix[init_idx].copy()
    labels = np.zeros(n_users, dtype=int)

    for _ in range(max_iters):
        for i in range(n_users):
            best_c = 0
            best_dist = None
            for c in range(len(centroids)):
                acc = 0.0
                for d in range(n_books):
                    diff = rating_matrix[i, d] - centroids[c, d]
                    acc += diff * diff
                dist = np.sqrt(acc)
                if best_dist is None or dist < best_dist:
                    best_dist = dist
                    best_c = c
            labels[i] = best_c

        new_centroids = np.zeros_like(centroids)
        for c in range(len(centroids)):
            count = 0
            for i in range(n_users):
                if labels[i] == c:
                    new_centroids[c] += rating_matrix[i]
                    count += 1
            if count > 0:
                new_centroids[c] /= count
            else:
                new_centroids[c] = centroids[c]

        if np.allclose(centroids, new_centroids):
            break
        centroids = new_centroids

    cluster_recommendations = {}
    for c in range(len(centroids)):
        sums = np.zeros(n_books, dtype=float)
        counts = np.zeros(n_books, dtype=float)
        for i in range(n_users):
            if labels[i] != c:
                continue
            for j in range(n_books):
                if rating_matrix[i, j] > 0:
                    sums[j] += rating_matrix[i, j]
                    counts[j] += 1.0

        scored = []
        for j in range(n_books):
            if counts[j] > 0:
                scored.append(
                    {
                        "book_id": book_id_set[j],
                        "mean_rating": float(sums[j] / counts[j]),
                        "support": int(counts[j]),
                    }
                )
        scored.sort(key=lambda t: (t["mean_rating"], t["support"]), reverse=True)
        cluster_recommendations[str(c)] = scored[:top_n]

    config = {"k": k, "max_iters": max_iters, "top_n": top_n, "seed": seed}
    with open(results_dir / "phase_2_config.json", "w", encoding="utf-8") as f:
        json.dump(config, f, indent=2)

    np.save(results_dir / "labels.npy", labels)
    np.save(results_dir / "centroids.npy", centroids)
    out_path = results_dir / "cluster_recommendations.json"
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(cluster_recommendations, f, ensure_ascii=False, indent=2)

    print(f"[fase 2] KMeans config={config}")
    for c, recs in cluster_recommendations.items():
        n_in_cluster = int(np.sum(labels == int(c)))
        print(f"  cluster {c} ({n_in_cluster} usuarios) → top:")
        for r in recs[:3]:
            print(
                f"    book_id={r['book_id']} "
                f"media={r['mean_rating']:.2f} (n={r['support']})"
            )
    print(f"[fase 2] Guardado: {out_path}")
    return out_path


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Fase 2: KMeans")
    parser.add_argument("results_dir", type=Path)
    parser.add_argument("--k", type=int, default=5)
    parser.add_argument("--max-iters", type=int, default=50)
    parser.add_argument("--top-n", type=int, default=10)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    run(
        args.results_dir,
        k=args.k,
        max_iters=args.max_iters,
        top_n=args.top_n,
        seed=args.seed,
    )
