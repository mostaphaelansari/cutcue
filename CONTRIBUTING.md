# Contributing to CutCue

Start with a small reproducible problem. A retrieval example should include the query, language, acceptable shot IDs and the observed ranking. Use synthetic labels or media you have permission to share.

## Local checks

In a Python 3.10+ virtual environment, run the same checks as CI.

```sh
python -m pip install -e . ruff==0.15.1
ruff check .
ruff format --check .
python -m unittest discover -v
cutcue eval examples/cuts.jsonl examples/queries.jsonl
```

## Add a retrieval method

Keep the caption baseline reproducible. A ranker receives catalog rows and returns a callable that maps a query to a list of (score, cut) pairs in descending score order. Return an empty list if no candidate qualifies. Evaluation labels belong only in the evaluator.

Use a feature branch and add a regression test. Include the commands you ran and describe any changed rankings. Document new dependencies and model licenses. Keep large models, private data, media and credentials out of Git.
