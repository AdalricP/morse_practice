from __future__ import annotations
from typing import Dict

import math
from array import array
import pygame


def _init_mixer(sample_rate: int = 44100) -> None:
	if not pygame.mixer.get_init():
		pygame.mixer.init(frequency=sample_rate, size=-16, channels=1)


def _generate_tone_sound(frequency_hz: int, volume: float, sample_rate: int = 44100, seconds: float = 0.1) -> pygame.mixer.Sound:
	_init_mixer(sample_rate)
	frequency_hz = max(50, min(4000, int(frequency_hz)))
	volume = max(0.0, min(1.0, float(volume)))
	num_samples = int(sample_rate * seconds)
	two_pi_f = 2.0 * math.pi * float(frequency_hz)
	buf = array("h")
	for n in range(num_samples):
		val = int(32767 * volume * math.sin(two_pi_f * (n / sample_rate)))
		buf.append(val)
	return pygame.mixer.Sound(buffer=buf.tobytes())


class MorseBeepPlayer:
	def __init__(self, config: Dict[str, object]) -> None:
		self.frequency_hz = int(config.get("BEEP_FREQ", 600))
		self.volume = float(config.get("BEEP_VOLUME", 0.4))
		self._sound = _generate_tone_sound(self.frequency_hz, self.volume)
		self._channel: pygame.mixer.Channel | None = None

	def start(self) -> None:
		if self._channel is None or not self._channel.get_busy():
			self._channel = self._sound.play(loops=-1)

	def stop(self) -> None:
		if self._channel is not None:
			self._channel.stop()
