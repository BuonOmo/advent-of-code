#!/usr/bin/env python3

from collections.abc import Generator
from pprint import pprint
from sys import argv


def count_squares(matrix: list[list[bool]]):
	"""
	>>> count_squares(read('example-1-a'))
	1
	>>> count_squares(read('example-1-b'))
	1
	>>> count_squares(read('example-1-c'))
	1
	>>> count_squares(read('example-1-d'))
	1
	>>> count_squares(read('example-2-a'))
	2
	>>> count_squares(read('example-2-b'))
	2
	>>> count_squares(read('example-2-c'))
	2
	>>> count_squares(read('example-2-d'))
	2
	>>> count_squares(read('example-5'))
	5
	>>> count_squares(read('example-30'))
	30
	"""
	l = len(matrix)
	count = 0
	for x in range(l - 1):
		for y in range(l - 1):
			if not matrix[x][y]:
				continue
			for i in range(1, l - max([x, y])):
				if matrix[x + i][y] and matrix[x][y + i] and matrix[x + i][y + i]:
					count += 1
	return count


def count_squares_rotations(matrix: list[list[bool]]):
	'''
	>>> count_squares_rotations(parse("""
	... ....#..
	... .......
	... #......
	... .......
	... ......#
	... .......
	... ..#....
	... """))
	1

	>>> count_squares_rotations(parse("""
	... #...#
	... .....
	... .....
	... .....
	... #...#"""))
	1

	>>> count_squares_rotations(parse("""
	... .#...
	... ....#
	... .....
	... #....
	... ...#."""))
	1

	>>> count_squares_rotations(parse("""
	... ..#..
	... .....
	... #...#
	... .....
	... ..#.."""))
	1

	>>> count_squares_rotations(parse("""
	... ..#....
	... ....#..
	... .#....#
	... ...#...
	... #....#.
	... ..#....
	... ....#..
	... """))
	6
	>>> count_squares_rotations(parse("""
	... #.###
	... .##.#
	... ##.##
	... .#.#.
	... .##.#
	... """))
	5
	'''
	l = len(matrix)
	count = 0
	for x in range(l - 1):
		for y in range(l - 1):
			if not matrix[x][y]:
				continue
			for i in range(1, l):
				for (xa, ya), (xb, yb), (xc, yc) in derive(i):
					if i == 4:
						pprint(((xa, ya), (xb, yb), (xc, yc)), f)
					if (
						0 <= x + xa < l
						and 0 <= y + ya < l
						and matrix[x + xa][y + ya]
						and 0 <= x + xb < l
						and 0 <= y + yb < l
						and matrix[x + xb][y + yb]
						and 0 <= x + xc < l
						and 0 <= y + yc < l
						and matrix[x + xc][y + yc]
					):
						count += 1
	return count


type Point = tuple[int, int]


def derive(distance: int) -> Generator[tuple[Point, Point, Point]]:
	'''
	>>> list(derive(1))
	[((0, 1), (1, 0), (1, 1))]
	>>> list(derive(2))
	[((0, 2), (2, 0), (2, 2)), ((1, 1), (1, -1), (2, 0))]
	>>> list(derive(3))
	[((0, 3), (3, 0), (3, 3)), ((1, 2), (2, -1), (3, 1)), ((2, 1), (1, -2), (3, -1))]
	>>> list(derive(4))
	[((0, 4), (4, 0), (4, 4)), ((1, 3), (3, -1), (4, 2)), ((2, 2), (2, -2), (4, 0)), ((3, 1), (1, -3), (4, -2))]
	'''
	for i in range(distance):
		yield ((i, distance - i), (distance - i, -i), (distance, distance - 2 * i))


def parse(s) -> list[list[bool]]:
	return [[ch == '#' for ch in line.rstrip()] for line in s.splitlines() if len(line.rstrip()) > 0]


def read(filename: str | None = None) -> list[list[bool]]:
	if not filename:
		filename = argv[1]
	with open(filename, 'r') as file:
		return parse(file.read())


if __name__ == '__main__':
	print('part1', count_squares(read()))
	print('part2', count_squares_rotations(read()))
