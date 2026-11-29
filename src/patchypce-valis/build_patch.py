"""Build the Valis single-BIN xdelta package from the project's two split CUEs."""

import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess


ROOT = Path(__file__).resolve().parents[2]
ORIGINAL = "Mugen Senshi Valis - The Legend of a Fantasm Soldier (Japan)"
FINAL = "Valis-Opening-Middle-Ending-Korean-Ending-Lyrics-Position-Test"
BUILD = ROOT / "build" / "patchyPCE"
PACKAGE = ROOT / "patchyPCE"
ASSETS = PACKAGE / "assets"
SOURCE = ROOT / "tools" / "patchyPCE"
UPSTREAM = ROOT / "tools" / "patchyPCE-upstream"
SECTOR_SIZE = 2352


def hashes(path):
    md5 = hashlib.md5()
    sha256 = hashlib.sha256()
    with path.open("rb") as stream:
        while chunk := stream.read(1024 * 1024):
            md5.update(chunk)
            sha256.update(chunk)
    return {"md5": md5.hexdigest(), "sha256": sha256.hexdigest()}


def merge(cue_path, output):
    """Keep on-disc pregaps and translate each local INDEX to a disc offset."""
    result = [f'FILE "{output.name}" BINARY']
    disc_sectors = 0
    track_count = 0
    track_sectors = 0
    with output.open("xb") as merged:
        for raw in cue_path.read_text(encoding="utf-8-sig").splitlines():
            if not (line := raw.strip()):
                continue
            if re.fullmatch(r"CATALOG 0{13}", line):
                continue
            if match := re.fullmatch(r'FILE "([^"]+)" BINARY', line):
                path = cue_path.parent / match[1]
                disc_sectors += track_sectors
                track_sectors, remainder = divmod(path.stat().st_size, SECTOR_SIZE)
                if remainder or not track_sectors:
                    raise ValueError(f"Invalid raw track size: {path}")
                with path.open("rb") as src:
                    shutil.copyfileobj(src, merged, 1024 * 1024)
            elif match := re.fullmatch(r"TRACK (\d\d) (AUDIO|MODE1/2352)", line):
                track_count += 1
                if int(match[1]) != track_count:
                    raise ValueError(f"Unexpected track number: {line}")
                result.append("  " + line)
            elif match := re.fullmatch(r"INDEX (\d\d) (\d+):(\d\d):(\d\d)", line):
                minute, second, frame = map(int, match.groups()[1:])
                local = (minute * 60 + second) * 75 + frame
                if second >= 60 or frame >= 75 or local >= track_sectors:
                    raise ValueError(f"Invalid index: {line}")
                minute, remain = divmod(disc_sectors + local, 4500)
                second, frame = divmod(remain, 75)
                result.append(f"    INDEX {match[1]} {minute:02}:{second:02}:{frame:02}")
            else:
                raise ValueError(f"Unexpected CUE directive: {line}")
    if track_count != 29:
        raise ValueError(f"Expected 29 tracks, found {track_count}")
    return result


def main():
    BUILD.mkdir(parents=True, exist_ok=True)
    (ASSETS / "patches").mkdir(parents=True, exist_ok=True)
    (ASSETS / "extras").mkdir(exist_ok=True)
    original = BUILD / "Valis-Original.bin"
    korean = BUILD / "Valis-Korean.bin"
    original_cue = merge(ROOT / "img" / ORIGINAL / f"{ORIGINAL}.cue", original)
    korean_cue = merge(ROOT / "build" / FINAL / f"{FINAL}.cue", korean)
    ccd_folder = ROOT / "img" / ORIGINAL.removesuffix(" (Japan)")
    ccd_stem = "Mugen Senshi Valis - Legend of a Fantasm Soldier (Japan)"
    reference_cue = (ccd_folder / f"{ccd_stem}.cue").read_text(encoding="utf-8-sig")
    if original_cue[1:] != korean_cue[1:] or original_cue[1:] != reference_cue.splitlines()[1:]:
        raise ValueError("CUE track modes or index offsets differ")
    original_hashes = hashes(original)
    if original_hashes != hashes(ccd_folder / f"{ccd_stem}.img"):
        raise ValueError("Merged original does not match the existing CloneCD IMG")
    if original.stat().st_size != korean.stat().st_size:
        raise ValueError("Original and final disc sizes differ")
    original.with_suffix(".cue").write_text("\n".join(original_cue) + "\n", encoding="ascii")
    korean.with_suffix(".cue").write_text("\n".join(korean_cue) + "\n", encoding="ascii")
    cue = Path(shutil.copyfile(korean.with_suffix(".cue"), ASSETS / "extras" / "Valis-Korean.cue"))
    decoder_x86 = Path(shutil.copyfile(
        UPSTREAM / "xdelta3-3.2.2-windows-x86" / "xdelta3.exe", ASSETS / "xdelta3.exe"
    ))
    decoder_x64 = Path(shutil.copyfile(
        UPSTREAM / "xdelta3-3.2.2-windows-x86_64" / "xdelta3.exe", ASSETS / "xdelta3-x64.exe"
    ))
    patch = ASSETS / "patches" / "Valis-Korean.xdelta"
    subprocess.run([decoder_x64, "-e", "-D", "-S", "none", "-A", "-s", original, korean, patch], check=True)
    manifest = {
        "name": "Valis-Korean",
        "schema": "patchypce.valis.xdelta",
        "source": {"Japanese": {"bin": {
            **original_hashes,
            "patch": patch.relative_to(ASSETS).as_posix(),
            "patch_sha256": hashes(patch)["sha256"],
        }}},
        "target": {"Japanese": {"bin": {
            **hashes(korean), "filename": korean.name, "size": korean.stat().st_size,
        }}},
        "extras": [{"filename": cue.name, "sha256": hashes(cue)["sha256"], "size": cue.stat().st_size}],
        "xdelta3_sha256": hashes(decoder_x86)["sha256"],
        "xdelta3_x64_sha256": hashes(decoder_x64)["sha256"],
    }
    (ASSETS / "Valis-Korean.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    shutil.copyfile(SOURCE / "LICENSE", PACKAGE / "LICENSE-Patchy88.txt")
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()
