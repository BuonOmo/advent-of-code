#!/usr/bin/env python3

from sys import argv
from operator import itemgetter, mul
from functools import reduce
import heapq

def parse(filename: str | None = None):
	if not filename:
		filename = argv[1]
	with open(filename, 'r') as file:
		for line in file:
			yield line.strip()

if __name__ == '__main__':
