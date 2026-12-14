"""Install narrow, version-locked recording hooks in the ephemeral image."""
from hashlib import sha256
from pathlib import Path

from atoll_storage import POLICY, STATUS

ROOT = Path("/opt/frigate/frigate")
ORIGINAL = {
    "config/config.py": "2d35ebfdcaf1ae87b14fbeedcea2705dbc76eb039eb795a61ea632855c899630",
    "record/record.py": "49c1b11f89d4db1438f2607f50873121c6cd4b719ec0884e43005d3544af1a45",
    "record/maintainer.py": "3d21fe2c889ca1e911ff6fe719005c242c62a288e4f1ecac438e157f6b2c4b74",
    "storage.py": "7e4f95ad515f6138ba905473b0536501f02ea4f002b668c6742f9813657ec204",
}

# Preserve config.yml. The native cleanup thread still handles timed expiry,
# review metadata and previews. Only its emergency disk policy is superseded.
PATCHES = {
    "config/config.py": [
        ('        if self.record.export.hwaccel_args == "auto":',
         '        from atoll_storage import apply_window\n'
         '        apply_window(self.record)\n'
         '        if self.record.export.hwaccel_args == "auto":'),
        ('            if camera_config.ffmpeg.hwaccel_args == "auto":',
         '            apply_window(camera_config.record)\n'
         '            if camera_config.ffmpeg.hwaccel_args == "auto":'),
    ],
    "record/record.py": [
        ("from frigate.models import Recordings, ReviewSegment",
         "from frigate.models import Event, Recordings, ReviewSegment"),
        ("models = [ReviewSegment, Recordings]", "models = [ReviewSegment, Recordings, Event]"),
    ],
    "storage.py": [
        ("            if self.check_storage_needs_cleanup():",
         "            from atoll_storage import POLICY\n"
         "            if not POLICY and self.check_storage_needs_cleanup():"),
    ],
    "record/maintainer.py": [
        ("        self.config = config\n",
         "        self.config = config\n"
         "        from atoll_storage import Budget, POLICY\n"
         "        self.budget = Budget() if POLICY else None\n"),
        ("        cache_files = [",
         "        if self.budget:\n"
         "            self.budget.tick()\n"
         "        cache_files = ["),
        ("        file_path = os.path.join(directory, file_name)",
         "        file_path = os.path.join(directory, file_name)\n"
         "        staged = cache_path + '.atoll' if self.budget else file_path"),
        ("                    file_path,\n                    stderr=asyncio.subprocess.PIPE,",
         "                    '-f', 'mp4', staged,\n                    stderr=asyncio.subprocess.PIPE,"),
        ("                rand_id = ",
         "                if self.budget:\n"
         "                    self.budget.commit(staged, file_path)\n"
         "                rand_id = "),
        ("            logger.error(e)\n\n        # clear end_time cache",
         "            logger.error(e)\n"
         "        finally:\n"
         "            if self.budget:\n"
         "                Path(staged).unlink(missing_ok=True)\n\n"
         "        # clear end_time cache"),
    ],
}


def install():
    updates = {}
    for name, patches in PATCHES.items():
        path = ROOT / name
        orig = path.with_suffix(".atoll-original")
        data = (orig if orig.exists() else path).read_bytes()
        if sha256(data).hexdigest() != ORIGINAL[name]:
            raise SystemExit(f"Unsupported Frigate recording code in {name}")
        text = data.decode()
        if POLICY:
            for old, new in patches:
                if text.count(old) != 1:
                    raise SystemExit(f"Recording hook mismatch in {name}: {old!r}")
                text = text.replace(old, new)
        compile(text, str(path), "exec")
        updates[path] = (orig, data, text.encode())
    for path, (orig, data, output) in updates.items():
        if path.read_bytes() != output:
            if not orig.exists():
                orig.write_bytes(data)
            tmp = path.with_suffix(".atoll-tmp")
            tmp.write_bytes(output)
            tmp.replace(path)
    STATUS.unlink(missing_ok=True)


if __name__ == "__main__":
    install()
