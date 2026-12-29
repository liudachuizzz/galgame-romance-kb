"""Install the writing skills as siblings. Only --update may replace a previous copy."""
import argparse
import os
from pathlib import Path
import shutil
import sys
import tempfile

ROOT = Path(__file__).resolve().parent / "skills"
NAMES = ("emotion-writing", "galgame-romance")


def checked_folder(path):
    """Do not install through a redirected skill or move a linked folder as a backup."""
    if path.is_symlink() or path.resolve() != path:
        raise ValueError(f"目录指向其他位置，未更改 {path}")
    if path.exists() and not path.is_dir():
        raise NotADirectoryError(str(path))
    return path


def install_bundle(home, *, update=False):
    """Validate every source and destination before changing either skill."""
    home = Path(home).expanduser().resolve()
    skills = checked_folder(home / "skills")
    targets = tuple(checked_folder(skills / name) for name in NAMES)
    for target in targets:
        origin = ROOT / target.name
        if origin.resolve() == target:
            raise ValueError("不能用安装目录本身作为安装源。")
        if not (origin / "SKILL.md").is_file():
            raise FileNotFoundError(f"请在完整仓库中安装，缺少 {origin.name}/SKILL.md")
        if origin.is_symlink() or any(p.is_symlink() or p.resolve() != p for p in origin.rglob("*")):
            raise ValueError(f"源目录含链接，未复制 {origin.name}")
        if target.exists() and not update:
            raise FileExistsError(f"已有 {target.name}，未覆盖。需要保留备份并升级时用 --update。")

    existing = [p for p in targets if p.exists()]
    backup_root = checked_folder(home / "skill-backups") if existing else None
    skills.mkdir(parents=True, exist_ok=True)
    backup = None
    with tempfile.TemporaryDirectory(dir=home, prefix=".install-writing-") as tmp:
        stage = Path(tmp)
        for target in targets:
            shutil.copytree(ROOT / target.name, stage / target.name,
                            ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "*.pyo"))
        if existing:
            backup_root.mkdir(exist_ok=True)
            backup = Path(tempfile.mkdtemp(dir=backup_root, prefix="writing-"))
        saved, installed = [], []
        try:
            for target in existing:
                checked_folder(target).rename(backup / target.name)
                saved.append(target)
            for target in targets:
                if target.is_symlink() or target.exists():
                    raise FileExistsError(str(target))
                (stage / target.name).rename(target)
                installed.append(target)
        except BaseException:
            for target in reversed(installed):
                checked_folder(target).rename(stage / target.name)
            for target in reversed(saved):
                (backup / target.name).rename(target)
            raise
    return targets, backup


def install(home):
    """Keep the previous single-path return value for scripts using this module."""
    targets, _ = install_bundle(home)
    return next(p for p in targets if p.name == "galgame-romance")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="安装情感写作总入口和配套专题")
    parser.add_argument("--update", action="store_true", help="备份已有的同名技能并替换为仓库版本")
    args = parser.parse_args()
    config_dir = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex")
    try:
        paths, previous = install_bundle(config_dir, update=args.update)
    except (OSError, ValueError) as error:
        sys.exit(str(error))
    if previous:
        print("升级前的目录已保留在", previous)
    for installed in paths:
        print("已安装", installed)
