import csv
from app.ml import catalog

def test_missing_and_valid(tmp_path,monkeypatch):
    monkeypatch.setattr(catalog,"ROOT",tmp_path)
    assert not catalog.inspect_dataset("paysim")["available"]
    with (tmp_path/"paysim.csv").open("w",newline="") as f:
        writer=csv.writer(f)
        writer.writerow(["step","amount","oldbalanceOrg","oldbalanceDest","isFraud"])
        writer.writerows([[1,10,20,0,0],[2,100,100,0,1]])
    audit=catalog.inspect_dataset("paysim")
    assert audit["valid"] and audit["rows"]==2 and audit["fraud_rows"]==1
    assert len(audit["sha256"])==64
