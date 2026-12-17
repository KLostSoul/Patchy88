"""Package the verified v1.0.2 delta after testing both Windows decoders."""
from pathlib import Path
import hashlib
import json
import os
import re
import argparse
import sys
import subprocess
import shutil
from tempfile import TemporaryDirectory
from uuid import uuid4
from zipfile import ZipFile, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[2]
PACKAGE = ROOT / "patchyPCE"
ASSETS = PACKAGE / "assets"
FINAL = "Valis-Korean-v1.0.2"
TARGET = ROOT / "outputs" / f"{FINAL}.bin"
sys.path.insert(0, str(ROOT / "tools"))
import patch as disc


def hashes(path):
    md5 = hashlib.md5()
    sha256 = hashlib.sha256()
    with path.open("rb") as stream:
        while chunk := stream.read(1024 * 1024):
            md5.update(chunk)
            sha256.update(chunk)
    return {"md5": md5.hexdigest(), "sha256": sha256.hexdigest()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--original", type=Path)
    args = parser.parse_args()
    original = args.original or disc.find_original()
    media, layout = disc.original_disc(original)
    if disc.cue_layout(TARGET.with_suffix(".cue")) != layout:
        raise ValueError("Final CUE layout differs from original")
    disc.WORK.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=disc.WORK, prefix="patchypce-") as staging:
        work = Path(staging)
        source = media[0][0]
        if len(media) > 1:
            source = work / "original.bin"
            with source.open("xb") as merged:
                for path, _ in media:
                    with path.open("rb") as part:
                        shutil.copyfileobj(part, merged, disc.CHUNK_SIZE)
        package(source, work)


def package(original, work):
    manifest_path = ASSETS / "Valis-Korean.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    source = manifest["source"]["Japanese"]["bin"]
    target = manifest["target"]["Japanese"]["bin"]
    actual_source = hashes(original)
    if any(source[key] != value for key, value in actual_source.items()):
        raise ValueError("Original image does not match the supported release")
    if original.stat().st_size != TARGET.stat().st_size:
        raise ValueError("Disc sizes differ")
    if target["filename"] != manifest["name"] + ".bin" or manifest["extras"][0]["filename"] != manifest["name"] + ".cue":
        raise ValueError("The release BIN and CUE names must match the manifest")
    cue = ASSETS / "extras" / manifest["extras"][0]["filename"]
    cue_lines = cue.read_text(encoding="ascii").splitlines()
    build_lines = TARGET.with_suffix(".cue").read_text(encoding="utf-8-sig").splitlines()
    if cue_lines[0] != f'FILE "{target["filename"]}" BINARY' or build_lines[0] != f'FILE "{TARGET.name}" BINARY' or cue_lines[1:] != build_lines[1:]:
        raise ValueError("Track modes or index positions differ")
    if hashes(cue)["sha256"] != manifest["extras"][0]["sha256"]:
        raise ValueError("Packaged CUE checksum differs")

    decoders = (ASSETS / "xdelta3.exe", ASSETS / "xdelta3-x64.exe")
    for decoder, key in zip(decoders, ("xdelta3_sha256", "xdelta3_x64_sha256")):
        if hashes(decoder)["sha256"] != manifest[key]:
            raise ValueError(f"Unexpected decoder: {decoder.name}")

    target_hashes = hashes(TARGET)
    if target_hashes["sha256"] != disc.RELEASE_SHA256:
        raise ValueError("Expected the verified v1.0.2 release BIN")
    target.update(target_hashes, size=TARGET.stat().st_size)
    patch_path = ASSETS / source["patch"]
    archive = ROOT / "PatchyPCE-Valis-Korean-v102.zip"
    readme = PACKAGE / "README.md"
    patch = work / patch_path.name
    shutil.copyfile(TARGET.with_suffix(".xdelta"), patch)
    source["patch_sha256"] = hashes(patch)["sha256"]
    output = work / target["filename"]
    for decoder in decoders:
        subprocess.run([decoder, "-d", "-D", "-s", original, patch, output], check=True)
        if hashes(output) != target_hashes:
            raise ValueError(f"Decoded output mismatch: {decoder.name}")
        output.unlink()
        print(f"Verified {decoder.name}", flush=True)
    staged_manifest = work / manifest_path.name
    staged_manifest.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    staged_readme = work / readme.name
    text = readme.read_text(encoding="utf-8")
    text, count = re.subn(
        r"(?m)^(\| 한글판 통합 BIN \| [^\n]+?\| `)[0-9a-f]{64}(` \|)$",
        lambda match: match[1] + target_hashes["sha256"] + match[2],
        text,
    )
    if count != 1:
        raise ValueError("Missing Korean build hash row")
    staged_readme.write_text(text, encoding="utf-8")
    replacements = {patch_path: patch, manifest_path: staged_manifest, readme: staged_readme}
    zip_path = work / archive.name
    with ZipFile(zip_path, "w", ZIP_DEFLATED) as bundle:
        for item in sorted(PACKAGE.rglob("*")):
            if not item.is_relative_to(PACKAGE / "src") and item.is_file():
                bundle.write(replacements.get(item, item), item.relative_to(ROOT).as_posix())
    with ZipFile(zip_path) as bundle:
        if bundle.testzip() is not None:
            raise ValueError("Distribution archive failed CRC validation")
    # Publish with the destination directory's ACL, not the private staging ACL.
    replacements[archive] = zip_path
    for destination, staged in replacements.items():
        pending = destination.with_name(f".publish-{uuid4().hex}")
        try:
            with staged.open("rb") as src, pending.open("xb") as dst:
                shutil.copyfileobj(src, dst, disc.CHUNK_SIZE)
            os.replace(pending, destination)
        finally:
            pending.unlink(missing_ok=True)
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()

