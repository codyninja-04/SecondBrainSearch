import asyncio
import os

from watchdog.events import FileSystemEventHandler
from watchdog.observers import Observer

SUPPORTED = {".md", ".mdx", ".pdf", ".txt"}


class _Handler(FileSystemEventHandler):
    def __init__(self, indexer, notes_dir: str, loop: asyncio.AbstractEventLoop):
        self.indexer = indexer
        self.notes_dir = notes_dir
        self.loop = loop

    def _ok(self, path: str) -> bool:
        return os.path.splitext(path)[1].lower() in SUPPORTED

    def on_created(self, event):
        if not event.is_directory and self._ok(event.src_path):
            asyncio.run_coroutine_threadsafe(
                self.indexer.index_file(event.src_path, self.notes_dir), self.loop
            )

    def on_modified(self, event):
        if not event.is_directory and self._ok(event.src_path):
            asyncio.run_coroutine_threadsafe(
                self.indexer.index_file(event.src_path, self.notes_dir), self.loop
            )

    def on_deleted(self, event):
        if not event.is_directory and self._ok(event.src_path):
            self.indexer.remove_file(event.src_path)


class Watcher:
    def __init__(self, notes_dir: str, indexer):
        self.notes_dir = notes_dir
        self.indexer = indexer
        self.observer = Observer()
        self._running = False

    def start(self):
        if not os.path.isdir(self.notes_dir):
            return
        loop = asyncio.get_event_loop()
        handler = _Handler(self.indexer, self.notes_dir, loop)
        self.observer.schedule(handler, self.notes_dir, recursive=True)
        self.observer.start()
        self._running = True

    def stop(self):
        if self._running:
            self.observer.stop()
            self.observer.join()
            self._running = False

    def is_running(self) -> bool:
        return self._running and self.observer.is_alive()
