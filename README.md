# LLM Paper-Trading Agent

An independent, portable educational adaptation of my WPI CS 554 Autonomous Trading Agent assignment. The original assignment used Qwen2.5-1.5B-Instruct, LoRA supervised fine-tuning, multi-turn market tools, hybrid retrieval memory, and an Alpaca paper account. The original course-provided framework is not republished; this repository implements a new offline software sandbox and documents the original experiment.

## Original assignment results

| Metric | Reported result |
| --- | ---: |
| 60-day labeled collection | 54 episodes (28 GOOD, 26 BAD) |
| LoRA training | 28 GOOD samples; 3 epochs; 0.0705% trainable parameters |
| 20-day base Qwen return | -0.12% |
| 20-day Qwen + LoRA return | +0.02% |
| Difference (rounded) | +0.14 percentage points |
| Paper-trading equity | $100,000.00 → $100,255.29 |
| Paper-trading return | +0.25529% |
| Logged dates / runs / iterations | 4 / 6 / 480 |
| Submitted orders / saved reflections | 311 / 194 |

These are historical paper-trading results from the original assignment, not measurements of this new sandbox. The 20-day comparison overlaps the training collection window. Results are stochastic, with no independent trading benchmark, cost model, or guarantee of future performance. See [evaluation provenance](results/README.md).

## New portable demo

- Historical dashboard: inspect the reported daily equity, comparison returns, and training loss.
- Offline sandbox: a language-model backend receives fixed fictional data, then returns JSON to a constrained simulator. App-prefetched lookup supplies both fixtures before generation; strict mode separately tests autonomous tool requests. Trace entries identify whether the app or model initiated the lookup. Invalid responses are rejected, with bounded retries and a no-action fallback. No connection to a broker or live data.
- Hybrid retrieval: retrieve technical notes using 30% normalized BM25 and 70% scaled semantic cosine similarity with sentence-transformers and FAISS. The notes are independently authored; the original reflection corpus is not included.
- Optional Qwen inference with base model and locally restored original LoRA adapter. This is a new prompt and fixture protocol, not a reproduction of the course benchmark.

## Quick start (Python 3.11 recommended)

```powershell
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python -m src.summary
python -m streamlit run app.py
```

The default deterministic sandbox does not require GPU, model weights, network data, or credentials. It is a software test fixture rather than a language model.

### Optional actual model inference

```powershell
python -m pip install -r requirements-model.txt
```

Choose Qwen base in the interface. The first use downloads the public base model; GPU or CPU is selected automatically. To use the original adapter locally, see [models/README.md](models/README.md). It is not bundled pending redistribution review. Local testing of the initial strict protocol showed that both Qwen backends emitted decisions without requesting the required tool; the simulator safely rejected them. This does not demonstrate autonomous tool calling. App-prefetched lookup is therefore the recommended mode for real model inference. It supplies context without fabricating model actions. A valid hold is a successful no-action decision; repeated invalid responses still trigger the safe fallback. The independently implemented prompt and fixture protocol differs from the original assignment.

### Optional hybrid retrieval

```powershell
python -m pip install -r requirements-rag.txt
```

The first retrieval downloads the public embedding model. No API key is required.

## Scope and provenance

This is academic software research only. All interactive symbols and prices are fictional. The original professor-provided notebook, raw logs, financial news, SFT data, and reflection records are excluded. The aggregate results were transcribed from the author's original assignment report and notebook outputs. Qwen base model and embedding model remain separately distributed by their respective publishers. No actual brokerage orders or investment recommendations are produced by the sandbox.
