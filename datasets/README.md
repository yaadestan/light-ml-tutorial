# datasets/ - offline copies

Small datasets whose licence clearly allows redistribution, copied unmodified so the tutorial works without internet.

The scripts prefer `data/<name>/` (filled by `uv run python code/get_data.py`) and fall back to these folders. Every file is SHA-256 checked against `code/datasets_registry.py`.

| folder | dataset | licence | source |
|---|---|---|---|
| `sms-spam/` | SMS Spam Collection | CC BY 4.0 | https://archive.ics.uci.edu/dataset/228/sms+spam+collection |
| `bike-sharing/` | Bike Sharing (Capital Bikeshare, Washington DC) | CC BY 4.0 | https://archive.ics.uci.edu/dataset/275/bike+sharing+dataset |
| `nab/` | Numenta Anomaly Benchmark (NAB) - realKnownCause + labels | MIT (repository LICENSE.txt, Copyright 2014-2024 Numenta Inc.) | https://github.com/numenta/NAB |
| `abt-buy/` | Abt-Buy product matching benchmark | CC BY 4.0 (as stated on the Leipzig benchmark page) | https://dbs.uni-leipzig.de/research/projects/benchmark-datasets-for-entity-resolution |

Each folder contains a `LICENSE.txt` with the licence statement and the citation. Datasets with unclear or restrictive licences are never stored here; download them with `get_data.py`.
