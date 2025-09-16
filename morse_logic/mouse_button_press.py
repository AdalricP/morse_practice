from __future__ import annotations
from typing import Dict, List, Tuple

import pygame


class SpacePressInterpreter:
	def __init__(self, config: Dict[str, object]) -> None:
		self.threshold_ms = int(config.get("PRESS_THRESHOLD_MS", 500))
		self.char_gap_ms = int(config.get("CHAR_GAP_MS", 500))
		self.space_down = False
		self.down_start_ms = 0
		self.current_symbols: List[str] = []
		self.last_release_ms = 0

	def handle_event(self, event: pygame.event.Event) -> Tuple[bool, str | None, bool]:
		"""
		Returns tuple: (state_changed, symbol_emitted, char_completed)
		- state_changed: True if space pressed or released changed state
		- symbol_emitted: '.' or '-' when a press is released; None otherwise
		- char_completed: True when gap >= char_gap_ms since last release
		"""
		state_changed = False
		symbol_emitted: str | None = None
		char_completed = False

		if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
			if not self.space_down:
				self.space_down = True
				self.down_start_ms = pygame.time.get_ticks()
				state_changed = True
		elif event.type == pygame.KEYUP and event.key == pygame.K_SPACE:
			if self.space_down:
				self.space_down = False
				press_duration = pygame.time.get_ticks() - self.down_start_ms
				symbol = "." if press_duration <= self.threshold_ms else "-"
				self.current_symbols.append(symbol)
				symbol_emitted = symbol
				self.last_release_ms = pygame.time.get_ticks()
				state_changed = True

		# Determine character completion on idle
		if not self.space_down and self.current_symbols:
			gap = pygame.time.get_ticks() - self.last_release_ms
			if gap >= self.char_gap_ms:
				char_completed = True

		return state_changed, symbol_emitted, char_completed

	def consume_current_character_symbols(self) -> List[str]:
		symbols = self.current_symbols[:]
		self.current_symbols.clear()
		return symbols
