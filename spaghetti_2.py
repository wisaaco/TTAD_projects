"""
    El planteamiento de la experimentación...

"""
import csv
from pathlib import Path
import time
import numpy as np

import tqdm
DATA_DIR = Path(__file__).resolve().parent / "data" / "goodreads_etl_pipeline" / "SampleData"

USERS_PATH = DATA_DIR / "user.csv"
REVIEWS_PATH = DATA_DIR / "reviews.csv"
BOOKS_PATH = DATA_DIR / "book.csv"
AUTHORS_PATH = DATA_DIR / "author.csv"


def read_csv_rows(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


if __name__ == "__main__":


    # ------------------------------------------------------------------
    # 0. Cargamos los datos y creamos el diccionario de revisiones por usuario
    # ------------------------------------------------------------------
    users = read_csv_rows(USERS_PATH)
    total = len(users)
    user_reviews = {}
    for i in tqdm.tqdm(range(total)):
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
                # Recorrer TODOS los libros del fichero por cada revisión
                books = read_csv_rows(BOOKS_PATH)
                book_ids = np.array([b["book_id"] for b in books], dtype=object)
                for k in range(len(book_ids)):
                    if book_ids[k] == review["book_id"]:
                        matched_book = books[k]
                        break

                matched_author = None
                # Recorrer TODOS los autores del fichero por cada revisión
                authors = read_csv_rows(AUTHORS_PATH)
                author_ids = np.array([a["author_id"] for a in authors], dtype=object)
                for m in range(len(author_ids)):
                    if author_ids[m] == review["author_id"]:
                        matched_author = authors[m]
                        break

                enriched = {
                    "review": review,
                    "book": matched_book,
                    "author": matched_author,
                }
                user_reviews[user_id].append(enriched)

            ### ALERTA: SIMPLIFIQUEMOS ESTE PRIMER PASO !! 
            if i == 500:
                break
            ### FIN


        except Exception as e:
            print(f"Error al procesar el usuario {i}: {e}")
            continue

    total_users = len(user_reviews)
    total_reviews = sum(len(rs) for rs in user_reviews.values())
    print(f"Usuarios: {total_users}")
    print(f"Revisiones asociadas: {total_reviews}")

    for uid, reviews in user_reviews.items():
        if reviews:
            sample = reviews[0]
            print(f"Ejemplo user_id={uid}")
            print(f"  review_id={sample['review']['review_id']}")
            print(f"  book={sample['book']['title'] if sample['book'] else None}")
            print(f"  author={sample['author']['name'] if sample['author'] else None}")
            break

    # ------------------------------------------------------------------
    # 1. Estructura: matriz de valoraciones usuario x libro
    # ------------------------------------------------------------------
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

    print(f"Matriz de valoraciones: {n_users} usuarios x {n_books} libros")

    # ------------------------------------------------------------------
    # 2. MEDIANTE KMEANS, buscamos recomendaciones para cada cluster
    # ------------------------------------------------------------------
    K = 5
    max_iters = 50
    rng = np.random.default_rng(42)

    # centroides iniciales: K filas al azar de la matriz
    init_idx = rng.choice(n_users, size=min(K, n_users), replace=False)
    centroids = rating_matrix[init_idx].copy()
    labels = np.zeros(n_users, dtype=int)

    for _ in range(max_iters):
        # distancia manual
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

        # centroides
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

    # recomendaciones por cluster: libros con mejor rating medio en el cluster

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
                scored.append((book_id_set[j], sums[j] / counts[j], int(counts[j])))
        scored.sort(key=lambda t: (t[1], t[2]), reverse=True)
        cluster_recommendations[c] = scored[:10]

    print(f"KMeans: K={len(centroids)}, clusters con recomendaciones:")
    for c, recs in cluster_recommendations.items():
        n_in_cluster = int(np.sum(labels == c))
        print(f"  cluster {c} ({n_in_cluster} usuarios) → top libros:")
        for bid, mean_r, n_r in recs[:3]:
            print(f"    book_id={bid} media={mean_r:.2f} (n={n_r})")

    # ------------------------------------------------------------------
    # 3. Posteriomente, si un usuario no ha leido un libro, creamos un
    #    diccionario para las recomendaciones de ese usuario
    # ------------------------------------------------------------------
    user_recommendations = {}

    for i in range(n_users):
        uid = user_ids_with_reviews[i]
        cluster = int(labels[i])
        user_recommendations[uid] = []

        # libros ya leídos por este usuario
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

        # del top del cluster, solo los que no ha leído
        for bid, mean_r, n_r in cluster_recommendations[cluster]:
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
                        "predicted_rating": mean_r,
                        "cluster_support": n_r,
                    }
                )

    n_with_recs = sum(1 for recs in user_recommendations.values() if recs)
    print(f"Recomendaciones por usuario: {n_with_recs}/{n_users}")

    for uid, recs in user_recommendations.items():
        if recs:
            print(f"Ejemplo recomendaciones user_id={uid} (cluster {recs[0]['cluster']}):")
            for r in recs[:3]:
                print(
                    f"  book_id={r['book_id']} "
                    f"predicted={r['predicted_rating']:.2f} "
                    f"support={r['cluster_support']}"
                )
            break
