"""Core logic: telemetry simulation and driver comparison."""
import numpy as np
import pandas as pd

DIST, SPEED = "Distance (m)", "Speed (km/h)"


def generate_telemetry():
    rng = np.random.default_rng(42)
    distance = np.linspace(0, 5000, 501)  # 5 km circuit
    base = 265 + 28*np.sin(distance/430) + 12*np.sin(distance/145)
    for zone in [650, 1450, 2300, 3150, 4050, 4700]:  # braking zones
        base -= 85*np.exp(-((distance-zone)/95)**2)
    base = np.clip(base, 75, 330)

    drivers = {}
    for name, offset, phase, noise in [
        ("Driver 1", 4, 0.0, 2.0),
        ("Driver 2", -2, 0.25, 2.5),
        ("Driver 3", 1, -0.18, 2.2),
    ]:
        speed = np.clip(base + offset + 7*np.sin(distance/620 + phase)
                        + rng.normal(0, noise, len(distance)), 65, 350)
        angle = 2*np.pi*distance/distance[-1]
        drivers[name] = pd.DataFrame({
            DIST: distance,
            SPEED: speed,
            "X": 1.25*np.cos(angle) + 0.20*np.cos(3*angle),
            "Y": 0.85*np.sin(angle) + 0.16*np.sin(2*angle),
        })
    return drivers


def compare(drivers, driver_a, driver_b, start=0, end=5000):
    a, b = drivers[driver_a], drivers[driver_b]
    mask = a[DIST].between(start, end)
    df = pd.DataFrame({
        DIST: a.loc[mask, DIST].to_numpy(),
        "A Speed": a.loc[mask, SPEED].to_numpy(),
        "B Speed": b.loc[mask, SPEED].to_numpy(),
    })
    df["Difference (km/h)"] = df["A Speed"] - df["B Speed"]
    return df


def sectors(drivers, driver_a, driver_b):
    edges = np.linspace(0, 5000, 4)
    rows = []
    for i in range(3):
        df = compare(drivers, driver_a, driver_b, edges[i], edges[i+1])
        a, b = df["A Speed"].mean(), df["B Speed"].mean()
        rows.append({"Sector": f"Sector {i+1}", "A": a, "B": b, "Diff": a - b})
    return rows
