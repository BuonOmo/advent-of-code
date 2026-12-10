#!/usr/bin/env python3

from sys import argv
from collections import deque
from collections.abc import Iterable
from functools import reduce
import heapq

type C = tuple[int, int]

INF = 2**16

DELTAS = [
	(1, 0), (0, 1), (-1, 0), (0, -1)
]

def parse(filename: str | None = None) -> Iterable[tuple[set[C], set[C], set[C]]]:
	if not filename:
		filename = argv[1]
	paths: set[C] = set()
	robots: set[C] = set()
	shelters: set[C] = set()
	with open(filename, 'r') as file:
		for i, line in enumerate(file):
			if line.strip() == '':
				yield paths, robots, shelters
				paths.clear()
				robots.clear()
				shelters.clear()
			for j, ch in enumerate(line):
				match ch:
					case '@':
						robots.add((i, j))
						paths.add((i, j))
					case 'S':
						shelters.add((i, j))
						paths.add((i, j))
					case '.':
						paths.add((i, j))
	yield paths, robots, shelters

def dijkstra(paths, endpoints, root: C):
	heap: list[tuple[int, C]] = [(0, root)]
	visited: set[C] = set()

	def neighbours(path: C) -> Iterable[C]:
		x, y = path
		return (
			(x + dx, y + dy)
			for dx, dy in DELTAS
			if (x + dx, y + dy) in paths
		)

	while heap:
		dist, current = heapq.heappop(heap)

		if current in visited:
			continue

		visited.add(current)

		if current in endpoints:
			return dist


		for neighbour in neighbours(current):
			heapq.heappush(heap, [dist + 1, neighbour])



def part1():
	return reduce(
		lambda a, b: a * b,
		(
			sum(dijkstra(paths, shelters, robot) for robot in robots)
			for paths, robots, shelters in parse()
		)
	)

def part2():
	pass

if __name__ == '__main__':
	print('part1:', part1())
	print('part2:', part2())
