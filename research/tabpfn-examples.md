# PriorLabs/TabPFN `examples/` — collated (#83)

Research for ticket #83. Branch `research/tabpfn-examples`; this file is the only thing
on it, and the branch does not merge (per `docs/RESEARCH.md`). Read-only collation: no
script was executed and no model fitted. The note records what the code says; it chooses
no lever and re-runs no vendor number.

**Source pinned:** `PriorLabs/TabPFN@3f2e9f9` (2026-11-11), not `main`. That tree
declares `tabpfn` version **9.2.0** (`pyproject.toml`). The sibling environment
(`tabular-foundation-model`) pins **`tabpfn==8.5.0`** (`requirements.txt:15`), and
`tabpfn` is not installed in this worktree's environment — so the verified-in-code
column below verifies each lever's presence in the **pinned source**, and marks
installed-8.5.0 verification as *not done*. Nothing here should be read as "present in
our 8.5.0 install" until someone introspects that install.

## The load-bearing discrepancies (why this note exists)

- **`finetune_regressor.py` recipe vs ours.** Vendor constants (:47–67):
  `NUM_EPOCHS=100`, `LEARNING_RATE=1e-5`, `lr_warmup_only=True`,
  `N_FINETUNE_CTX_PLUS_QUERY_SAMPLES=20_000` (comment: "Each optimizer step sees a chunk
  of this many rows (context + query)"), estimators finetune/validation/final `8/8/8`,
  `EARLY_STOPPING_PATIENCE=15`, `RANDOM_STATE=0`, diamonds (OpenML 42225, ~54k rows),
  `test_size=0.1`. This differs from the recipe our own fair test runs — recorded here,
  not adjudicated.
- **`finetune_classifier.py` is not the same recipe.** `N_FINETUNE_CTX_PLUS_QUERY_SAMPLES=50_000`
  (:52), estimators `4/4/4` (:57–61), `eval_metric="log_loss"` present (:137; absent in
  the regressor), Higgs (OpenML 44129) with a 100k holdout then 90/10 split.
  Comment: "These settings work well for the Higgs dataset" (:45) — dataset-tuned, not
  claimed general.
- **Both finetune files require serious GPU:** docstring "recommend running … on a
  CUDA-enabled GPU with 80 GB of VRAM" (`finetune_classifier.py:5`,
  `finetune_regressor.py:5`), `torchrun --nproc-per-node=N`, "Only call fit() once per
  torchrun session", and a hard `RuntimeError` when CUDA is absent. Base estimators are
  constructed with `device=[f"cuda:{i}" …]`, `ignore_pretraining_limits=True`; the
  classifier adds `n_estimators=4, random_state=0`, the regressor `n_estimators=8` and
  (notably) **no** `random_state` on the base regressor.
- **Prompt tuning is the cheaper adaptation path** and no corpus paper describes it:
  frozen weights, prompt tensors (`prompt_x`, `prompt_y`) optimised by Adam at `lr=1e-2`
  for `do_epochs=5`, `n_prompt_samples=200` of `n_total_samples=2000`, batch 128/512,
  `NLLLoss` (classifier) / `MSELoss` (regressor), no early stopping. Requires
  `differentiable_input=True`, `inference_precision=torch.float32`, `n_estimators=1`;
  the classifier additionally needs the manual `clf.n_classes_` patch because
  `fit_with_differentiable_input` "does not infer n_classes_ from y"
  (`prompt_tuning_classifier.py:98`, same in `input_gradients.py:48-50`). Regressor
  prompt tuning must decode a differentiable mean from bar-distribution logits
  (softmax-weighted bin centres, un-z-normalised via `y_train_std_`/`y_train_mean_`).
  Device falls back to CPU ("runs on CPU but is considerably faster on a CUDA GPU").

## Lever index (verified in pinned source = 9.2.0; installed 8.5.0 NOT verified)

