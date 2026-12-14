"""Rolling storage for the sole Frigate recording writer. Units are decimal GB."""
import json
import math
import os
import re
import shutil
import sys
import time
from pathlib import Path

GB = 1_000_000_000
SETTINGS = Path("/bootstrap/storage.json")
STATUS = Path("/dev/shm/frigate-recording-limits.json")
ROOT = Path("/media/frigate/recordings")
VOLUME = Path("/storage/frigate-nvr/recordings")
SEGMENT = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}/[0-9]{2}/[^/]+/[0-9]{2}\.[0-9]{2}\.mp4")


def read_policy():
    try:
        doc = json.loads(SETTINGS.read_text())
    except FileNotFoundError:
        return None
    if "limits" not in doc:
        return None
    p = doc["limits"]
    if (type(p["enabled"]) is not bool or type(p["hours"]) is not int
            or not 1 <= p["hours"] <= 8760 or type(p["reserve"]) is not int
            or not 1 <= p["reserve"] <= 1_000_000
            or type(p["capacity"]) not in (int, float)
            or not 0.01 <= p["capacity"] <= 1_000_000):
        raise ValueError("Invalid recording limits")
    return p if p["enabled"] else None


POLICY = read_policy()


def apply_window(record):
    if POLICY:
        days = POLICY["hours"] / 24
        record.continuous.days = days
        record.motion.days = days
        for group in (record.alerts, record.detections):
            group.retain.days = min(group.retain.days, days)
        record.expire_interval = min(record.expire_interval, 5)


class Blocked(Exception):
    pass


def free_bytes():
    return shutil.disk_usage(ROOT).free


def verify_root():
    if ROOT.resolve(strict=True) != VOLUME or not ROOT.is_dir():
        raise Blocked("Recording volume unavailable")


def checked_path(name):
    path = Path(name)
    rel = path.relative_to(ROOT)
    if not SEGMENT.fullmatch(rel.as_posix()) or path.resolve() != VOLUME / rel:
        raise Blocked("Unexpected recording path")
    return path


