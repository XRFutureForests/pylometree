# API Reference

Public interface of `pylometree`. Private helpers (prefixed with `_`) are not
covered here and are not part of the stable API.

All function signatures use the [allometric R package naming convention](https://allometric.org/):
`dsob` = diameter at breast height outside bark (cm), `hst` = total stem
height (m).

---

## `pylometree.models.hd`

Height–diameter equation forms. Every function has the signature
`fn(dsob, *params) -> height` and is vectorized over NumPy arrays.

| Function | Parameters | Equation |
|---|---|---|
| `chapman_richards(D, a, b, c)` | a, b, c | `a * (1 - exp(-b*D))**c` |
| `exponential_3p(D, a, b, c)` | a, b, c | `a - b*exp(-c*D)` |
| `gompertz(D, a, b, c)` | a, b, c | `a * exp(-exp(b - c*D))` |
| `hyperbolic(D, a, b)` | a, b | `D / (a + b*D)` |
| `michaelis_menten(D, a, b)` | a, b | `a*D / (b + D)` |
| `power_law(D, a, b)` | a, b | `a * D**b` |
| `log_linear(D, a, b)` | a, b | `a + b*log(D)` |
| `logistic_3p(D, a, b, c)` | a, b, c | `a / (1 + exp(b - c*D))` |
| `weibull_4p(D, a, b, c, d)` | a, b, c, d | `a*(1 - exp(-b*D**c)) + d` |
| `korf(D, a, b, c)` | a, b, c | `a * exp(-b / D**c)` |
| `von_bertalanffy(D, a, b, c)` | a, b, c | `a * (1 - b*exp(-c*D))**3` |

`HD_MODELS: dict[str, callable]` exposes all forms for iteration.

---

## `pylometree.models.biomass`

| Function | Purpose |
|---|---|
| `m1_dbh(dsob, a, b)` | AGB = a · D^b |
| `m2_height(hst, a, b)` | AGB = a · H^b |
| `m3_d2h(dsob, hst, a, b)` | AGB = a · (D²H)^b |
| `m4_dbh_height(dsob, hst, a, b, c)` | AGB = a · D^b · H^c |
| `m5_rho_d2h(dsob, hst, rho, a, b)` | AGB = a · (ρD²H)^b |
| `chave2014(dsob, hst, rho)` | Chave et al. 2014 pantropical AGB (kg) |
| `musa_agb(dsob, hst)` | Total AGB of *Musa balbisiana* (kg); also `musa_leaf_biomass`, `musa_pseudostem_biomass`, `musa_corm_biomass` |
| `musa_total_biomass_nsur(dsob)` | Additive NSUR total biomass, *Musa balbisiana* |
| `log_correction_factor(residuals)` | CF = exp(MSE/2) for log-space fits (Sprugel 1983) |
| `bgb_from_agb(agb, root_shoot)` | Below-ground biomass from a root:shoot ratio |

---

## `pylometree.models.crown`

| Function | Purpose |
|---|---|
| `jucker2017_agb(hst, crown_area, gymnosperm=False)` | Height + crown area → AGB in kg (Jucker 2017, Eq. 7) |
| `agb_from_crown(hst, crown_area, a, b, c)` | AGB = a · H^b · CA^c |
| `dbh_from_crown_height(hst, a, b)` | DBH = a · H^b |
| `dbh_from_height_cd(hst, crown_diam, a, b, c)` | DBH = a · H^b · CD^c |
| `crown_area_from_diameter`, `crown_diameter_from_area`, `crown_ratio` | Crown geometry helpers |

---

## `pylometree.models.volume`

| Function | Purpose |
|---|---|
| `volume_form_factor(dsob, hst, form_factor=0.5)` | `V = f * π/4 * (D/100)² * H` |
| `volume_power_law(dsob, hst, a, b, c)` | `V = a * D^b * H^c` |
| `volume_cylinder(dsob, hst)` | `V = π/4 * (D/100)² * H` |
| `conoid_frustum_volume(d_base, d_top, length)` | Truncated-cone section volume (m³) |
| `volume_to_agb(volume_m3, wood_density, bef=1.0)` | AGB = V · ρ (kg/m³) · BEF |
| `height_from_age_cr(age, hmax, k, c, si_correction=0.0)` | Chapman-Richards height from age |
| `age_from_height_cr(hst, hmax, k, c, si_correction=0.0)` | Inverse: age from height |
| `height_from_age_pretzsch2025(age, species, si, sdi)` | Pretzsch 2025 Eq. 3, site index and stand density |
| `age_from_height_pretzsch2025(hst, species, si, sdi)` | Its inverse, Eq. 4 |

---

## `pylometree.fitting`

```python
from pylometree.fitting import fit_model, select_model, bootstrap_ci
```

### `fit_model(fn=None, x=None, y=None, param_names=None, p0=None, bounds=(-inf, inf), model_name="model", max_nfev=5000, *, catalogue=None) -> FitResult`

Fit a nonlinear model via `scipy.optimize.curve_fit`. Either call
`fit_model(x, y, model_name=...)` (looked up in `HD_MODELS`) or pass an explicit `fn`
with `param_names`.

`FitResult` fields:
- `model_name: str`
- `params: dict[str, float]`, `param_se: dict[str, float]`
- `covariance: np.ndarray`
- `metrics: dict` (the `model_report` keys: `r2`, `rmse`, `aicc`, …)
- `converged: bool`
- `.predict(x) -> np.ndarray`

### `select_model(x, y, catalogue=HD_MODELS) -> (best_name, best_result, all_results)`

Fit every model in `catalogue`, return the one with lowest AICc plus a list of
all `FitResult`s sorted by AICc. `criterion=` picks another key (`aic`, `bic`, `r2`, `rmse`).

### `bootstrap_ci(fn, x, y, param_names, p0=None, bounds=(-inf, inf), n_boot=1000, alpha=0.05, random_state=None) -> (ci_lower, ci_upper)`

Bootstrap (resampled pairs) confidence intervals; two dicts keyed by parameter name.

---

## `pylometree.metrics`

All functions take `(y_true, y_pred)` as NumPy-compatible arrays.

| Function | Returns |
|---|---|
| `r2(y_true, y_pred)` | Coefficient of determination |
| `rmse(y_true, y_pred)` | Root mean squared error |
| `mae(y_true, y_pred)` | Mean absolute error |
| `bias(y_true, y_pred)` | Mean signed error |
| `aic(y_true, y_pred, n_params)` | Akaike Information Criterion |
| `aicc(y_true, y_pred, n_params)` | AIC corrected for small samples |
| `bic(y_true, y_pred, n_params)` | Bayesian Information Criterion |
| `aic_weights(aic_values)` | Akaike weights |
| `relative_rmse(y_true, y_pred)` | RMSE relative to the mean (%) |
| `msa(y_true, y_pred)` | Median Symmetric Accuracy (%) |
| `sspb(y_true, y_pred)` | Signed Symmetric Percent Bias (%) |
| `model_report(y_true, y_pred, n_params, model_name=None) -> dict` | Bundle of all metrics |

---

## `pylometree.registry`

```python
from pylometree.registry import registry, ModelEntry, ModelRegistry
```

### `ModelEntry`

Metadata container for a published equation.

Required fields: `model_id`, `model_type`, `equation_form`, `response`,
`covariates`, `parameters`, `fn`. Optional: `species`, `taxa`, `region`,
`reference`, `pub_year`, `units`, `d_min`, `d_max`, `notes`.

Methods:
- `.predict(**covariates) -> float | np.ndarray` — call `fn` with bound `parameters`
- `.in_range(dsob) -> bool` — inside the fitted DBH range (`d_min`/`d_max`)

### `ModelRegistry`

- `register(entry: ModelEntry)` — add an entry
- `get(model_id: str) -> ModelEntry`
- `query(*, model_type=None, species=None, taxa=None, region=None, response=None, pub_year_min=None) -> list[ModelEntry]`
- `list_ids() -> list[str]`
- `summary() -> dict` — total and counts by type
- `summary_df() -> pandas.DataFrame` — tabular summary
- `__call__(model_id, **covariates)` — shortcut for `get(id).predict(**cov)`

The global `registry` is populated at import time with entries from
`pylometree.registry.published`.

---

## `pylometree.data`

### `Tree`

```python
Tree(dbh=None, height=None, crown_area=None, crown_height=None, wood_density=None,
     species=None, genus=None, family=None, region=None, age=None,
     agb=None, bgb=None, notes={})
```

Attributes computed on demand:
- `.basal_area` — m² (from DBH)
- `.agb` — set by `estimate_agb(entry)` (kg)
- `.carbon_stock` — derived from `.agb` via `CARBON_FRACTION` (default 0.47)

### `Stand`

```python
Stand(trees=[], plot_area=None, name=None)  # plot_area in ha, needed for per-ha values
```

Per-hectare aggregates:
- `.basal_area_per_ha` (m²/ha)
- `.agb_mg_ha` (Mg/ha)
- `.carbon_stock_mg_ha` (Mg C/ha)
- `.summary_df()` — pandas DataFrame view

Iterable: `for tree in stand: ...`

---

## `pylometree.io`

```python
from pylometree.io import read_csv  # alias: stand_from_csv
```

### `read_csv(filepath, dbh_col="dbh", height_col="height", species_col="species", plot_area=None, **extra_cols) -> Stand`

Load a plot inventory from CSV. Each row becomes a `Tree`; extra column
mappings are passed through as `Tree(**kwargs)`.

---

## `pylometree.yield_tables`

```python
from pylometree.yield_tables import resolve_yield_table, YieldTableData
```

### `resolve_yield_table(species_common, species_std, yield_tables_dir=None, store_dir=None, preferred_site_index=None, preferred_region="", preferred_h50=None) -> YieldTableData | None`

Offline lookup for the best-matching yield table. Priority:
1. Local CSV in `yield_tables_dir` keyed by standardized species name
2. Ingested store (best match by region, then h50 or site index)
3. Proxy species from `SPECIES_PROXIES` (sets `.proxy_for`)

### `YieldTableData`

- `.ages: list[float]` — years
- `.heights: list[float]` — meters
- `.dbhs: list[float]` — meters
- `.species_latin: str`, `.region: str`, `.site_index: float | None`, `.h50: float | None`
- `.title: str`, `.source: str`, `.proxy_for: str`

### CLI — `pylometree-ingest`

Build or refresh a local store from external providers. See
[tutorials/yield-tables.md](tutorials/yield-tables.md) for a worked example.
