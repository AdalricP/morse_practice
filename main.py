from __future__ import annotations

from pathlib import Path

from config_loader import load_config
from window import run_window


def main() -> None:
	config_path = Path(__file__).with_name("config.txt")
	config = load_config(config_path)
	run_window(config)


if __name__ == "__main__":
	main()
