import pandas as pd
import matplotlib.pyplot as plt
import os

files = [
    "./testergebnisse/thesis_log_LAN_RAILCOM_DATACHANGED_01.csv",
    "./testergebnisse/thesis_log_LAN_RAILCOM_DATACHANGED_02.csv",
    "./testergebnisse/thesis_log_LAN_RAILCOM_DATACHANGED_03.csv",
    "./testergebnisse/thesis_log_LAN_RAILCOM_DATACHANGED_04.csv",
    "./testergebnisse/thesis_log_LAN_RAILCOM_DATACHANGED_05.csv",
]

data = []

for i, file in enumerate(files):
    if os.path.exists(file):
        df = pd.read_csv(file, sep=";")

        df["Timestamp_Recorded_NS"] = pd.to_numeric(df["Timestamp_Recorded_NS"], errors="coerce")
        df["Frontend_Recorded_MS"] = pd.to_numeric(df["Frontend_Recorded_MS"], errors="coerce")

        df["Timestamp_Recorded_MS"] = df["Timestamp_Recorded_NS"] / 1000000
        df["latency_ms"] = df["Frontend_Recorded_MS"] - df["Timestamp_Recorded_MS"]

        df["Testlauf"] = f"Lauf {i+1}"
        data.append(df)
    else:
        print(f"Datei {file} nicht gefunden!")

if not data:
    print(f"Keine Dateien gefunden! Abbruch")
    exit()

df_gesamt = pd.concat(data, ignore_index=True)

plt.figure(figsize=(10, 6))

box_data = [df_gesamt[df_gesamt["Testlauf"] == f"Lauf {i}"]["latency_ms"] for i in range(1, 6)]

bp = plt.boxplot(
    box_data,
    tick_labels=[f"Lauf {i}" for i in range(1, 6)],
    patch_artist=True,
    showfliers=True,
)

for median in bp["medians"]:
    median.set(color="red", linewidth=2)
for box in bp["boxes"]:
    box.set_facecolor("lightblue")
    box.set_alpha(0.7)

plt.title("Testlaufen")
plt.ylabel("Latenz in Millisekunden (ms)", fontsize=12)
plt.xlabel("Testlauf", fontsize=12)

plt.grid(axis="y", linestyle="--", alpha=0.7)

plt.tight_layout()
plt.show()