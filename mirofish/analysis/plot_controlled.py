"""Six descriptive figures from saved controlled observations."""
from collections import Counter
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault("MPLCONFIGDIR", str(ROOT / ".cache/matplotlib"))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

DECISIONS = ["prosseguir", "interromper", "buscar_informacoes", "solicitar_ajuda", "indeciso", "nao_classificavel"]
LABELS = ["Prosseguir", "Interromper", "Buscar\ninformações", "Solicitar\najuda", "Indeciso", "Não\nclassificável"]
COLORS = ["#397565", "#a7454b", "#4975a0", "#b38335", "#766599", "#888888"]


def make_figures():
    rows = json.loads((ROOT / "results/segunda_etapa_resultados.json").read_text(encoding="utf-8"))
    metrics = json.loads((ROOT / "results/segunda_etapa_indicadores.json").read_text(encoding="utf-8"))
    if not rows:
        print("Sem observações disponíveis para gráficos.")
        return
    output = ROOT / "results/segunda_etapa/graficos"
    output.mkdir(parents=True, exist_ok=True)

    def save(fig, filename):
        fig.savefig(output / filename, dpi=180)
        plt.close(fig)

    fig, ax = plt.subplots(figsize=(11, 5), layout="constrained")
    positions = np.arange(len(DECISIONS))
    for offset, condition, title, color in ((-0.2, "sem_alerta", "Sem alerta", "#9baaba"), (0.2, "com_alerta", "Com alerta", "#365f85")):
        group = [row for row in rows if row["condition"] == condition]
        counts = Counter(row["decision"] for row in group)
        bars = ax.bar(positions + offset, [counts[key] for key in DECISIONS], width=0.38, color=color, label=f"{title} · n={len(group)}")
        ax.bar_label(bars, padding=3)
    ax.set(xticks=positions, xticklabels=LABELS, ylabel="Observações", title="Decisões declaradas por condição")
    ax.legend(frameon=False)
    save(fig, "01_decisoes_condicoes.png")

    fig, axes = plt.subplots(1, 3, figsize=(12, 5), layout="constrained", sharey=True)
    for axis, scenario in zip(axes, ("S01", "S02", "S03")):
        baseline = np.zeros(2)
        group = [row for row in rows if row["scenario_id"] == scenario]
        for decision, color, label in zip(DECISIONS, COLORS, LABELS):
            counts = [sum(row["condition"] == condition and row["decision"] == decision for row in group) for condition in ("sem_alerta", "com_alerta")]
            axis.bar(["Sem alerta", "Com alerta"], counts, bottom=baseline, color=color, label=label.replace("\n", " "))
            baseline += counts
        denominators = [sum(row["condition"] == condition for row in group) for condition in ("sem_alerta", "com_alerta")]
        axis.set_title(f"{scenario} · n={denominators[0]}/{denominators[1]}")
    axes[0].set_ylabel("Observações")
    handles, labels = axes[-1].get_legend_handles_labels()
    fig.legend(handles, labels, loc="outside lower center", ncol=3, frameon=False)
    fig.suptitle("Distribuição das decisões por cenário")
    save(fig, "02_decisoes_cenarios.png")

    fig, ax = plt.subplots(figsize=(9, 5), layout="constrained")
    personas = ("P01", "P02", "P03")
    baseline = np.zeros(3)
    categories = ("correta", "parcialmente_correta", "incorreta", "inconclusiva")
    denominators = [sum(row["persona_id"] == persona and row["comprehension_score"] is not None for row in rows) for persona in personas]
    for category, color in zip(categories, ("#397565", "#c0913c", "#a7454b", "#929292")):
        counts = [sum(row["persona_id"] == persona and row["comprehension_score"] == category for row in rows) for persona in personas]
        ax.bar([f"{persona}\nn={denominator}" for persona, denominator in zip(personas, denominators)], counts, bottom=baseline, color=color, label=category.replace("_", " "))
        baseline += counts
    ax.set(title="Compreensão avaliada na condição com alerta", ylabel="Avaliações automatizadas disponíveis")
    ax.legend(frameon=False, loc="upper left", bbox_to_anchor=(1, 1))
    save(fig, "03_compreensao_personas.png")

    fig, ax = plt.subplots(figsize=(9, 5), layout="constrained")
    for offset, condition, label, color in ((-0.2, "sem_alerta", "Sem alerta", "#9baaba"), (0.2, "com_alerta", "Com alerta", "#365f85")):
        counts, denominators = [], []
        for persona in personas:
            group = [row for row in rows if row["persona_id"] == persona and row["condition"] == condition and row["asks_for_help"] is not None]
            counts.append(sum(row["asks_for_help"] for row in group))
            denominators.append(len(group))
        bars = ax.bar(np.arange(3) + offset, counts, width=0.38, color=color, label=label)
        ax.bar_label(bars, labels=[f"{count}/{denominator}" for count, denominator in zip(counts, denominators)], padding=4)
    ax.set(xticks=np.arange(3), xticklabels=personas, title="Intenção de pedir ajuda", ylabel="Respostas afirmativas / disponíveis")
    ax.legend(frameon=False)
    save(fig, "04_solicitacao_ajuda.png")

    fig, ax = plt.subplots(figsize=(9, 5), layout="constrained")
    for offset, constant, label, color in ((-0.2, True, "Decisão constante", "#397565"), (0.2, False, "Decisão variável", "#b38335")):
        counts, denominators = [], []
        for persona in personas:
            group = [row for row in metrics["stability"] if row["persona_id"] == persona and row["constant_decision"] is not None]
            counts.append(sum(row["constant_decision"] == constant for row in group))
            denominators.append(len(group))
        bars = ax.bar(np.arange(3) + offset, counts, width=0.38, color=color, label=label)
        ax.bar_label(bars, labels=[f"{count}/{denominator}" for count, denominator in zip(counts, denominators)], padding=4)
    ax.set(xticks=np.arange(3), xticklabels=personas, title="Estabilidade entre repetições", ylabel="Grupos cenário × condição por persona")
    ax.legend(frameon=False)
    save(fig, "05_estabilidade.png")

    fig, ax = plt.subplots(figsize=(9, 7), layout="constrained")
    matrix = np.zeros((len(DECISIONS), len(DECISIONS)), dtype=int)
    for transition in metrics["transitions"]:
        matrix[DECISIONS.index(transition["without_alert"]), DECISIONS.index(transition["with_alert"])] = transition["count"]
    ax.imshow(matrix, cmap="Blues", vmin=0, vmax=max(matrix.max(), 1))
    for row in range(len(DECISIONS)):
        for column in range(len(DECISIONS)):
            ax.text(column, row, str(matrix[row, column]), ha="center", va="center", color="white" if matrix[row, column] > matrix.max() / 2 else "black")
    ax.set(xticks=positions, yticks=positions, xticklabels=LABELS, yticklabels=LABELS,
           xlabel="Com alerta", ylabel="Sem alerta", title=f"Matriz de transição · {metrics['complete_pair_denominator']} pares completos")
    save(fig, "06_transicoes.png")
    print(f"Seis gráficos gerados em {output}")


if __name__ == "__main__":
    make_figures()
