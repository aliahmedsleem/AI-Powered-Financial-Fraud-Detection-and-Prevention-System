"""Inspect local datasets without accepting arbitrary paths from HTTP clients."""
import os
import csv
import hashlib
from pathlib import Path

ROOT = Path(os.getenv("FRAUD_DATA_DIR", str(Path(__file__).resolve().parents[3] / "data" / "raw")))
SPECS = {
    "creditcard": ("creditcard.csv", ["Time","Amount",*[f"V{i}" for i in range(1,29)],"Class"], "Class"),
    "paysim": ("paysim.csv", ["step","amount","oldbalanceOrg","oldbalanceDest","isFraud"], "isFraud"),
}

def inspect_dataset(name):
    filename, required, label = SPECS[name]
    path = ROOT / filename
    result = {"name":name,"filename":filename,"available":path.is_file(),"size_bytes":None,"rows":None,"fraud_rows":None,"sha256":None,"valid":False,"error":None}
    if not path.is_file():
        return result
    result["size_bytes"] = path.stat().st_size
    try:
        with path.open("r",encoding="utf-8-sig",newline="") as stream:
            reader = csv.DictReader(stream)
            if not set(required).issubset(reader.fieldnames or []):
                raise ValueError("Required columns missing")
            rows = fraud = 0
            for row in reader:
                if row[label] not in ("0","1"):
                    raise ValueError("Invalid binary label")
                if any(row.get(k) in (None,"") for k in required):
                    raise ValueError("Missing required value")
                rows += 1
                fraud += int(row[label])
            result.update(rows=rows,fraud_rows=fraud,valid=0<fraud<rows)
        digest=hashlib.sha256()
        with path.open("rb") as stream:
            for chunk in iter(lambda:stream.read(1024*1024),b""):
                digest.update(chunk)
        result["sha256"]=digest.hexdigest()
    except (OSError,ValueError,csv.Error,UnicodeError) as exc:
        result["error"]=str(exc)
    return result

def catalog():
    return [{"name":name,"filename":spec[0],"available":(ROOT/spec[0]).is_file()} for name,spec in SPECS.items()]
