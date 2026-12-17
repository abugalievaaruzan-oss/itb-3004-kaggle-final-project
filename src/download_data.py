"""Download the SDSS17 Stellar Classification dataset from Kaggle into ./data/.
Alternative: download archive.zip from the Kaggle page and unzip it into data/.
"""
import shutil
from pathlib import Path
import kagglehub

DATASET = "fedesoriano/stellar-classification-dataset-sdss17"
DATA_DIR = Path(__file__).resolve().parent.parent / "data"

def main():
    DATA_DIR.mkdir(exist_ok=True)
    path = Path(kagglehub.dataset_download(DATASET))
    for f in path.glob("*.csv"):
        shutil.copy(f, DATA_DIR / f.name)
        print(f"Saved {DATA_DIR / f.name}")

if __name__ == "__main__":
    main()