| Lever | Where the examples use it | In pinned `src/tabpfn` |
|---|---|---|
| `fit_mode="fit_with_cache"` (KV cache) | `kv_cache_fast_prediction.py:55`; demo notebook SHAP | `base.py`, `classifier.py`, `regressor.py`, `errors.py` |
| `tuning_config={"calibrate_temperature": True}` | `tabpfn_regressor_with_tuning.py:94-98` | `inference_tuning.py`, `classifier.py`, `regressor.py` |
| `tuning_config={"tune_decision_thresholds": True}` | `tabpfn_classifier_with_tuning.py:47-50` (with `eval_metric="f1"`) | as above |
| `eval_metric=` on the estimator | both tuning examples; `FinetunedTabPFNClassifier(eval_metric="log_loss")` | `classifier.py`, `regressor.py` |
| `differentiable_input=True` + `fit_with_differentiable_input` + `forward(use_inference_mode=True)` | `input_gradients.py`, both prompt-tuning files | `base.py`, `classifier.py`, `regressor.py`, `finetuning/finetuned_classifier.py` |
| `predict_batched` / `predict_proba_batched` | `batched_regression_m4.py:82`, `batched_classification_cv.py:49` | batched APIs in `architectures/interface.py`, `tabpfn_v3.py` |
| `ignore_pretraining_limits=True` | both finetune + both prompt-tuning files | estimator kwargs (finetune/prompt paths) |
| `output_type="full"|"quantiles"|"mode"` | `tabpfn_for_regression.py`, `plot_regression_distribution.py:37`, tuning regressor | regressor predict API |
| `save/load_fitted_tabpfn_model` (`.tabpfn_fit`) | `save_and_load_model.py` | `tabpfn.model_loading` |
| `inference_precision=` | `input_gradients.py`, prompt tuning (`torch.float32`); sagemaker default `"auto"` | estimator kwargs |

Recorded vendor cost claims (quoted, not measured by us): KV cache — "additional memory
roughly O(N_samples * N_features)", "Expect *slower* `fit` but *faster* `predict`/
`predict_proba`", "Benefit grows with train size and repeated inference"
(`kv_cache_fast_prediction.py:4-13`). Tuning regressor: baseline is a "fixed
per-estimator temperature of 0.9" and `tuning_config` calibrates the *ensemble*
temperature only (`ensemble_softmax_temperature_`), not per-member temperatures
(`tabpfn_regressor_with_tuning.py:8-9,82`); `fit()` under tuning "fits throwaway
regressors on cross-validation splits" (:89-90) — i.e. tuning multiplies fit cost.

## All 17 scripts + 2 notebooks

