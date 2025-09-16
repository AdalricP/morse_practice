from __future__ import annotations
from typing import List

MORSE_TO_CHAR = {
	".-": "A", "-...": "B", "-.-.": "C", "-..": "D", ".": "E", "..-.": "F",
	"--.": "G", "....": "H", "..": "I", ".---": "J", "-.-": "K", ".-..": "L",
	"--": "M", "-.": "N", "---": "O", ".--.": "P", "--.-": "Q", ".-.": "R",
	"...": "S", "-": "T", "..-": "U", "...-": "V", ".--": "W", "-..-": "X",
	"-.--": "Y", "--..": "Z",
	".----": "1", "..---": "2", "...--": "3", "....-": "4", ".....": "5",
	"-....": "6", "--...": "7", "---..": "8", "----.": "9", "-----": "0",
}

CHAR_TO_MORSE = {v: k for k, v in MORSE_TO_CHAR.items()}


def encode_text_to_morse_chars(text: str) -> List[str]:
	codes: List[str] = []
	for ch in text.upper():
		if ch == " ":
			continue
		code = CHAR_TO_MORSE.get(ch)
		if code:
			codes.append(code)
	return codes


def encode_text_to_morse_words(text: str) -> List[List[str]]:
	words: List[List[str]] = []
	for raw_word in text.upper().split():
		codes: List[str] = []
		for ch in raw_word:
			code = CHAR_TO_MORSE.get(ch)
			if code:
				codes.append(code)
		if codes:
			words.append(codes)
	return words