class Budget:
    """All calls run synchronously on RecordingMaintainer's single event loop."""

    def __init__(self):
        self.cap = round(POLICY["capacity"] * GB)
        self.reserve = POLICY["reserve"] * GB
        self.measured = False
        self.used = 0
        self.cache = {}
        self.next_check = 0
        self.last_error = ""
        self.error_until = 0
        self.rotated = 0

    def measure(self):
        # Frigate writes immutable segments in hourly camera directories.
        # Only re-stat segments in changed directories. This also accounts for
        # native expiry and files that have not reached the index yet.
        self.measured = False
        verify_root()
        current = {}
        def fail(exc):
            raise exc
        for base, dirs, files in os.walk(ROOT, onerror=fail, followlinks=False):
            if any(os.path.islink(os.path.join(base, d)) for d in dirs):
                raise Blocked("Unexpected link in recordings")
            if not files:
                continue
            info = os.stat(base)
            stamp = (info.st_dev, info.st_ino, info.st_mtime_ns)
            old = self.cache.get(base)
            if old and old[0] == stamp:
                current[base] = old
                continue
            total = 0
            for name in files:
                if name.endswith(".mp4"):
                    path = Path(base, name)
                    if path.is_symlink():
                        raise Blocked("Unexpected link in recordings")
                    total += path.stat().st_size
            current[base] = (stamp, total)
        self.measured = True
        self.cache = current
        self.used = sum(entry[1] for entry in current.values())

    def make_room(self, incoming):
        from frigate.models import Event, Recordings
        if not self.measured:
            self.measure()
        if incoming > self.cap:
            raise Blocked("A single segment exceeds the video limit")
        verify_root()
        # Leave room for filesystem allocation rounding on the destination.
        block = os.statvfs(ROOT).f_frsize or 4096
        required = self.reserve + math.ceil(incoming / block) * block
        if self.used + incoming <= self.cap and free_bytes() >= required:
            return
        self.measure()
        if self.used + free_bytes() < required:
            raise Blocked("Free space reserve unreachable. Check the drive or lower the reserve")
        rows = (Recordings.select(Recordings.id, Recordings.camera, Recordings.path,
                                  Recordings.start_time, Recordings.end_time)
                .order_by(Recordings.start_time, Recordings.id).iterator())
        # Bound work on the capture loop after an unusually large policy change.
        removed = 0
        for row in rows:
            if self.used + incoming <= self.cap and free_bytes() >= required:
                return
            if removed >= 120:
                raise Blocked("Rotating older recordings. Retrying shortly")
            path = checked_path(row.path)
            if path.parent.name != row.camera:
                raise Blocked("Recording index mismatch")
            overlap = ((Event.camera == row.camera)
                       & (Event.start_time < row.end_time)
                       & ((Event.end_time > row.start_time) | Event.end_time.is_null()))
            if Event.select(Event.id).where(overlap & (Event.retain_indefinitely == True)).exists():
                continue
            try:
                info = path.stat()
                if info.st_nlink != 1 or not path.is_file():
                    raise Blocked("Unexpected recording file")
                path.unlink()
            except FileNotFoundError:
                # Native age cleanup can expire a candidate concurrently.
                self.measure()
                continue
            self.used -= info.st_size
            self.cache.pop(str(path.parent), None)
            removed += 1
            self.rotated += 1
            Recordings.delete().where(Recordings.id == row.id).execute()
            Event.update(has_clip=False).where(overlap & (Event.has_clip == True)).execute()
        if self.used + incoming > self.cap or free_bytes() < required:
            raise Blocked("No eligible recordings to rotate. Check limits and free space")

    def report(self, error=None):
        if error:
            self.last_error = str(error) if isinstance(error, Blocked) else "Cannot check or write recording storage"
            self.error_until = time.monotonic() + 30
        try:
            free = free_bytes()
        except OSError:
            free = 0
        doc = dict(at=time.monotonic(), used=self.used, free=free,
                   rotated=self.rotated, error=self.last_error if time.monotonic() < self.error_until else "")
        tmp = STATUS.with_suffix(".tmp")
        tmp.write_text(json.dumps(doc))
        os.replace(tmp, STATUS)

    def tick(self):
        if time.monotonic() < self.next_check:
            return
        self.next_check = time.monotonic() + 10
        try:
            self.measure()
            self.make_room(0)
        except Exception as exc:
            self.report(exc)
        else:
            self.report()

    def commit(self, staged, destination):
        # Faststart remux has finished in scratch space. No await between the
        # byte check and publication, even with multiple cameras recording.
        try:
            path = checked_path(destination)
            length = os.stat(staged).st_size
            if not length:
                raise Blocked("Empty recording segment")
            self.make_room(length)
            with open(staged, "rb") as src, path.open("xb") as dst:
                try:
                    shutil.copyfileobj(src, dst, 1024 * 1024)
                    dst.flush()
                except BaseException:
                    path.unlink(missing_ok=True)
                    raise
            self.used += length
            self.cache.pop(str(path.parent), None)
        except Exception as exc:
            self.report(exc)
            raise
        self.report()


def health():
    try:
        s = json.loads(STATUS.read_text())
        if not 0 <= time.monotonic() - s["at"] <= 90:
            raise ValueError()
        if s["error"]:
            print(s["error"])
            return 1
        print(f"{s['used']/GB:.3f} / {POLICY['capacity']} GB · {POLICY['hours']} h · "
              f"{s['free']/GB:.2f} GB free (min {POLICY['reserve']} GB) · {s['rotated']} rotated")
        return int(s["used"] > round(POLICY["capacity"] * GB) or s["free"] < POLICY["reserve"] * GB)
    except (OSError, ValueError, KeyError, TypeError):
        print("Waiting for a current recording storage check")
        return 1


if __name__ == "__main__":
    sys.exit(health())
