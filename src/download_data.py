from pathlib import Path
import requests

URL = "https://raw.githubusercontent.com/IBM/telco-customer-churn-on-icp4d/master/data/Telco-Customer-Churn.csv"
OUTPUT = Path("data/raw/Telco-Customer-Churn.csv")


def main() -> None:
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    response = requests.get(URL, timeout=30)
    response.raise_for_status()
    OUTPUT.write_bytes(response.content)
    print(f"Downloaded {len(response.content):,} bytes to {OUTPUT}")


if __name__ == "__main__":
    main()
