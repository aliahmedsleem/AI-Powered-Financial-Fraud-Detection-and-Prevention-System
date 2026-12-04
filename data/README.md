# Datasets
Download creditcard.csv from https://www.kaggle.com/datasets/mlg-ulb/creditcardfraud and PaySim from https://www.kaggle.com/datasets/ealaxi/paysim1. Store under data/raw locally. Verify terms and record file hashes. Do not commit datasets. Training uses separate feature schemas.

Use exact filenames `data/raw/creditcard.csv` and `data/raw/paysim.csv` (rename the downloaded PaySim CSV locally). Dataset management inspects local files; it does not download them. Set FRAUD_DATA_DIR to override the directory. Inspection is read-only and does not train models.
