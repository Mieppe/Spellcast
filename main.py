from argparse import ArgumentParser
from logs import (
    logDebug,
    logInfo,
    logWarning,
    logError,
    logCritical,
    configure_logger,
)
from renderer import Renderer
from model import ModelStableFluids

GRID_WIDTH = 40
GRID_HEIGHT = 40


class Spellcast:

    def __init__(self):
        self.renderer = Renderer(self, GRID_WIDTH, GRID_HEIGHT)
        self.model = ModelStableFluids(GRID_WIDTH, GRID_HEIGHT)

    def run(self):
        self.renderer.test_renderer()


def main():
    parser = ArgumentParser()
    # parser.add_argument("source_dir")  # positional argument
    parser.add_argument(
        "-c",
        "--log-console-level",
        dest="log_console_level",
        default="info",
        choices=["debug", "info", "warning", "error", "critical"],
    )
    parser.add_argument(
        "-f",
        "--log-file-level",
        dest="log_file_level",
        default="debug",
        choices=["debug", "info", "warning", "error", "critical"],
    )
    args = parser.parse_args()

    configure_logger(
        "Speelcast",
        ".speelcast_logs",
        args.log_console_level,
        args.log_file_level,
    )
    logInfo("Test.")
    service = Spellcast()
    service.run()


if __name__ == "__main__":
    main()
