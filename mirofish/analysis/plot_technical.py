"""Plot only real AMPARO technical classifications from the Dart export."""
import csv
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault("MPLCONFIGDIR", str(ROOT / ".cache/matplotlib"))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, str(ROOT / "simulation"))
from common import read_json

rows = read_json(ROOT / "scenarios/classificacoes_amparo.json")
output = ROOT / "results"
output.mkdir(exist_ok=True)
with (output / "classificacoes_tecnicas.csv").open("w", encoding="utf-8-sig", newline="") as handle:
    writer = csv.DictWriter(handle, fieldnames=["scenario_id", "url_test", "risk_label", "score", "can_open", "signal_codes"])
    writer.writeheader()
    for row in rows:
        writer.writerow({**{key: row[key] for key in ("scenario_id", "url_test", "risk_label", "score", "can_open")}, "signal_codes": "|".join(signal["code"] for signal in row["signals"])})
fig, ax = plt.subplots(figsize=(8, 4.8), layout="constrained")
bars = ax.bar([row["scenario_id"] + "\n" + row["risk_label"] for row in rows], [row["score"] for row in rows], color=["#347463", "#b27816", "#ae3c43"])
ax.bar_label(bars, padding=6)
ax.axhline(2, color="#b27816", linestyle="--", linewidth=1, label="Limiar de atenção")
ax.axhline(4, color="#ae3c43", linestyle="--", linewidth=1, label="Limiar de alto risco")
ax.set(title="AMPARO • teste técnico de três URLs sintéticas", ylabel="Pontos do motor heurístico", ylim=(0, max(row["score"] for row in rows) + 2))
ax.spines[["top", "right"]].set_visible(False)
ax.legend(loc="upper left", frameon=False)
fig.savefig(output / "classificacoes_tecnicas.png", dpi=180)
plt.close(fig)
print("Tabela e gráfico técnicos gerados a partir da exportação Dart.")
