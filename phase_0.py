"""
Fase 0: cargar datos y construir el diccionario de revisiones por usuario.
"""
import csv
import json
from pathlib import Path

import numpy as np
import tqdm

DATA_DIR = Path(__file__).resolve().parent / "data" / "goodreads_etl_pipeline" / "SampleData"
USERS_PATH = DATA_DIR / "user.csv"
REVIEWS_PATH = DATA_DIR / "reviews.csv"
BOOKS_PATH = DATA_DIR / "book.csv"
AUTHORS_PATH = DATA_DIR / "author.csv"

## ALERTA
MAX_USERS = 100
###

def read_csv_rows(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def run(results_dir: Path) -> Path:
    results_dir = Path(results_dir)
    results_dir.mkdir(parents=True, exist_ok=True)

    users = read_csv_rows(USERS_PATH)
    total = len(users)
    user_reviews = {}

    for i in tqdm.tqdm(range(total), desc="fase 0"):
        try:
            user = users[i]
            user_id = str(int(user["user_id"]))
            user_reviews[user_id] = []

            reviews = read_csv_rows(REVIEWS_PATH)
            review_user_ids = np.array([r["user_id"] for r in reviews], dtype=object)

            for j in range(len(review_user_ids)):
                if review_user_ids[j] != user_id:
                    continue

                review = reviews[j]

                matched_book = None
                books = read_csv_rows(BOOKS_PATH)
                book_ids = np.array([b["book_id"] for b in books], dtype=object)
                for k in range(len(book_ids)):
                    if book_ids[k] == review["book_id"]:
                        matched_book = books[k]
                        break

                matched_author = None
                authors = read_csv_rows(AUTHORS_PATH)
                author_ids = np.array([a["author_id"] for a in authors], dtype=object)
                for m in range(len(author_ids)):
                    if author_ids[m] == review["author_id"]:
                        matched_author = authors[m]
                        break

                user_reviews[user_id].append(
                    {
                        "review": review,
                        "book": matched_book,
                        "author": matched_author,
                    }
                )

            if MAX_USERS is not None and i == MAX_USERS:
                break

        except Exception as e:
            print(f"Error al procesar el usuario {i}: {e}")
            continue

    out_path = results_dir / "user_reviews.json"
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(user_reviews, f, ensure_ascii=False)

    total_users = len(user_reviews)
    total_reviews = sum(len(rs) for rs in user_reviews.values())
    print(f"[fase 0] Usuarios: {total_users}, revisiones: {total_reviews}")
    print(f"[fase 0] Guardado: {out_path}")
    return out_path


if __name__ == "__main__":
    import sys
    from datetime import datetime

    if len(sys.argv) > 1:
        run(Path(sys.argv[1]))
    else:
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        run(Path(__file__).resolve().parent / "results" / ts)
