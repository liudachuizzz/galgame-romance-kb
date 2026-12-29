"""Copy this skill to a personal Codex skills folder without replacing existing files."""
from pathlib import Path
import os
import shutil
import sys

NAME = "galgame-romance"
SOURCE = Path(__file__).resolve().parent / "skills" / NAME


def install(home):
    destination = home / "skills" / NAME
    if destination.exists() or destination.is_symlink():
        raise FileExistsError(f"已存在，未覆盖 {destination}")
    if not (SOURCE / "SKILL.md").is_file():
        raise FileNotFoundError("请在完整仓库中运行安装脚本。")
    if any(path.is_symlink() for path in [SOURCE, *SOURCE.rglob("*")]):
        raise ValueError("源目录含符号链接，无法作为独立技能复制。")
    return shutil.copytree(SOURCE, destination, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))


if __name__ == "__main__":
    home = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex").expanduser()
    try:
        print("已安装", install(home))
    except (OSError, ValueError) as error:
        sys.exit(str(error))
