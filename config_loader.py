from __future__ import annotations
from typing import Dict, Tuple

from pathlib import Path


def _parse_color(value: str) -> Tuple[int, int, int]:
	parts = [p.strip() for p in value.split(",")]
	if len(parts) != 3:
		raise ValueError("BG_COLOR must be in R,G,B format")
	try:
		return tuple(int(p) for p in parts)  # type: ignore[return-value]
	except ValueError as exc:
		raise ValueError("BG_COLOR values must be integers 0-255") from exc


def load_config(path: str | Path) -> Dict[str, object]:
	path = Path(path)
	if not path.exists():
		raise FileNotFoundError(f"Config file not found: {path}")

	config: Dict[str, object] = {}
	with path.open("r", encoding="utf-8") as f:
		for raw_line in f:
			line = raw_line.strip()
			if not line or line.startswith("#"):
				continue
			if "=" not in line:
				continue
			key, value = [p.strip() for p in line.split("=", 1)]

			if key in {"WIDTH", "HEIGHT", "FPS", "PRESS_THRESHOLD_MS", "CHAR_GAP_MS", "BEEP_FREQ"}:
				try:
					config[key] = int(value)
				except ValueError:
					raise ValueError(f"Invalid integer for {key}: {value}")
			elif key == "BEEP_VOLUME":
				try:
					config[key] = float(value)
				except ValueError:
					raise ValueError(f"Invalid float for {key}: {value}")
			elif key == "TITLE":
				config[key] = value
			elif key == "TARGET_TEXT":
				config[key] = value
			elif key == "BG_COLOR":
				config[key] = _parse_color(value)
			else:
				config[key] = value

	# Defaults
	config.setdefault("WIDTH", 800)
	config.setdefault("HEIGHT", 600)
	config.setdefault("TITLE", "Pygame Window")
	config.setdefault("FPS", 60)
	config.setdefault("BG_COLOR", (0, 0, 0))
	config.setdefault("PRESS_THRESHOLD_MS", 500)
	config.setdefault("CHAR_GAP_MS", 500)
	config.setdefault("BEEP_FREQ", 600)
	config.setdefault("BEEP_VOLUME", 0.4)
	config.setdefault("TARGET_TEXT", "HELLO")

	return config
