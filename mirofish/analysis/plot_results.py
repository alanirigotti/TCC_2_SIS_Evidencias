"""Plot observed intentions and explicit denominators from saved interviews."""
import argparse
from collections import Counter
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault("MPLCONFIGDIR", str(ROOT / ".cache/matplotlib"))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


def plot_results(run_dir):
    run_dir = Path(run_dir)
    rows = json.loads((run_dir / "normalized/piloto_resultados.json").read_text(encoding="utf-8"))
    if not rows:
        raise ValueError("Sem entrevistas disponíveis para gerar gráficos.")
    fig, axes = plt.subplots(1, 2, figsize=(11, 5), layout="constrained")
    decisions = ["prosseguir", "interromper", "buscar_informacoes", "indeciso"]
    colors = ["#397364", "#ad4148", "#4c739c", "#a57a2b"]
    scenarios = ["S01", "S02", "S03"]
    baseline = [0] * 3
    for decision, color in zip(decisions, colors):
        counts = [sum(row["scenario_id"] == scenario and row["decision"] == decision for row in rows) for scenario in scenarios]
        axes[0].bar(scenarios, counts, bottom=baseline, label=decision.replace("_", " "), color=color)
        baseline = [total + count for total, count in zip(baseline, counts)]
    axes[0].set(title="Intenção declarada por cenário", ylabel="Respostas válidas", ylim=(0, 3.5), yticks=range(4))
    axes[0].legend(loc="upper left", bbox_to_anchor=(0, -0.12), frameon=False, ncol=2)
    personas = ["P01", "P02", "P03"]
    help_counts = [sum(row["persona_id"] == persona and row["asks_for_help"] is True for row in rows) for persona in personas]
    denominators = [sum(row["persona_id"] == persona and row["asks_for_help"] is not None for row in rows) for persona in personas]
    bars = axes[1].bar(personas, help_counts, color="#4c739c")
    axes[1].bar_label(bars, labels=[f"{count}/{denominator}" for count, denominator in zip(help_counts, denominators)], padding=5)
    axes[1].set(title="Intenção de pedir ajuda", ylabel="Respostas afirmativas / disponíveis", ylim=(0, 3.5), yticks=range(4))
    for axis in axes:
        axis.spines[["top", "right"]].set_visible(False)
    fig.suptitle(f"Piloto MiroFish • {len(rows)} entrevistas de agentes sintéticos", fontsize=15)
    fig.savefig(run_dir / "normalized/piloto_intencoes.png", dpi=180)
    plt.close(fig)
    print(run_dir / "normalized/piloto_intencoes.png")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--run-dir", type=Path, required=True)
    plot_results(parser.parse_args().run_dir)
