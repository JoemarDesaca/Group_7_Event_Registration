from __future__ import annotations

import shutil
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / "Submission_Package"
PROJECT = PACKAGE / "Laravel_Project"
EVIDENCE = PACKAGE / "Documentation_Evidence"


def ignore_for_project(directory: str, names: list[str]) -> set[str]:
    path = Path(directory)
    ignored = {
        ".git",
        ".env",
        ".mcp.json",
        ".agents",
        ".codex",
        "vendor",
        "node_modules",
        "Submission_Package",
        "Documentation_Evidence",
        "Submission_Documentation.pdf",
        "Submission_Package.zip",
    }
    if path == ROOT:
        ignored |= {"storage", "README.md"}
    if path == ROOT / "database":
        ignored.add("database.sqlite")
    if path == ROOT / "public":
        ignored |= {"build", "hot", "storage"}
    if path == ROOT / "bootstrap" / "cache":
        ignored |= {name for name in names if name != ".gitignore"}
    if path == ROOT / "storage":
        ignored |= {name for name in names if name != ".gitignore"}
    return {name for name in names if name in ignored}


def main() -> None:
    shutil.copytree(ROOT, PROJECT, dirs_exist_ok=True, ignore=ignore_for_project)
    (EVIDENCE / "screenshots").mkdir(parents=True, exist_ok=True)
    (EVIDENCE / "diagrams").mkdir(parents=True, exist_ok=True)
    (EVIDENCE / "test-results").mkdir(parents=True, exist_ok=True)
    shutil.copy2(ROOT / "Documentation_Evidence" / "Screenshot_Inventory.md", EVIDENCE / "Screenshot_Inventory.md")
    shutil.copy2(ROOT / "Documentation_Evidence" / "test-results" / "pest-run.txt", EVIDENCE / "test-results" / "pest-run.txt")
    shutil.copy2(ROOT / "Documentation_Evidence" / "diagrams" / "class-diagram.png", EVIDENCE / "diagrams" / "class-diagram.png")
    shutil.copy2(ROOT / "Documentation_Evidence" / "diagrams" / "erd.png", EVIDENCE / "diagrams" / "erd.png")
    shutil.copy2(ROOT / "docs" / "diagrams" / "class-diagram.mmd", EVIDENCE / "diagrams" / "class-diagram.mmd")
    shutil.copy2(ROOT / "docs" / "diagrams" / "erd.mmd", EVIDENCE / "diagrams" / "erd.mmd")
    alternates = EVIDENCE / "diagrams" / "original-source-alternates"
    alternates.mkdir(parents=True, exist_ok=True)
    for name in ("class-diagram-simple.mmd", "erd-simple.mmd"):
        shutil.copy2(ROOT / "Documentation_Evidence" / name, alternates / name)
    for shot in (ROOT / "Documentation_Evidence" / "screenshots").glob("*.png"):
        shutil.copy2(shot, EVIDENCE / "screenshots" / shot.name)

    archive_path = ROOT / "Submission_Package.zip"
    already_compressed = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico", ".woff", ".woff2", ".ttf", ".eot", ".mp4", ".mp3", ".pdf"}
    with zipfile.ZipFile(archive_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=1) as archive:
        for item in PACKAGE.rglob("*"):
            if item.is_file():
                file_compression = zipfile.ZIP_STORED if item.suffix.lower() in already_compressed else zipfile.ZIP_DEFLATED
                archive.write(item, item.relative_to(PACKAGE.parent), compress_type=file_compression, compresslevel=1)
    print(f"Packaged source at {PROJECT}")
    print(f"Created {archive_path}")


if __name__ == "__main__":
    main()
