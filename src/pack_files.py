"""File rules shared by the two offline installers."""
import os
import stat

EXECUTABLE = {
    "pstack-poteto-mode/scripts/watch-pr/watch-pr",
    "pstack-poteto-mode/scripts/worktree-audit.sh",
    "pstack-show-me-your-work/scripts/log.sh",
    "pstack-statechart/scripts/statechart",
}


def plain(path):
    info = path.lstat()
    if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
        raise ValueError(f"Link or junction is not managed: {path}")
    if not (stat.S_ISREG(info.st_mode) or stat.S_ISDIR(info.st_mode)):
        raise ValueError(f"Unsupported entry: {path}")
    return stat.S_ISDIR(info.st_mode)


def download_metadata(path):
    if path.name in {".DS_Store", "Thumbs.db", "desktop.ini"}:
        return not plain(path)
    if path.name.startswith("._") and not plain(path):
        with path.open("rb") as file:
            return file.read(4) == b"\x00\x05\x16\x07"
    return False


def missing_permissions(skills, selected=None):
    if os.name == "nt":
        return []
    paths = (skills / name for name in sorted(EXECUTABLE)
             if selected is None or name.startswith(selected + "/"))
    return [path for path in paths if path.is_file() and not path.stat().st_mode & stat.S_IXUSR]
