"""Save the simulated telemetry of all drivers to telemetry_data.csv."""
import pandas as pd

from telemetry import generate_telemetry

data = pd.concat(
    [df.assign(Driver=name) for name, df in generate_telemetry().items()],
    ignore_index=True,
)
data.to_csv("telemetry_data.csv", index=False)
print(f"Saved {len(data)} rows to telemetry_data.csv")
