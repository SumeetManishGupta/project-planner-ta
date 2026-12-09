import json
from pathlib import Path
from threading import RLock
from contextlib import contextmanager
import os
import tempfile


class JSONStorage:

    _lock = RLock()

    def __init__(self, file_path: Path):
        self.file_path = Path(file_path)

        self.file_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        with self._lock:
            if not self.file_path.exists():
                self._initialize()

    def _initialize(self) -> None:
        initial_data = {
            "users": {},
            "teams": {},
            "boards": {},
            "tasks": {}
        }

        self._write(initial_data)

    def read(self) -> dict:
        with self._lock:
            with self.file_path.open(
                "r", encoding="utf-8"
            ) as file:
                return json.load(file)


    def _write(self, data: dict) -> None:
        temp_path = None

        try:
            with tempfile.NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                dir=self.file_path.parent,
                delete=False
            ) as temp_file:

                temp_path = Path(temp_file.name)

                json.dump(data, temp_file, indent=4)

                temp_file.flush()
                os.fsync(temp_file.fileno())

            os.replace(temp_path, self.file_path)

        finally:
            if temp_path is not None:
                temp_path.unlink(missing_ok=True)

    @contextmanager
    def transaction(self):
        with self._lock:
            data = self.read()

            yield data

            self._write(data)