from pathlib import Path

RENAMES = {
    "main_Version2.py": "main.py",
    "storage_Version2.py": "storage.py",
    "ledger_Version2.py": "ledger.py",
    "README_Version2.md": "README.md",
    "Version2.txt": "requirements.txt",
    "hakumadi_truth_engine_Version3.py": "truth_engine.py",
}

root = Path(".")

for old, new in RENAMES.items():
    for file in root.rglob(old):
        print(f"{file}  -->  {file.with_name(new)}")
