# Contributing

Thanks for helping improve Model Ascension.

## Good contributions

- reproducible evaluations on small and larger models;
- clear failure analyses and counterexamples;
- improvements to the portable skill protocol;
- optional adapters that do not make the core dependent on one vendor;
- tests for deterministic toolkit behavior;
- documentation clarifying limitations and safe usage.

## Before opening a pull request

1. Explain the problem and expected user benefit.
2. Keep changes focused and backward compatible where practical.
3. Add tests for code changes.
4. Run `pytest`.
5. Include benchmark configuration and raw outcomes for performance claims.
6. Never include secrets, private prompts, or personal data.

## Benchmark integrity

Do not submit fabricated or selectively reported results. Include model/runtime versions, task set, budgets, failed cases, and known limitations. A narrow win must be described as a narrow win.
