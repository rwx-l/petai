"""Run this module in a dedicated desktop session or via xvfb-run."""

import time
from pathlib import Path
from tempfile import TemporaryDirectory

from petai_view.desktop import launch

from .support import Fixture


def main():
    results = []

    def verify(window):
        try:
            if not window.events.loaded.wait(20):
                return
            for _ in range(100):
                if window.evaluate_js('document.querySelectorAll(".turn").length') == 3:
                    break
                time.sleep(0.1)
            else:
                return
            window.run_js("window.location.href='data:text/html,untrusted'")
            time.sleep(0.5)
            results.append(window.evaluate_js('document.querySelectorAll(".turn").length'))
        finally:
            window.destroy()

    with TemporaryDirectory() as root:
        fixture = Fixture(Path(root))
        fixture.setup()
        launch(fixture.app, verify)
    if results != [3]:
        raise SystemExit("Native window failed the bridge or navigation check.")


if __name__ == "__main__":
    main()
