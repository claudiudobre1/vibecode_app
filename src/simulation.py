import numpy as np
import pandas as pd


def simulate_bootstrap(last_yield: float, changes_bps, n_scenarios: int = 500, horizon_days: int = 30, seed: int = 42):
    """Bootstrap historical daily bps changes with replacement."""
    if not np.isfinite(last_yield):
        raise ValueError("Ultimul randament trebuie să fie un număr finit.")
    if isinstance(n_scenarios, bool) or not isinstance(n_scenarios, (int, np.integer)) or n_scenarios <= 0:
        raise ValueError("Numărul de scenarii trebuie să fie un întreg pozitiv.")
    if isinstance(horizon_days, bool) or not isinstance(horizon_days, (int, np.integer)) or horizon_days <= 0:
        raise ValueError("Orizontul trebuie să fie un număr întreg pozitiv de zile.")
    if isinstance(seed, bool) or not isinstance(seed, (int, np.integer)) or seed < 0:
        raise ValueError("Seed-ul trebuie să fie un întreg nenegativ.")

    historical_changes = pd.to_numeric(pd.Series(changes_bps), errors="coerce")
    historical_changes = historical_changes[np.isfinite(historical_changes)].to_numpy(dtype=float)
    if historical_changes.size == 0:
        raise ValueError("Nu există variații istorice valide pentru simulare.")

    rng = np.random.default_rng(int(seed))
    sampled_bps = rng.choice(
        historical_changes,
        size=(int(horizon_days), int(n_scenarios)),
        replace=True,
    )
    simulated = float(last_yield) + np.cumsum(sampled_bps / 100.0, axis=0)
    simulated = np.vstack([np.full((1, int(n_scenarios)), float(last_yield)), simulated])

    days = np.arange(int(horizon_days) + 1)
    paths = pd.DataFrame(simulated, columns=[f"Scenario_{index + 1}" for index in range(int(n_scenarios))])
    paths.insert(0, "Day", days)
    percentiles = pd.DataFrame({
        "Day": days,
        "P5": np.percentile(simulated, 5, axis=1),
        "P50": np.percentile(simulated, 50, axis=1),
        "P95": np.percentile(simulated, 95, axis=1),
    })
    return paths, percentiles
