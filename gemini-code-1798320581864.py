import json
import shutil
import subprocess
from pathlib import Path

VIDEO_EXTS = {".mp4", ".mkv", ".avi", ".mov", ".webm", ".flv", ".mpg", ".mpeg", ".dat"}


def has_audio_stream(file_path: Path) -> bool:
    """Return True if ffprobe finds at least one audio stream in file_path."""
    cmd = [
        "ffprobe",
        "-v",
        "error",
        "-select_streams",
        "a",
        "-show_entries",
        "stream=index",
        "-of",
        "json",
        str(file_path),
    ]
    result = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if result.returncode != 0:
        return False
    data = json.loads(result.stdout or "{}")
    return len(data.get("streams", [])) > 0


def sort_videos(folder: str, prefix_names: bool = False) -> None:
    base = Path(folder)
    has_dir = base / "has_audio"
    no_dir = base / "no_audio"
    has_dir.mkdir(exist_ok=True)
    no_dir.mkdir(exist_ok=True)

    for item in base.iterdir():
        if not item.is_file() or item.suffix.lower() not in VIDEO_EXTS:
            continue

        audio = has_audio_stream(item)
        target_dir = has_dir if audio else no_dir
        tag = "AUDIO_" if audio else "NOAUDIO_"
        dest_name = f"{tag}{item.name}" if prefix_names else item.name
        dest = target_dir / dest_name

        # Avoid overwriting if a file with the same name already exists
        if dest.exists():
            dest = target_dir / f"{item.stem}_dup{item.suffix}"

        shutil.move(str(item), str(dest))
        print(f"[{'AUDIO' if audio else 'SILENT'}] {item.name} -> {dest.relative_to(base)}")


if __name__ == "__main__":
    target_folder = r"E:\TEMPORARY SORTING\g drive\DEV\anime\1 Hentai and IRL videos gifs and images\videos"
    sort_videos(target_folder, prefix_names=True)