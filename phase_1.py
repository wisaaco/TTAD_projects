"""
Fase 1: construir la matriz de valoraciones usuario x libro.
"""
import json
from pathlib import Path

import numpy as np


def run(results_dir: Path) -> Path:
    results_dir = Path(results_dir)

    with open(results_dir / "user_reviews.json", encoding="utf-8") as f:
        user_reviews = json.load(f)

    user_ids_with_reviews = [uid for uid, rs in user_reviews.items() if rs]
    book_id_set = []
    for uid in user_ids_with_reviews:
        for item in user_reviews[uid]:
            bid = item["review"]["book_id"]
            if bid not in book_id_set:
                book_id_set.append(bid)

    n_users = len(user_ids_with_reviews)
    n_books = len(book_id_set)
    rating_matrix = np.zeros((n_users, n_books), dtype=float)

    for i in range(n_users):
        uid = user_ids_with_reviews[i]
        for item in user_reviews[uid]:
            bid = item["review"]["book_id"]
            j = -1
            for b_idx in range(n_books):
                if book_id_set[b_idx] == bid:
                    j = b_idx
                    break
            rating_matrix[i, j] = float(item["review"]["review_rating"])

    np.save(results_dir / "rating_matrix.npy", rating_matrix)
    with open(results_dir / "user_ids.json", "w", encoding="utf-8") as f:
        json.dump(user_ids_with_reviews, f)
    with open(results_dir / "book_ids.json", "w", encoding="utf-8") as f:
        json.dump(book_id_set, f)

    print(f"[fase 1] Matriz: {n_users} usuarios x {n_books} libros")
    print(f"[fase 1] Guardado: {results_dir / 'rating_matrix.npy'}")
    return results_dir / "rating_matrix.npy"


if __name__ == "__main__":
    import sys
    from datetime import datetime

    if len(sys.argv) > 1:
        run(Path(sys.argv[1]))
    else:
        raise SystemExit("Uso: python phase_1.py results/<timestamp>")
