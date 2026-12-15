#!/usr/bin/env python3

from sys import argv


def read_input(filename: str | None = None) -> str:
	if not filename:
		filename = argv[1]
	with open(filename, 'r') as file:
		return file.read()

if __name__ == '__main__':
	input = read_input()
	acc= 2026
