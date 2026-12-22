#!/usr/bin/env python
from __future__ import annotations

from sys import path; path.insert(0, '/Users/ody/Dev/BuonOmo/advent')

from collections import deque
from collections.abc import MutableMapping
from pyutil import timed
from sys import argv
from typing import Iterable, override

type Connection = tuple[int, int]
type CDict = MutableMapping[int, list[int]]

def parse(filename: str | None = None) -> CDict:
	from collections import defaultdict

	if not filename:
		filename = argv[1]

	conns = defaultdict(list)

	size = 0
	with open(filename, 'r') as file:
		for line in file:
			parent, children = line.rstrip().split('-')
			parent = int(parent)

			for child in map(int, children.split(',')):
				conns[parent].append(child)
				conns[child].append(parent)

	return conns

def bfs(conns: CDict, start: int) -> dict[int, int]:
	from collections import deque

	q0 = [start]
	q1 = []
	distance = 0
	visited: dict[int, int] = {}

	while q0:
		current = q0.pop(0)

		if current not in visited:
			visited[current] = distance

			q1.extend(light for light in conns[current])

		if not q0:
			q0, q1 = q1, q0
			distance += 1

	return visited


def part1():
	conns = parse()
	size = len(conns.keys())
	edges = [
		light
		for light in range(size + 1)
		if len(conns[light]) == 2
	]

	distances_a = bfs(conns, edges[0])

	adjacent_edge = sorted(edges, key=distances_a.__getitem__)[1]
	distances_b = bfs(conns, adjacent_edge)
	distance_to_middle = distances_a[adjacent_edge]

	diag_a = {light for light, distance in distances_a.items() if distance == distance_to_middle}
	diag_b = {light for light, distance in distances_b.items() if distance == distance_to_middle}

	return diag_a & diag_b

def information():
	h={}
	def name(pt, val=None):
		if pt in h:
			return h[pt]

		if val:
			h[pt] = val
			return h[pt]

		return pt

	example = argv[1] != 'input'
	start = 7 if example else 2026

	(x1, y1) = (11, 20) if example else (47, 30)
	(x2, y2) = (10, 22) if example else (29, 59)
	(x3, y3) = (12, 20) if example else (56, 35)

	coords = [
		(x1, y1),
		(x2, y2),
		(x3, y3),
	]

	conns = parse()
	dstart = bfs(conns, start)
	center = list(part1())[0]
	size = len(conns.keys())

	name(center, 'center')
	name(start, '?????')

	edges = [
		light
		for light in range(size + 1)
		if len(conns[light]) == 2
	]

	for edge, n in zip(edges, ['angle1', 'angle2', 'angle3', 'angle4']):
		name(edge, n)

	sides = [
		light
		for light in range(size + 1)
		if len(conns[light]) == 3
	]

	dedges = { edge: bfs(conns, edge) for edge in edges }
	dsides = { side: bfs(conns, side) for side in sides }

	for side in sides:
		for i in range(4):
			for j in range(i+1, 4):
				if dsides[side][edges[i]] + dsides[side][edges[j]] == 40:
					name(side, f's{i+1}-{j+1}')
		if name(side) == side:
			raise


	print('size:', int(size ** 0.5), 'x', int(size ** 0.5))
	print('distance between ???? and center:', dstart[center])
	print('distance between ???? and 1:', dstart[1])
	print('distance between ???? and 2:', dstart[2])
	print('distance between ???? and 3:', dstart[3])

	print()

	for i in [1, 2, 3, start, center]:
		print(name(i), coords[i-1] if len(coords) >= i else '(??, ??)')
		print('distance to edges', { name(edge): d[i] for edge, d in dedges.items()})
		s, ds = min(
			([side, d[i]] for side, d in dsides.items()),
			key=lambda x: x[1]
		)
		print(f'closest side {{{name(s, f'side{s}')!r}: {ds}}}')
		e, de = min(
			([edge, d[s]] for edge, d in dedges.items()),
			key= lambda x: x[1]
		)
		print(f'closest edge to closest side {{{name(e)!r}: {de}}}')
		print('delta', (de, ds))
		print()

	print('now it is pen and paper time!')

if __name__ == '__main__':
	print(f'{part1()=}')
	information()
