import pandas as pd
import matplotlib.pyplot as plt

csv_file = "./testergebnisse/thesis_log_LAN_RAILCOM_DATACHANGED_01.csv"
df = pd.read_csv(csv_file, sep=";")

df["Timestamp_Recorded_NS"] = pd.to_numeric(df["Timestamp_Recorded_NS"], errors="coerce")
df["Frontend_Recorded_MS"] = pd.to_numeric(df["Frontend_Recorded_MS"], errors="coerce")

df["Timestamp_Recorded_MS"] = df["Timestamp_Recorded_NS"] / 1000000

df["latency_ms"] = (df["Frontend_Recorded_MS"] - df["Timestamp_Recorded_MS"])

min_latency = df["latency_ms"].min()
max_latency = df["latency_ms"].max()
mean_latency = df["latency_ms"].mean()
median_latency = df["latency_ms"].median()
std_latency = df["latency_ms"].std()
p95_latency = df["latency_ms"].quantile(0.95)
p99_latency = df["latency_ms"].quantile(0.99)

print(f"LATENZ-STATISTIKEN ({len(df)} Messungen)")
print(f"Minimalwert:            {min_latency:.2f} ms")
print(f"Maxwert:                {max_latency:.2f} ms")
print(f"Durchschnitt (Mean):    {mean_latency:.2f} ms")
print(f"Median:                 {median_latency:.2f} ms")
print(f"Standardabweichung:     {std_latency:.2f} ms")
print(f"95. Perzentil:          {p95_latency:.2f} ms")
print(f"99. Perzentil:          {p99_latency:.2f} ms")


df = df.sort_values("Timestamp_Recorded_NS")

start_time_ns = df["Timestamp_Recorded_NS"].min()
df["time_minutes"] = (df["Timestamp_Recorded_NS"] - start_time_ns) / 1000000000 / 60

df["rolling_mean"] = df["latency_ms"].rolling(window=100, min_periods=1).mean()

plt.figure(figsize=(12, 6))

plt.plot(df["time_minutes"], df["rolling_mean"], color="blue", linewidth=2, label="geglätteter Mittelwert")

plt.title("End-to-End Latenz über Testdauer von 10 Minuten (Testlauf 1)", fontsize=14, pad=15)
plt.xlabel("Zeit seit Testbeginn", fontsize=12)
plt.ylabel("Latenz in Millisekunden (ms)", fontsize=12)

plt.xlim(0, df["time_minutes"].max())
plt.ylim(bottom=0)

plt.grid(True, linestyle="--", alpha=0.5)
plt.legend()
plt.tight_layout()

plt.show()