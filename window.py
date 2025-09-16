from __future__ import annotations
from typing import Dict, Tuple, List

import pygame

from morse_logic.morse_button_press_sound_play import MorseBeepPlayer
from morse_logic.mouse_button_press import SpacePressInterpreter
from morse_logic.morse_mapping import encode_text_to_morse_chars
from morse_logic.commands import load_commands

# Game states
STATE_MENU = "MENU"           # Day start menu: choose Mail or Notes
STATE_MAILBOX = "MAILBOX"     # Viewing mail (text from sample.txt)
STATE_NOTES = "NOTES"         # Viewing notes/instructions (from sample.txt for now)
STATE_COMPOSE = "COMPOSE"     # Composing reply as Morse
STATE_REVIEW = "REVIEW"       # After submit, can relay forward
STATE_END = "END"             # End-of-day summary


def _read_sample_text() -> str:
	try:
		with open("sample.txt", "r", encoding="utf-8") as f:
			return f.read().strip()
	except Exception:
		return "HELLO WORLD"


def _wrap_text(text: str, font: pygame.font.Font, max_width: int) -> List[str]:
	words = text.split()
	lines: List[str] = []
	current = ""
	for w in words:
		trial = (current + " " + w).strip()
		if font.size(trial)[0] <= max_width:
			current = trial
		else:
			if current:
				lines.append(current)
			current = w
	if current:
		lines.append(current)
	return lines


def _mono_font(size: int) -> pygame.font.Font:
	candidates = [
		"Atkinson Hyperlegible Mono",
		"Atkinson Hyperlegible",
		"Atkinson-Hyperlegible-Mono",
		"Atkinson-Hyperlegible",
		"Atkinson Hyperlegible Mono Regular",
		"monospace",
	]
	for name in candidates:
		font = pygame.font.SysFont(name, size)
		if font is not None:
			return font
	return pygame.font.SysFont(None, size)


