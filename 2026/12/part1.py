#!/usr/bin/env python

from sys import path; path.insert(0, '/Users/ody/Dev/BuonOmo/advent')

from pyutil import info, read_input, chunk
from itertools import batched
from pprint import pprint
from collections import deque


type Grid = dict[complex, str]
type Conn = dict[complex, dict[complex, int]]

DIRECTIONS = [1j**i for i in range(4)]

INF = 1 << 32

def parse_grid(s) -> tuple[Grid, int]:
	lines = [line for line in s.splitlines() if len(line) > 0]
	return {complex(r, i): val
		for r, line in enumerate(lines)
		for i, val in enumerate(line)
	}, len(lines[0])

def parse_mundane(s) -> Conn:
	'''
	>>> parse_mundane("""
	... ##.##
	... #####
	... .....
	... #####
	... ##.##
	... """)
	{(2+0j): {(2+4j): 4}, (4+2j): {}, 2j: {}, (2+4j): {(2+0j): 4}}
	'''
	grid, grid_size = parse_grid(s)
	grid = {
		coord
		for coord, val in grid.items()
		if val == '.'
	}

	start_points = {(grid_size // 2) * (1 + 1j + dir) for dir in DIRECTIONS}

	rv: Conn = {}
	for start_point in start_points:
		distances = mundane_bfs(grid, start_point)
		rv[start_point] = {}
		for endpoint in start_points:
			if endpoint == start_point:
				continue
			if endpoint in distances:
				rv[start_point][endpoint] = distances[endpoint]
	return rv


def mundane_bfs(paths: set[complex], root: complex):
	distances: dict[complex, int] = dict()
	queue: deque[tuple[complex, int]] = deque()
	queue.append((root, 0))

	while queue:
		current, distance = queue.popleft()

		if current in distances:
			continue
		else:
			distances[current] = distance

		queue.extend(
			(current + dir, distance + 1)
			for dir in DIRECTIONS
			if current + dir in paths
		)

	return distances

def conn_bfs(conn: Conn, root: complex, grid_size: int):
	distances: dict[complex, int] = dict()
	queue: deque[tuple[complex, int]] = deque()
	queue.append((root, 0))
	rv: dict[complex, int] = dict()

	while queue:
		current, distance = queue.popleft()

		if current in distances:
			continue
		else:
			distances[current] = distance
			if is_border(current, grid_size):
				rv[current] = distance

		queue.extend(
			(neighbour, distance + dist)
			for neighbour, dist in conn[current].items()
		)
		# TODO: there maybe a smarted way to fill the 1 gap.
		queue.extend(
			(current + dir, distance + 1)
			for dir in DIRECTIONS
			if current + dir in conn
		)

	return rv


def is_border(point, size):
	return (
		point.real == 0
		or point.imag == 0
		or point.real == size - 1
		or point.imag == size - 1
	)

def compute_distances(recursive: Grid, expanded_rooms: dict[str, Conn], grid_size, initial_size) -> Conn:
	'''
	>>> compute_distances(parse_grid("""
	... XXXXX
	... XXXXX
	... XXXXX
	... XXXXX
	... XXXXX
	... """)[0], {'X': parse_mundane("""
	... ##.##
	... #####
	... .....
	... #####
	... ##.##
	... """)}, 5)[2+0j][2+24j]
	24
	'''
	expanded: Conn = {}
	new_size = grid_size * initial_size
	border_candidates = []
	for coord, sub in recursive.items():
		x = coord * grid_size
		for start, ends in expanded_rooms[sub].items():
			new_coord = x + start
			if is_border(new_coord, new_size):
				border_candidates.append(new_coord)
			expanded[new_coord] = curr = {}
			for end, dist in ends.items():
				curr[x + end] = dist

	reduced = {}

	for start_point in border_candidates:
		reduced[start_point] = conn_bfs(expanded, start_point, new_size)

	return reduced



def parse(input: str) -> tuple[dict[str, Grid], dict[str, Conn], int]:
	recursives: dict[str, Grid] = {}
	mundanes: dict[str, Conn] = {}
	for roomstr, recursivestr, mundanestr in batched(input.split('\n\n'), 3):
		name = roomstr.split('"')[1]
		recursives[name], grid_size = parse_grid(recursivestr)
		mundanes[name] = parse_mundane(mundanestr)
	return (recursives, mundanes, grid_size)

if __name__ == '__main__':
	input = read_input()
	recursives, expanded_rooms, initial_grid_size = parse(input)
	grid_size = initial_grid_size

	for _ in range(8):
		print(_)
		next_step = {}
		for name, recursive in recursives.items():
			distances = compute_distances(recursive, expanded_rooms, grid_size, initial_grid_size)
			next_step[name] = distances

		expanded_rooms = next_step
		grid_size = grid_size * initial_grid_size

	assert grid_size == 9_765_625
	pprint(grid_size)
