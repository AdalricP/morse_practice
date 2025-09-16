from __future__ import annotations
from typing import Dict

from pathlib import Path

DEFAULT_COMMANDS: Dict[str, str] = {
	"CHECK_MAIL": ".",
	"CHECK_NOTES": "-",
	"SUBMIT": "..--",
	"RELAY": "---",
	"END_DAY": "-.-.",
	"MENU_DOWN": ".",
	"MENU_SELECT": "-",
}


def load_commands(root: str | Path = ".") -> Dict[str, str]:
	root_path = Path(root)
	cmd_file = root_path / "commands.txt"
	commands = DEFAULT_COMMANDS.copy()
	if not cmd_file.exists():
		return commands
	with cmd_file.open("r", encoding="utf-8") as f:
		for raw in f:
			line = raw.strip()
			if not line or line.startswith("#") or "=" not in line:
				continue
			key, val = [p.strip() for p in line.split("=", 1)]
			if set(val) <= {'.', '-'} and key:
				commands[key] = val
	return commands