def run_window(config: Dict[str, object]) -> None:
	pygame.init()
	try:
		width = int(config.get("WIDTH", 800))
		height = int(config.get("HEIGHT", 600))
		title = str(config.get("TITLE", "Pygame Window"))
		fps = int(config.get("FPS", 60))
		bg_color = config.get("BG_COLOR", (0, 0, 0))

		if isinstance(bg_color, tuple):
			color_tuple: Tuple[int, int, int] = bg_color  # type: ignore[assignment]
		else:
			color_tuple = (0, 0, 0)

		screen = pygame.display.set_mode((width, height))
		pygame.display.set_caption(title)
		clock = pygame.time.Clock()

		font_left = _mono_font(int(min(width, height) * 0.07))
		font_right = _mono_font(int(min(width, height) * 0.09))
		font_title = _mono_font(int(min(width, height) * 0.10))
		text_color = (240, 240, 240)
		error_color = (220, 80, 80)
		ok_color = (120, 200, 120)

		beep = MorseBeepPlayer(config)
		press = SpacePressInterpreter(config)
		commands = load_commands()

		mail_text = _read_sample_text()
		mail_morse = " ".join(encode_text_to_morse_chars(mail_text))
		notes_text = "Follow the instructions and reply in Morse. Submit with SUBMIT, relay with RELAY."

		# State
		state = STATE_MENU
		current_sequence: List[str] = []
		typed_codes: List[str] = []  # for COMPOSE
		wrong_flash_until_ms = 0
		commission_cents = 0
		review_message = ""
		menu_index = 0  # for end-of-day menu navigation
		menu_options = ["Finish Day", "Back to Menu"]

		running = True
		while running:
			for event in pygame.event.get():
				if event.type == pygame.QUIT:
					running = False
				else:
					state_changed, symbol_emitted, char_completed = press.handle_event(event)
					if state_changed:
						if press.space_down:
							beep.start()
						else:
							beep.stop()
					if symbol_emitted is not None:
						current_sequence.append(symbol_emitted)
					if char_completed:
						seq = "".join(press.consume_current_character_symbols())
						current_sequence.clear()
						if seq:
							# Command handling (global)
							for name, code in commands.items():
								if seq == code:
									if name == "CHECK_MAIL":
										state = STATE_MAILBOX
									elif name == "CHECK_NOTES":
										state = STATE_NOTES
									elif name == "SUBMIT" and state == STATE_COMPOSE:
										state = STATE_REVIEW
										review_message = "Submitted. Press RELAY to forward."
									elif name == "RELAY" and state == STATE_REVIEW:
										commission_cents += 5
										state = STATE_MENU
									elif name == "END_DAY":
										state = STATE_END
									elif name == "MENU_DOWN" and state == STATE_END:
										menu_index = (menu_index + 1) % len(menu_options)
									elif name == "MENU_SELECT" and state == STATE_END:
										if menu_options[menu_index] == "Finish Day":
											# Reset everything for now
											commission_cents = 0
											typed_codes.clear()
											state = STATE_MENU
										else:
											state = STATE_MENU
							# Composition: add to typed codes if not a command
							if state == STATE_COMPOSE and seq not in commands.values():
								typed_codes.append(seq)

			# Auto-commit current char if idle
			if (not press.space_down) and press.current_symbols:
				gap = pygame.time.get_ticks() - press.last_release_ms
				if gap >= press.char_gap_ms:
					seq = "".join(press.consume_current_character_symbols())
					current_sequence.clear()
					if seq:
						if state == STATE_COMPOSE and seq not in commands.values():
							typed_codes.append(seq)
						else:
							# Treat as instantaneous command outside compose
							for name, code in commands.items():
								if seq == code:
									if name == "CHECK_MAIL":
										state = STATE_MAILBOX
									elif name == "CHECK_NOTES":
										state = STATE_NOTES
									elif name == "SUBMIT" and state == STATE_COMPOSE:
										state = STATE_REVIEW
										review_message = "Submitted. Press RELAY to forward."
									elif name == "RELAY" and state == STATE_REVIEW:
										commission_cents += 5
										state = STATE_MENU
									elif name == "END_DAY":
										state = STATE_END
									elif name == "MENU_DOWN" and state == STATE_END:
										menu_index = (menu_index + 1) % len(menu_options)
									elif name == "MENU_SELECT" and state == STATE_END:
										if menu_options[menu_index] == "Finish Day":
											commission_cents = 0
											typed_codes.clear()
											state = STATE_MENU
										else:
											state = STATE_MENU

			screen.fill(color_tuple)

			center_x = width // 2
			left_max_w = int(width * 0.45)
			right_max_w = int(width * 0.45)

			# Left panel content per state
			if state == STATE_MENU:
				title = font_title.render("Day Start", True, text_color)
				title_rect = title.get_rect(topleft=(int(width * 0.03), int(height * 0.10)))
				screen.blit(title, title_rect)
				lines = ["Press . for Mail", "Press - for Notes", "Use END_DAY to end day"]
				y = int(height * 0.20)
				for line in lines:
					ls = font_left.render(line, True, text_color)
					lr = ls.get_rect(topleft=(int(width * 0.03), y))
					screen.blit(ls, lr)
					y += int(font_left.get_linesize() * 1.1)
			elif state == STATE_MAILBOX:
				title = font_title.render("Mailbox", True, text_color)
				title_rect = title.get_rect(topleft=(int(width * 0.03), int(height * 0.10)))
				screen.blit(title, title_rect)
				for i, line in enumerate(_wrap_text(mail_text, font_left, left_max_w)):
					ls = font_left.render(line, True, text_color)
					lr = ls.get_rect(topleft=(int(width * 0.03), int(height * 0.20) + i * int(font_left.get_linesize() * 1.1)))
					screen.blit(ls, lr)
			elif state == STATE_NOTES:
				title = font_title.render("Notes", True, text_color)
				title_rect = title.get_rect(topleft=(int(width * 0.03), int(height * 0.10)))
				screen.blit(title, title_rect)
				for i, line in enumerate(_wrap_text(notes_text, font_left, left_max_w)):
					ls = font_left.render(line, True, text_color)
					lr = ls.get_rect(topleft=(int(width * 0.03), int(height * 0.20) + i * int(font_left.get_linesize() * 1.1)))
					screen.blit(ls, lr)
			elif state == STATE_COMPOSE:
				title = font_title.render("Compose Reply (Morse)", True, text_color)
				title_rect = title.get_rect(topleft=(int(width * 0.03), int(height * 0.10)))
				screen.blit(title, title_rect)
				# show hint
				ls = font_left.render("Submit=SUBMIT, Relay=RELAY", True, text_color)
				lr = ls.get_rect(topleft=(int(width * 0.03), int(height * 0.20)))
				screen.blit(ls, lr)
			elif state == STATE_REVIEW:
				title = font_title.render("Review", True, text_color)
				title_rect = title.get_rect(topleft=(int(width * 0.03), int(height * 0.10)))
				screen.blit(title, title_rect)
				ls = font_left.render(review_message, True, text_color)
				lr = ls.get_rect(topleft=(int(width * 0.03), int(height * 0.20)))
				screen.blit(ls, lr)
			elif state == STATE_END:
				title = font_title.render("End of Day", True, text_color)
				title_rect = title.get_rect(topleft=(int(width * 0.03), int(height * 0.10)))
				screen.blit(title, title_rect)
				ls = font_left.render(f"Commission: ${commission_cents/100:.2f}", True, text_color)
				lr = ls.get_rect(topleft=(int(width * 0.03), int(height * 0.20)))
				screen.blit(ls, lr)
				# menu options
				y = int(height * 0.30)
				for i, opt in enumerate(menu_options):
					col = ok_color if i == menu_index else text_color
					ls = font_left.render(opt, True, col)
					lr = ls.get_rect(topleft=(int(width * 0.03), y))
					screen.blit(ls, lr)
					y += int(font_left.get_linesize() * 1.1)

			# Center divider
			pygame.draw.line(screen, text_color, (center_x, int(height * 0.1)), (center_x, int(height * 0.9)), 2)

			# Right panel: live Morse typed (including current preview)
			live_symbol = ""
			if press.space_down:
				elapsed = pygame.time.get_ticks() - press.down_start_ms
				live_symbol = "." if elapsed <= press.threshold_ms else "-"
			current_preview = "".join(current_sequence + ([live_symbol] if live_symbol else []))
			right_text = " ".join(typed_codes + ([current_preview] if current_preview else []))
			right_lines = _wrap_text(right_text, font_right, right_max_w)
			yr = int(height * 0.15)
			color = error_color if pygame.time.get_ticks() < wrong_flash_until_ms else text_color
			for line in right_lines:
				line_surface = font_right.render(line, True, color)
				line_rect = line_surface.get_rect(topright=(int(width * 0.97), yr))
				screen.blit(line_surface, line_rect)
				yr += int(font_right.get_linesize() * 1.1)

			pygame.display.flip()
			clock.tick(fps)
	finally:
		pygame.quit()
