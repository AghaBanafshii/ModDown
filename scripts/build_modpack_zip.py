#!/usr/bin/env python3
import concurrent.futures
import hashlib
import json
from pathlib import Path, PurePosixPath
import shutil
import stat
import sys
import tempfile
from urllib.request import Request, urlopen
from zipfile import ZIP_DEFLATED, ZipFile


def safe_relative_path(value):
    if "\\" in value or ":" in value:
        raise ValueError(f"Unsafe path in modpack: {value}")
    path = PurePosixPath(value)
    if path.is_absolute() or not path.parts or any(part in ("", ".", "..") for part in path.parts):
        raise ValueError(f"Unsafe path in modpack: {value}")
    return Path(*path.parts)


def download_file(item, root):
    relative_path = safe_relative_path(item["path"])
    hashes = item.get("hashes", {})
    algorithms = {name: hashlib.new(name) for name in ("sha1", "sha512") if name in hashes}
    if not algorithms:
        raise ValueError(f"No supported checksum for {item['path']}")

    urls = item.get("downloads", [])
    if not urls:
        raise ValueError(f"No download URLs for {item['path']}")

    destination = root / relative_path
    destination.parent.mkdir(parents=True, exist_ok=True)
    errors = []
    for url in urls:
        temporary_path = None
        try:
            request = Request(url, headers={"User-Agent": "ModDown modpack exporter"})
            with urlopen(request, timeout=120) as response, tempfile.NamedTemporaryFile(
                dir=destination.parent, delete=False
            ) as output:
                temporary_path = Path(output.name)
                size = 0
                while chunk := response.read(1024 * 1024):
                    size += len(chunk)
                    output.write(chunk)
                    for digest in algorithms.values():
                        digest.update(chunk)

            if size != item.get("fileSize"):
                raise ValueError(f"Size mismatch for {item['path']}: got {size}, expected {item.get('fileSize')}")
            for name, digest in algorithms.items():
                if digest.hexdigest().lower() != hashes[name].lower():
                    raise ValueError(f"{name} checksum mismatch for {item['path']}")

            temporary_path.replace(destination)
            return relative_path.as_posix()
        except Exception as error:
            errors.append(f"{url}: {error}")
            if temporary_path:
                temporary_path.unlink(missing_ok=True)

    raise RuntimeError(f"Could not download {item['path']}: {'; '.join(errors)}")


def copy_overrides(pack, root):
    with ZipFile(pack) as archive:
        for prefix in ("overrides/", "client-overrides/"):
            for entry in archive.infolist():
                if not entry.filename.startswith(prefix) or entry.is_dir():
                    continue
                relative_path = safe_relative_path(entry.filename[len(prefix):])
                if stat.S_ISLNK(entry.external_attr >> 16):
                    raise ValueError(f"Symlink in modpack overrides is not supported: {entry.filename}")
                destination = root / relative_path
                destination.parent.mkdir(parents=True, exist_ok=True)
                with archive.open(entry) as source, destination.open("wb") as target:
                    shutil.copyfileobj(source, target)


def build_archive(pack):
    pack = Path(pack)
    with ZipFile(pack) as archive:
        index = json.loads(archive.read("modrinth.index.json"))

    files = [
        item
        for item in index.get("files", [])
        if item.get("env", {}).get("client", "required") != "unsupported"
    ]
    paths = [safe_relative_path(item["path"]).as_posix() for item in files]
    if len(paths) != len(set(paths)):
        raise ValueError("Modrinth index contains duplicate file paths")

    output = pack.with_name(f"{pack.stem}-full.zip")
    with tempfile.TemporaryDirectory() as temporary_directory:
        root = Path(temporary_directory)
        with concurrent.futures.ThreadPoolExecutor(max_workers=8) as executor:
            futures = [executor.submit(download_file, item, root) for item in files]
            for future in concurrent.futures.as_completed(futures):
                print(f"Downloaded {future.result()}")

        copy_overrides(pack, root)
        dependencies = index.get("dependencies", {})
        loader = next(
            (f"{name} {version}" for name, version in dependencies.items() if name.endswith("-loader")),
            "loader not specified",
        )
        (root / "MODPACK-INFO.txt").write_text(
            f"{index.get('name', pack.stem)} {index.get('versionId', '')}\n"
            f"Minecraft {dependencies.get('minecraft', 'version not specified')}; {loader}\n"
            "Extract these files into a Minecraft instance with the matching loader installed.\n",
            encoding="utf-8",
        )

        with ZipFile(output, "w", ZIP_DEFLATED, compresslevel=1) as result:
            for path in sorted(root.rglob("*")):
                if path.is_file():
                    result.write(path, path.relative_to(root).as_posix())

    print(f"Created {output} ({output.stat().st_size} bytes)")
    return output


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: build_modpack_zip.py <file.mrpack>")
    build_archive(sys.argv[1])
