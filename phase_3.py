"""
Fase 3: diccionario de recomendaciones por usuario (libros no leídos del cluster).
"""
import json
from pathlib import Path

import numpy as np


def run(results_dir: Path) -> Path:
    results_dir = Path(results_dir)

    with open(results_dir / "user_reviews.json", encoding="utf-8") as f:
        user_reviews = json.load(f)
    with open(results_dir / "user_ids.json", encoding="utf-8") as f:
        user_ids_with_reviews = json.load(f)
    with open(results_dir / "cluster_recommendations.json", encoding="utf-8") as f:
        cluster_recommendations = json.load(f)

    labels = np.load(results_dir / "labels.npy")
    n_users = len(user_ids_with_reviews)
    user_recommendations = {}

    for i in range(n_users):
        uid = user_ids_with_reviews[i]
        cluster = int(labels[i])
        user_recommendations[uid] = []

        read_books = []
        for item in user_reviews[uid]:
            bid = item["review"]["book_id"]
            already = False
            for rb in read_books:
                if rb == bid:
                    already = True
                    break
            if not already:
                read_books.append(bid)

        for rec in cluster_recommendations[str(cluster)]:
            bid = rec["book_id"]
            has_read = False
            for rb in read_books:
                if rb == bid:
                    has_read = True
                    break
            if not has_read:
                user_recommendations[uid].append(
                    {
                        "book_id": bid,
                        "cluster": cluster,
                        "predicted_rating": rec["mean_rating"],
                        "cluster_support": rec["support"],
                    }
                )

    out_path = results_dir / "user_recommendations.json"
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(user_recommendations, f, ensure_ascii=False, indent=2)

    n_with_recs = sum(1 for recs in user_recommendations.values() if recs)
    print(f"[fase 3] Usuarios con recomendaciones: {n_with_recs}/{n_users}")
    for uid, recs in user_recommendations.items():
        if recs:
            print(f"  ejemplo user_id={uid} (cluster {recs[0]['cluster']}):")
            for r in recs[:3]:
                print(
                    f"    book_id={r['book_id']} "
                    f"predicted={r['predicted_rating']:.2f} "
                    f"support={r['cluster_support']}"
                )
            break
    print(f"[fase 3] Guardado: {out_path}")
    return out_path


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1:
        run(Path(sys.argv[1]))
    else:
        raise SystemExit("Uso: python phase_3.py results/<timestamp>")
