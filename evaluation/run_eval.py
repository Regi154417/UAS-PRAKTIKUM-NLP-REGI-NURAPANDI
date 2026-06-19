import json
from langsmith import Client
from langsmith.evaluation import evaluate
from graph.build_graph import build_graph

client = Client()
DATASET_NAME = "fake-news-detector-id-eval"


def create_dataset_if_not_exists():
    """
    Membuat dataset di LangSmith dari file dataset_id.json.
    Jika dataset sudah ada, fungsi ini dilewati agar tidak duplikat.
    """
    # Cek apakah dataset sudah ada
    existing_datasets = list(client.list_datasets(dataset_name=DATASET_NAME))
    if existing_datasets:
        print(f"Dataset '{DATASET_NAME}' sudah ada, melewati pembuatan.")
        return existing_datasets[0]

    with open("evaluation/dataset_id.json", encoding="utf-8") as f:
        examples = json.load(f)

    dataset = client.create_dataset(
        dataset_name=DATASET_NAME,
        description=(
            "Dataset evaluasi klaim berbahasa Indonesia untuk "
            "Fake News Detector — mencakup kasus FALSE, TRUE, "
            "MISLEADING, dan UNVERIFIED."
        ),
    )

    for example in examples:
        client.create_example(
            inputs=example["input"],
            outputs=example["expected_output"],
            dataset_id=dataset.id,
        )

    print(
        f"Dataset '{DATASET_NAME}' berhasil dibuat "
        f"dengan {len(examples)} contoh."
    )
    return dataset


def target_function(inputs: dict) -> dict:
    """
    Fungsi yang akan dievaluasi: menjalankan graph lalu
    mengembalikan verdict akhir sebagai output.
    """
    graph = build_graph()
    result = graph.invoke({"article_text": inputs["article_text"]})
    overall_verdict = result["final_verdict"].get("overall_verdict", "UNVERIFIED")
    return {"overall_verdict": overall_verdict}


def correctness_evaluator(run, example) -> dict:
    """
    Evaluator sederhana: cocok atau tidak dengan label yang diharapkan.
    Mengembalikan skor 1 jika verdict sama, 0 jika berbeda.
    """
    # Akses outputs dari run dan example
    predicted = (run.outputs or {}).get("overall_verdict", "")
    expected = (example.outputs or {}).get("overall_verdict", "")

    is_correct = predicted == expected
    return {
        "key": "verdict_match",
        "score": int(is_correct),
        "comment": (
            f"Prediksi: {predicted} | Diharapkan: {expected} | "
            f"{'✓ Benar' if is_correct else '✗ Salah'}"
        ),
    }


if __name__ == "__main__":
    create_dataset_if_not_exists()

    results = evaluate(
        target_function,
        data=DATASET_NAME,
        evaluators=[correctness_evaluator],
        experiment_prefix="fake-news-detector-id",
    )

    print("\n===== Hasil Evaluasi =====")
    print(f"Experiment selesai. Lihat hasil lengkap di LangSmith dashboard.")