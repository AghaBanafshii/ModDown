import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZipFile

from scripts.build_modpack_zip import build_archive


class DownloadResponse:
    def __init__(self, data):
        self.data = data
        self.offset = 0

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return None

    def read(self, size=-1):
        if self.offset >= len(self.data):
            return b""
        end = len(self.data) if size < 0 else self.offset + size
        chunk = self.data[self.offset:end]
        self.offset = end
        return chunk


class BuildModpackZipTests(unittest.TestCase):
    def test_builds_zip_with_mod_files_and_overrides(self):
        mod = b"example mod bytes"
        index = {
            "name": "Example Pack",
            "versionId": "1.0",
            "dependencies": {"minecraft": "1.21.1", "fabric-loader": "0.16.0"},
            "files": [
                {
                    "path": "mods/example.jar",
                    "downloads": ["https://example.invalid/example.jar"],
                    "fileSize": len(mod),
                    "hashes": {"sha1": hashlib.sha1(mod).hexdigest()},
                },
                {
                    "path": "mods/server-only.jar",
                    "downloads": ["https://example.invalid/server-only.jar"],
                    "fileSize": 0,
                    "hashes": {"sha1": hashlib.sha1(b"").hexdigest()},
                    "env": {"client": "unsupported"},
                },
            ],
        }

        with tempfile.TemporaryDirectory() as temporary_directory:
            pack = Path(temporary_directory) / "example.mrpack"
            with ZipFile(pack, "w") as archive:
                archive.writestr("modrinth.index.json", json.dumps(index))
                archive.writestr("overrides/config/settings.json", '{"enabled": true}')
                archive.writestr("client-overrides/resourcepacks/example.zip", b"resource pack")

            def fake_urlopen(request, timeout):
                return DownloadResponse(mod)

            with patch("scripts.build_modpack_zip.urlopen", side_effect=fake_urlopen):
                output = build_archive(pack)

            with ZipFile(output) as archive:
                self.assertEqual(archive.read("mods/example.jar"), mod)
                self.assertEqual(archive.read("config/settings.json"), b'{"enabled": true}')
                self.assertEqual(archive.read("resourcepacks/example.zip"), b"resource pack")
                self.assertNotIn("mods/server-only.jar", archive.namelist())
                self.assertIn("MODPACK-INFO.txt", archive.namelist())

    def test_rejects_paths_escaping_archive_root(self):
        index = {
            "files": [
                {
                    "path": "../outside.jar",
                    "downloads": ["https://example.invalid/outside.jar"],
                    "fileSize": 0,
                    "hashes": {"sha1": hashlib.sha1(b"").hexdigest()},
                }
            ]
        }
        with tempfile.TemporaryDirectory() as temporary_directory:
            pack = Path(temporary_directory) / "unsafe.mrpack"
            with ZipFile(pack, "w") as archive:
                archive.writestr("modrinth.index.json", json.dumps(index))
            with self.assertRaises(ValueError):
                build_archive(pack)


if __name__ == "__main__":
    unittest.main()
