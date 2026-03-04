import json
from pathlib import Path

class StorageManager:
    """Manages file storage operations for the pipeline."""
    
    def __init__(self, base_dir: Path):
        self.base_dir = base_dir
        self.output_dir = self.base_dir / "outputs" / "accounts"

    def read_text(self, file_path: Path) -> str:
        with open(file_path, "r", encoding="utf-8") as f:
            return f.read()

    def read_json(self, account_id: str, version: int, filename: str) -> dict:
        path = self.output_dir / account_id / f"v{version}" / filename
        if not path.exists():
            return {}
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)

    def write_json(self, account_id: str, version: int, filename: str, data: dict):
        version_dir = self.output_dir / account_id / f"v{version}"
        version_dir.mkdir(parents=True, exist_ok=True)
        with open(version_dir / filename, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4)

    def write_account_root_json(self, account_id: str, filename: str, data: dict):
        account_dir = self.output_dir / account_id
        account_dir.mkdir(parents=True, exist_ok=True)
        with open(account_dir / filename, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4)
