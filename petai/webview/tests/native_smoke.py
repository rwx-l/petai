"""Run this module in a dedicated desktop session or via xvfb-run."""

import time
from pathlib import Path
from tempfile import TemporaryDirectory

from petai_view.desktop import launch

from .support import Fixture


def main():
    results = []
    stage = ["waiting for GTK"]

    def verify(window):
        try:
            if not window.events.shown.wait(40):
                return
            stage.append("waiting for WebKit")
            if not window.events.loaded.wait(25):
                return
            stage.append("waiting for React and session data")
            for _ in range(120):
                if window.evaluate_js('document.querySelectorAll(".turn").length') == 3:
                    break
                time.sleep(0.1)
            else:
                stage.append(
                    window.evaluate_js("""({
                    ready: document.readyState,
                    bridge: typeof window.pywebview?.api?.invoke,
                    shell: !!document.querySelector("nav"),
                    error: !!document.querySelector("[role=alert]"),
                    turns: document.querySelectorAll(".turn").length
                })""")
                )
                return
            stage.append("checking navigation policy")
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
        raise SystemExit(f"Native window check failed at {stage!r}, got {results!r}")


if __name__ == "__main__":
    main()
