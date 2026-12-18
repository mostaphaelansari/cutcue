# CutCue

**Find the shot you remember in a Shotcut project.** Search clip labels and jump straight to the source file and time range. Everything runs locally with Python 3.10+.

[![CI](https://github.com/mostaphaelansari/cutcue/actions/workflows/ci.yml/badge.svg)](https://github.com/mostaphaelansari/cutcue/actions/workflows/ci.yml) · [Apache 2.0](LICENSE) · [Roadmap](ROADMAP.md)

## Try it in a minute

```sh
git clone https://github.com/mostaphaelansari/cutcue.git
cd cutcue
python -m cutcue search examples/cuts.jsonl "cargo ship"
```

The first match is a five-second shot at the start of the source file.

```text
s001  0.524  harbor.mp4  0.00–5.00s  Cargo ship leaving the port at sunrise
```

The example contains six fictional cuts. No footage, accounts, packages or model downloads are required. To install the optional `cutcue` command inside a virtual environment, run `python -m pip install -e .`.

## Search your own project

```sh
mkdir private
python -m cutcue import-mlt "episode.mlt" private/cuts.jsonl
python -m cutcue search private/cuts.jsonl "night market"
```

Use a trusted local project with a simple, normal-speed video track. For multiple tracks, select a playlist by ID with `--track playlist0`. The importer reads labels from `shotcut:caption` and falls back to filenames. Give your clips descriptive labels for better results.

- **Time ranges** refer to the original source. The JSONL catalog also stores timeline positions. Frame ranges include the start and exclude the end.
- **Limitations** include transitions, nested sequences, retimed clips and ambiguous duplicate filenames. The importer keeps only basenames. Existing output files are never overwritten.
- **Privacy** stays in your hands. Catalogs may contain sensitive captions and filenames. Keep personal data under `private/`, which Git ignores.

## Where caption search fails

```sh
python -m cutcue search examples/cuts.jsonl "قطار داخل للمحطة"
python -m cutcue search examples/cuts.jsonl "train at the station"
python -m cutcue eval examples/cuts.jsonl examples/queries.jsonl
```

Both queries describe the same shot. Only the first finds the intended Darija label. The baseline scores word and character overlap using TF-IDF and cosine similarity. It cannot translate or see the footage. Cross-language retrieval and visual search are [planned experiments](ROADMAP.md).

The example returns **5/6 Hit@3** and **0.833 MRR**. These are fixture checks on six hand-written queries. Hit@3 counts queries with an acceptable shot among the first three matches. Mean reciprocal rank rewards placing it nearer the top. Add `--details private/results.jsonl` to inspect failures.

## Development

Run `python -m unittest discover -v` from the repository root. See [CONTRIBUTING.md](CONTRIBUTING.md) for code checks and a guide to adding retrieval methods.
