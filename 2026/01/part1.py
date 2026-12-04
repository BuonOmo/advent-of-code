#!/usr/bin/env python3

from sys import argv
from operator import itemgetter, mul
from functools import reduce, partial
import heapq
from collections import Counter
from collections.abc import Generator

def parse(filename: str | None = None) -> Generator[int]:
	if not filename:
		filename = argv[1]
	with open(filename, 'r') as file:
		for line in file:
			yield int(line.strip())

def part1():
	most_commons = Counter(parse()).most_common(3)
	prod = partial(reduce, mul) # partial(reduce, mul)(caca) <=> reduce(mul, caca)
	first = itemgetter(0)
	return prod(map(first, most_commons))


def part2():
	counts = {}
	for id in parse():
		counts.setdefault(id, 0)
		counts[id] += 1

	least_commons = heapq.nsmallest(3, counts.items(), key=itemgetter(1))
	ids = map(itemgetter(0), least_commons)
	return reduce(mul, ids)

if __name__ == '__main__':
	print(f'{part1()=}')
	print(f'{part2()=}')
