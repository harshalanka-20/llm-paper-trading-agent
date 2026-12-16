# Historical evidence

Aggregate figures transcribed from the author's submitted Assignment 2 design report and saved notebook outputs. These are historical paper-trading and backtest results from the original course framework, NOT results of the new offline sandbox.

- 60-day collection: 54 labeled examples (28 GOOD, 26 BAD). The supplied frozen SFT JSONL has exactly those 54 examples. Only 28 GOOD examples were used for training; the later report describes a larger live collector state that is not included in the frozen JSONL.
- 20-day comparison: overlapping dates with the collection window; no independent out-of-sample claim. One stochastic run of each model, equal trade counts, rounded returns.
- Four paper sessions dates, six runs, 480 iterations, 311 submitted orders (not verified fills), 194 reflections. Initial equity 100000 simulated dollars. End-of-day equity is not an intraday curve. No benchmark-adjusted return or cost analysis.
- Three reported mean training losses; no fresh training performed.
- Original benchmark did not quantify hybrid retrieval improvement with labeled relevance judgments.