| File | What it demonstrates | Salient constants / API |
|---|---|---|
| `batched_classification_cv.py` | Batched 5-fold CV vs sequential loop, timed | `N_FOLDS=5` (:20); data trimmed to a multiple of 5 because "ragged batches are rejected rather than padded, since padding would feed the model fake context rows" (:23-25); `predict_proba_batched` → `(n_folds, n_test, n_classes)` |
| `batched_regression_m4.py` | Batched M4 hourly forecasting | `CONTEXT, HORIZON, N_SERIES = 400, 48, 20` (:21); calendar features incl. daily `/24`, weekly `/168` cycles; naive baseline = last 24h tiled |
| `benchmarking_tabpfn.py` | Default TabPFN vs two XGBoost configs, German Credit | OpenML 46562; XGB `learning_rate=0.05, max_depth=6, … tree_method="hist"`; sensible XGB 100 rounds vs CV-tuned 1000 rounds, `early_stopping_rounds=20`; label in code: "TabPFN v2.6 (default)" (:44) — stale vs pinned 9.2.0 |
| `finetune_classifier.py` | Fine-tuning (Higgs) | See discrepancies above; optional `WandbLogger` via `experiment_logger=` (:132-133); `main_process_first()` from `tabpfn.finetuning` |
| `finetune_regressor.py` | Fine-tuning (diamonds) | See discrepancies above; no `eval_metric` |
| `input_gradients.py` | Saliency via autograd | `n_estimators=1`, `StandardScaler`, manual `n_classes_`; `torch.autograd.grad(probs[:,1].sum(), X_test_t)` (:69) |
| `kv_cache_fast_prediction.py` | KV-cache fit/predict trade-off, synthetic 5000×20 | `fit_mode="fit_with_cache"`; cost claims quoted above |
| `plot_regression_distribution.py` | Predicted distribution for 3 test points | `TabPFNRegressor(n_estimators=4)`; `predict(…, output_type="full")` + `tabpfn.visualisation.plot_regression_distribution` |
| `prompt_tuning_classifier.py` | Prompt tuning, classification | See discrepancies above; `random_state=2` on the base classifier |
| `prompt_tuning_regressor.py` | Prompt tuning, regression | See discrepancies above; custom differentiable-mean decode (:37-53) |
| `sagemaker.py` | Invoke a **2.5** SageMaker endpoint (no local `tabpfn` import) | `boto3` `sagemaker-runtime`; default `model_params={"n_estimators": 8, "random_state": 42, "fit_mode": "fit_preprocessors", "inference_precision": "auto"}` (:310-315); docstring example call omits required `task` — stale (:305) |
| `save_and_load_model.py` | Persist a fitted regressor | `save_fitted_tabpfn_model` / `load_fitted_tabpfn_model` (`tabpfn.model_loading`); `trained_reg.tabpfn_fit` |
| `tabpfn_classifier_with_tuning.py` | Threshold + temperature tuning | `eval_metric="f1"` ± `tune_decision_thresholds`; comment: "This will tune the temperature and decision thresholds" (:51); 96/4 imbalanced synthetic |
| `tabpfn_for_binary_classification.py` | Minimal binary classification | Bare `TabPFNClassifier()` — no defaults stated in-file |
| `tabpfn_for_multiclass_classification.py` | Minimal multiclass (Iris) | Bare `TabPFNClassifier()`; `multi_class="ovr"` AUC |
| `tabpfn_for_regression.py` | Minimal regression | Bare `TabPFNRegressor()`; `quantiles=[0.25, 0.5, 0.75]`, `output_type="mode"` |
| `tabpfn_regressor_with_tuning.py` | Ensemble temperature calibration | `{"calibrate_temperature": True}` per metric (`nll`, `crps`); `QUANTILE_LEVELS=[0.1,…,0.9]`; `compute_regression_metric_to_minimize` from `tabpfn.inference_tuning` |
| `notebooks/Databricks_MLflow.ipynb` | Wrap TabPFN as an MLflow `PythonModel`, Unity Catalog + Mosaic serving | `TABPFN_TOKEN` from Databricks secrets (weights gated); config example `{"n_estimators": 8, "softmax_temperature": 0.9}`; endpoint `GPU_MEDIUM`, `scale_to_zero_enabled`; recommends "serverless GPU … at least NVIDIA A10G" |
| `notebooks/TabPFN_Demo_Local.ipynb` | Educational tour (86 cells): local vs client backend, benchmarks, text, unsupervised (synthetic/outlier/imputation), SHAP, embeddings, time series, causal CATE | Local backend **requires CUDA** ("GPU device not found" `SystemError`); text needs the client backend; SHAP needs `fit_mode="fit_with_cache"` local. Two stale spots: SHAP comment says `n_estimators=1` "but with a better GPU (e.g. H100)" while code uses `n_estimators=8`; time-series markdown says `TabPFNMode.CLIENT`, code uses `LOCAL` |

## What this note does not establish

- Presence of any lever in the installed `tabpfn==8.5.0` (see Source pinned above).
- Any vendor number: timings, the KV-cache trade-off, and benchmark results are quoted
  from comments/docstrings, not reproduced.
- Which lever our harness should choose. In particular the finetune_regressor constants
  above are recorded as a discrepancy to resolve in sibling work, not as a recommendation.

No `TODO`/`FIXME`/`deprecated`/`beta` markers appear in any example source; the only
warning suppression is a `FutureWarning` filter for `google.api_core` in both finetune
files.
