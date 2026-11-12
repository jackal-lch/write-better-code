"""Keep native checks cancellable when the host kills its command-hook process.

Only Python hook workers are started here. No coding-agent session is started or
controlled. A private pipe carries parent lifetime, never a retained PID.
"""
import _thread
import json
import os
from pathlib import Path
import select
import subprocess
import sys
import threading

from .common import require


class ParentLease:
    def __init__(self, descriptor):
        self.descriptor = descriptor
        self.lost = threading.Event()
        self.done = threading.Event()
        self.lock = threading.Lock()
        self.sent = False
        self.thread = threading.Thread(target=self.watch, daemon=True)

    def interrupt(self):
        # The lifetime watcher and the native tombstone watcher must not interrupt
        # cleanup twice. One event owns one shared interruption latch.
        with self.lock:
            if self.sent:
                return
            self.sent = True
        _thread.interrupt_main()

    def watch(self):
        while not self.done.is_set():
            ready, _, _ = select.select([self.descriptor], [], [], 0.05)
            if ready and not os.read(self.descriptor, 1):
                self.lost.set()
                self.interrupt()
                return

    def start(self):
        os.fstat(self.descriptor)
        self.thread.start()

    def close(self):
        self.done.set()
        if self.thread.ident is not None:
            self.thread.join()
        os.close(self.descriptor)


def dispatch(arguments, raw, *, worker=None):
    """Run one hook in its own session and keep its parent-lifetime pipe open."""
    reader, writer = os.pipe()
    process = None
    try:
        module = worker or Path(__file__).with_name("codex.py")
        process = subprocess.Popen(
            [sys.executable, "-I", str(module), *arguments, "--parent-fd", str(reader)],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            start_new_session=True, pass_fds=(reader,))
        os.close(reader)
        reader = None
        try:
            stdout, stderr = process.communicate(raw)
        except KeyboardInterrupt:
            # Normal termination requests close the same pipe. If the host uses
            # SIGKILL, the kernel closes it without this handler's involvement.
            os.close(writer)
            writer = None
            process.communicate(timeout=8)
            raise
        require(process.returncode == 0, "Native WBC worker failed; current evidence is incomplete")
        value = json.loads(stdout)
        require(isinstance(value, dict), "Native WBC worker returned an invalid result")
        return value
    finally:
        if reader is not None:
            os.close(reader)
        if writer is not None:
            os.close(writer)
        if process is not None and process.poll() is None:
            # This is our current child, not a PID loaded from evidence. The
            # lifetime pipe has already requested the existing core cleanup.
            try:
                process.wait(timeout=8)
            except subprocess.TimeoutExpired:
                process.terminate()
                process.wait(timeout=5)
