"""Download the public datasets used by the dashboard.

Run from the project root:

    python download_data.py

The raw files are stored in data/raw/. The datasets are:
- Global Superstore transactions (2011-2014), public Kaggle dataset mirrored on GitHub
- Cross-Border Shopping Agent Fulfillment & International Shipping Cost Benchmarks
  (Zenodo record 24944148, CC BY 4.0)
"""

from pathlib import Path
import sys
import urllib.request

ROOT = Path(__file__).resolve().parent
RAW = ROOT / "data" / "raw"

URLS = {
    "superstore.csv": (
        "https://raw.githubusercontent.com/bidhan666/global_superstore/main/superstore.csv"
    ),
    "shipping-benchmarks.csv": (
        "https://zenodo.org/api/records/24944148/files/shipping-benchmarks.csv/content"
    ),
    "fulfillment-benchmarks.csv": (
        "https://zenodo.org/api/records/24944148/files/fulfillment-benchmarks.csv/content"
    ),
}


def download(force: bool = False) -> None:
    RAW.mkdir(parents=True, exist_ok=True)
    for name, url in URLS.items():
        dest = RAW / name
        if dest.exists() and not force:
            print(f"[skip] {name} already exists ({dest.stat().st_size:,} bytes)")
            continue
        print(f"[download] {url}")
        req = urllib.request.Request(url, headers={"User-Agent": "course-project/1.0"})
        with urllib.request.urlopen(req, timeout=120) as resp, open(dest, "wb") as f:
            while True:
                chunk = resp.read(1024 * 256)
                if not chunk:
                    break
                f.write(chunk)
        print(f"[ok] {name}: {dest.stat().st_size:,} bytes")


if __name__ == "__main__":
    download(force="--force" in sys.argv)
