# Model artifacts
Generated locally by app.ml.train. No trained artifacts are currently supplied. Never load untrusted joblib files.

## Offline training
From backend, install `pip install -r requirements-ml.txt`, then run `python -m app.ml.train creditcard ../data/raw/creditcard.csv` or `python -m app.ml.train paysim ../data/raw/paysim.csv`. Run only one training process per dataset at a time. PaySim may require substantial RAM and CPU time. The Models screen reads local metrics and artifact presence; it does not deserialize untrusted joblib files or activate inference. No training results are bundled.
