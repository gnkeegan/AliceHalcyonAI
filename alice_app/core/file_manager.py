from pathlib import Path

def scan_folder(folder_path):
    p = Path(folder_path)
    if not p.exists():
        return []

    return [
        {
            "name": f.name,
            "path": str(f),
            "size_kb": round(f.stat().st_size / 1024, 2)
        }
        for f in p.iterdir() if f.is_file()
    ]

def rename_file(old_path, new_name):
    p = Path(old_path)
    new_path = p.with_name(new_name)
    p.rename(new_path)
    return str(new_path)