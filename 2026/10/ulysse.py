#!/usr/bin/env python3

from sys import argv
from collections import deque
from collections.abc import Iterable
from functools import reduce
from typing import overload
import heapq

type C = tuple[int, int]

INF = float('inf')

DELTAS = [
	(1, 0), (0, 1), (-1, 0), (0, -1)
]

def parse(filename: str | None = None) -> Iterable[tuple[list[C], list[C], list[C]]]:
	if not filename:
		filename = argv[1]
	paths: list[C] = []
	robots: list[C] = []
	shelters: list[C] = []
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
						robots.append((i, j))
						paths.append((i, j))
					case 'S':
						shelters.append((i, j))
						paths.append((i, j))
					case '.':
						paths.append((i, j))
	yield paths, robots, shelters

type Node = tuple[C, ...]

def a_star(paths, endpoints, roots: Node):
	paths = set(paths)
	open_set: list[tuple[int, Node]] = [(0, roots)]
	g_score: dict[Node, int|float] = {}
	g_score[roots] = 0

	visited: set[Node] = {roots}

	endpoints_dist: dict[Node, int] = {
		**dijkstra(paths, None, (endpoint,)) for endpoint in endpoints
	}

	def h(node: Node) -> int:
		return max(
			endpoints_dist[(coord,)] for coord in node
		)

	def neighbours(group: Node) -> Iterable[Node]: # NOTE: may include self
		for dx, dy in DELTAS:
			yield tuple((x + dx, y + dy) if (x + dx, y + dy) in paths else (x, y) for x, y in group)


	f_score: dict[Node, int|float] = {}
	f_score[roots] = h(roots)

	while open_set:
		_, current = heapq.heappop(open_set)

		if all(node in endpoints for node in current):
			return g_score[current]

		for neighbour in neighbours(current):
			score = g_score[current] + 1
			if score < g_score.setdefault(neighbour, INF):
				g_score[neighbour] = score
				f_score[neighbour] = score + h(neighbour)
				if neighbour not in visited:
					heapq.heappush(open_set, [f_score[neighbour], neighbour])
					visited.add(current)

	raise ValueError("Unreachable.")

@overload
def dijkstra(paths: list[C], endpoints:list[C], roots: Node) -> int: ...
@overload
def dijkstra(paths: list[C], endpoints:None, roots: Node) -> dict[Node, int]: ...
def dijkstra(paths, endpoints, roots):
	paths = set(paths)
	heap: list[tuple[int, Node]] = [(0, roots)]
	distances: dict[Node, int] = {}
	visited: set[Node] = {roots}

	def neighbours(group: Node) -> Iterable[Node]:
		for dx, dy in DELTAS:
			neighbour = tuple((x + dx, y + dy) if (x + dx, y + dy) in paths else (x, y) for x, y in group)
			yield neighbour

	while heap:
		dist, current = heapq.heappop(heap)

		distances[current] = dist

		if endpoints is not None and all(node in endpoints for node in current):
			return dist

		for neighbour in neighbours(current):
			if neighbour not in visited:
				heapq.heappush(heap, [dist + 1, neighbour])
				visited.add(neighbour)

	return distances

def part1():
	return reduce(
		lambda a, b: a * b,
		(
			sum(dijkstra(paths, shelters, (robot,)) for robot in robots)
			for paths, robots, shelters in parse()
		)
	)

def part2():
	return reduce(
		lambda a, b: a * b,
		(
			a_star(paths, shelters, tuple(robots))
			for paths, robots, shelters
			in parse()
		)
	)
if __name__ == '__main__':
	print('part1:', part1())
	print('part2:', part2())
