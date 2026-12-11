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

type Node = tuple[C, ...]

def dijkstra(paths, endpoints, roots: Node):
	heap: list[tuple[int, Node]] = [(0, roots)]
	visited: set[Node] = set()

	def neighbours(group: Node) -> Iterable[Node]:
		for dx, dy in DELTAS:
			neighbour = tuple((x + dx, y + dy) if (x + dx, y + dy) in paths else (x, y) for x, y in group)
			if neighbour != group:
				yield neighbour

	while heap:
		dist, current = heapq.heappop(heap)

		if current in visited:
			continue

		visited.add(current)

		if all(node in endpoints for node in current):
			return dist


		for neighbour in neighbours(current):
			heapq.heappush(heap, [dist + 1, neighbour])



def part1():
	return reduce(
		lambda a, b: a * b,
		(
			sum(dijkstra(paths, shelters, (robot,)) for robot in robots)
			for paths, robots, shelters in parse()
		)
	)

def part2():
	for paths, robots, shelters in parse():
		print(dijkstra(paths, shelters, tuple(robots)))
if __name__ == '__main__':
	print('part1:', part1())
	print('part2:', part2())
