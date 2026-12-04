#!/usr/bin/env python3

from sys import argv
from typing import cast
from math import sqrt
from pprint import pp
from itertools import combinations
from functools import reduce
from rubython import index
import operator

type position = tuple[int, int, int]

def parse() -> list[position]:
	with open(argv[1], 'r') as file:
		return cast(list[position], [tuple([int(x) for x in line.split(',')]) for line in file])

def distance(a: position, b: position) -> int:
	x = (b[0] - a[0]) ** 2
	y = (b[1] - a[1]) ** 2
	z = (b[2] - a[2]) ** 2
	return int(sqrt(x + y + z) * 1e6)

def name(junction: position) -> str:
	name_length = 3
	n = abs(hash(junction))# % (26 ** name_length)
	rv = ''
	for i in range(name_length):
		rv += chr(ord('z') - (n % 26))
		n = n // 26
	return rv


if __name__ == '__main__':
	required_connections = 10 if argv[1] == 'example' else 1_000
	print(required_connections)
	positions = parse()
	pairs = sorted(combinations(positions, 2), key=lambda pair: distance(pair[0], pair[1]))
	circuits: list[set[position]] = [{position} for position in positions]
	# pp([{name(junction) for junction in circuit} for circuit in circuits])
	for (a, b) in pairs[:required_connections]:
		index_a = index(circuits, lambda circuit: a in circuit)
		index_b = index(circuits, lambda circuit: b in circuit)
		# print(f'---- {name(a)} ({index_a}) / {name(b)} ({index_b})')
		assert(index_a is not None)
		assert(index_b is not None)
		if index_a == index_b:
			continue
		first, last = min(index_a, index_b), max(index_a, index_b)
		circuits[first] = circuits[first] | circuits[last]
		del circuits[last]
		# pp([{name(junction) for junction in circuit} for circuit in circuits])
	pp(reduce(operator.mul, sorted((len(circuit) for circuit in circuits), reverse=True)[:3]))
