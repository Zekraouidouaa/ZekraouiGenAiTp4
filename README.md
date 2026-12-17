# Students : 
- Zekraoui Douaa 
- Mahdjoubi Nour Elhouda

# MBPP Code Generation with GRPO

This project fine-tunes Qwen2.5-0.5B-Instruct with Group Relative Policy Optimization (GRPO) on MBPP. Given a short programming task, the model generates a Python implementation. The reward is the fraction of provided unit tests passed, as implemented in `reward.py`.

## Results

| Metric | Base model | GRPO model |
|---|---:|---:|
| Validation mean reward | 0.3185 | 0.3370 |
| Validation pass@1 | 0.2778 | 0.2778 |
| Test mean reward | 0.3387 | 0.4133 |
| Test pass@1 | 0.2700 | 0.3340 |

The test set was evaluated once after selecting the best validation setup. The executed training notebook and reward curves are included in the repository.

## Five examples

These examples come from the recorded evaluation. The two failures are included alongside successful generations.

1. **Pass, reward 1.00** — `sum_Of_Series(5)` returned `225` for the cube sum of the first *n* natural numbers.
2. **Pass, reward 1.00** — `frequency_lists(...)` returned the expected frequency dictionary for a list of lists.
3. **Pass, reward 1.00** — `freq_element(...)` returned the expected counts using `collections.Counter`.
4. **Fail, reward 0.00** — `decode_list(...)` recursively flattened the input but did not repeat values according to the run-length encoding.
5. **Fail, reward 0.33** — `count_Intgral_Points(...)` passed only one third of the tests for counting integer coordinates inside a square.

Full prompts and generated code are in [`examples.md`](examples.md).

## Model

The merged model is published at [DouaaZekraoui/qwen2.5-0.5b-mbpp-grpo](https://huggingface.co/DouaaZekraoui/qwen2.5-0.5b-mbpp-grpo). The app loads that model and performs generation locally; it does not use a hosted inference API. Model weights are downloaded from the Hub on first launch and are not committed to Git.

## Run the web app

Python 3.10 or newer is recommended. A GPU with enough memory for the model makes generation faster; CPU inference is also available, but slower.

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

Open the local URL printed by Streamlit. Set `MODEL_ID` to use another compatible model repository. The first run needs internet access to download the public model files; prompts are then processed by the local app.

## Training artifacts

- [`train_grpo_mbpp (2).ipynb`](train_grpo_mbpp%20(2).ipynb): executed Colab notebook with split sizes, one-parameter-at-a-time experiments, reward curves, before/after metrics, examples, and Hub publishing steps.
- [`experiments.csv`](experiments.csv): experiment log.
- [`results.csv`](results.csv): recorded validation and test metrics.
- [`reward_curves_experiments.png`](reward_curves_experiments.png), [`reward_curve_final.png`](reward_curve_final.png): training curves.
- [`reward.py`](reward.py): unit-test fraction reward implementation used in training.

## Demo

Demo video: [Here](https://drive.google.com/file/d/1bAyYv4KUQA0nra6a7pTz3jIZyebN6cx0/view?usp=sharing) 
