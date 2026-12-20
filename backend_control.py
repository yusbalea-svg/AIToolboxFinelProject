"""Start and stop a private Smart Pocket backend on its own SQLite database.

Used by tests that need a fresh database or a backend restart (category seeding), so they never
touch the database of the app the other tests run against. The backend reads its database and
upload folder from SMARTPOCKET_DATABASE_URL / SMARTPOCKET_UPLOAD_DIR.
"""
import os
import socket
from contextlib import closing
import sqlite3
import subprocess
import threading
from pathlib import Path

_STARTUP_COMPLETE = "Uvicorn running on"  # logged after startup (seeding) and once the port is open


class IsolatedBackend:
    def __init__(self, backend_dir: Path, python: Path, work_dir: Path, start_timeout_seconds: float):
        self._backend_dir = backend_dir
        self._python = python
        self._database_file = work_dir / "smartpocket.db"
        self._upload_dir = work_dir / "uploads"
        self._start_timeout = start_timeout_seconds
        self._port = _free_port()
        self._process: subprocess.Popen | None = None
        self._log: list[str] = []

    @property
    def url(self) -> str:
        return f"http://127.0.0.1:{self._port}"

    @property
    def database_file(self) -> Path:
        return self._database_file

    def start(self) -> None:
        """Start uvicorn and wait until it reports that startup (including seeding) is complete."""
        env = {
            **os.environ,
            "SMARTPOCKET_DATABASE_URL": f"sqlite:///{self._database_file.as_posix()}",
            "SMARTPOCKET_UPLOAD_DIR": str(self._upload_dir),
            "PYTHONUNBUFFERED": "1",
        }
        self._log = []
        self._process = subprocess.Popen(
            [str(self._python), "-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", str(self._port)],
            cwd=self._backend_dir,
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        started = threading.Event()
        threading.Thread(target=self._read_output, args=(self._process, started), daemon=True).start()
        if not started.wait(self._start_timeout) or self._process.poll() is not None:
            output = "".join(self._log)
            self.stop()
            raise RuntimeError(f"The isolated backend did not start. Output:\n{output}")

    def stop(self) -> None:
        if self._process and self._process.poll() is None:
            self._process.terminate()
            try:
                self._process.wait(self._start_timeout)
            except subprocess.TimeoutExpired:
                self._process.kill()
                self._process.wait(self._start_timeout)
        self._process = None

    def rename_category(self, current_name: str, new_name: str) -> None:
        """Rename a category directly in the database (state the API cannot create). Backend must be stopped."""
        assert self._process is None, "Stop the backend before changing its database file"
        with closing(sqlite3.connect(self._database_file)) as connection, connection:
            changed = connection.execute(
                "UPDATE categories SET name = ? WHERE name = ?", (new_name, current_name)
            ).rowcount
        assert changed == 1, f"Expected one category named '{current_name}' to rename, found {changed}"

    def _read_output(self, process: subprocess.Popen, started: threading.Event) -> None:
        for line in process.stdout:
            self._log.append(line)
            if _STARTUP_COMPLETE in line:
                started.set()
        started.set()  # the process ended: let start() report the failure


def _free_port() -> int:
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        return probe.getsockname()[1]
