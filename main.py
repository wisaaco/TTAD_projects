"""
Lanzamiento de la experimentación Goodreads (fases 0–3).

Crea results/<timestamp>/ y ejecuta cada fase en orden. La fase 2 admite
varias configuraciones de KMeans; cada una se guarda en un subdirectorio.
"""
from datetime import datetime
from pathlib import Path

import phase_0
import phase_1
import phase_2
import phase_3

ROOT = Path(__file__).resolve().parent
RESULTS_ROOT = ROOT / "results"

# Parametrizaciones
PHASE_2_CONFIGS = [
    {"k": 3, "max_iters": 30, "top_n": 5, "seed": 42},
    {"k": 3, "max_iters": 30, "top_n": 5, "seed": 43},
    {"k": 3, "max_iters": 30, "top_n": 5, "seed": 44},
    {"k": 5, "max_iters": 50, "top_n": 10, "seed": 42},
    {"k": 8, "max_iters": 80, "top_n": 15, "seed": 7},
]


def run_experiment(
    results_dir: Path | None = None,
    phase_2_configs: list[dict] | None = None,
) -> Path:
    if results_dir is None:
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        results_dir = RESULTS_ROOT / ts

    results_dir = Path(results_dir)
    results_dir.mkdir(parents=True, exist_ok=True)
    configs = phase_2_configs if phase_2_configs is not None else PHASE_2_CONFIGS

    print(f"=== Experimentación → {results_dir} ===")

    print("\n--- Fase 0: diccionario de revisiones por usuario ---")
    phase_0.run(results_dir)

    print("\n--- Fase 1: matriz de valoraciones ---")
    phase_1.run(results_dir)

    for i, cfg in enumerate(configs):
        run_dir = results_dir / f"kmeans_{i}_k{cfg['k']}_seed{cfg['seed']}"
        run_dir.mkdir(parents=True, exist_ok=True)

        for name in (
            "rating_matrix.npy",
            "book_ids.json",
            "user_ids.json",
            "user_reviews.json",
        ):
            src = results_dir / name
            dst = run_dir / name
            if not dst.exists():
                dst.symlink_to(src.resolve())

        print(f"\n--- Fase 2 [{i+1}/{len(configs)}]: KMeans {cfg} ---")
        phase_2.run(run_dir, **cfg)

        print(f"\n--- Fase 3 [{i+1}/{len(configs)}]: recomendaciones por usuario ---")
        phase_3.run(run_dir)

    print(f"\n=== Fin. Resultados en {results_dir} ===")
    return results_dir


if __name__ == "__main__":
    run_experiment()
