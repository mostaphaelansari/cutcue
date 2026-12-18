# From captions to footage

The current version imports simple Shotcut timelines, ranks captions and reports retrieval metrics. Each milestone below has a concrete test.

| Milestone | Experiment | Evidence to ship |
| --- | --- | --- |
| 1 · Multilingual text | Compare a multilingual sentence encoder with TF-IDF on the same catalog. | A per-query comparison for Darija, Arabic, French and English, including regressions. |
| 2 · Visual search | Match a sentence to 100 images, then to sampled frames from individual shots. | Top-three previews with source timestamps. Exclude filenames and captions from the visual baseline. |
| 3 · Local indexing | Detect cuts, cache embeddings and combine text and vision scores. | Cold indexing time, warm p95 latency, memory use and a repeat import that skips unchanged files. |
| 4 · Editing | Let an editor preview, trim, reject or accept a suggestion. | A fresh editable Shotcut timeline with source boundaries checked against the original. |
| 5 · Personalization | Learn from explicit choices among displayed alternatives. | Compare time to a usable shot and acceptance rate on unseen episodes, with and without personalization. |

## Evaluation rules

Freeze a held-out set before tuning. Group translated queries, near-duplicates and related episodes to avoid leakage. Allow multiple relevant shots. Include requests where no suitable shot exists and measure false suggestions separately. Record the model revision, hardware, preprocessing and dataset version with each run.
