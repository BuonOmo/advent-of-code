#!/usr/bin/env python3

from sys import argv, exit, setrecursionlimit
from collections.abc import Iterable

setrecursionlimit(100_000)

type M = list[list[str]]

WIRE_PARTS = frozenset([
	'F', '-', '7',
	'|',      '|',
	'L', '-', 'J',
])

COSTS = {
	  '|': 2 # microseconds to print.
	, '-': 3 # microseconds to print.
	, 'F': 5 # microseconds to print.
	, '7': 7 # microseconds to print.
	, 'L': 11 # microseconds to print.
	, 'J': 13 # microseconds to print.
}

def testable(fn=None, rv=False):
	from sys import modules

	assert callable(fn) or fn is None

	def decorator(fn):
		def test_fn(text, *rest, **kwargs):
			matrix = parse(text)
			result = fn(matrix, *rest, **kwargs)
			print(result) if rv else show(matrix)

		modules['builtins'].__setattr__(f'test_{fn.__name__}', test_fn)

		return fn

	return decorator(fn) if callable(fn) else decorator



def scan(m: M) -> Iterable[tuple[int, int]]:
	for i in range(len(m)):
		for j in range(len(m[0])):
			yield (i, j)

def show(matrix: M, i = None, j = None):
	if i is None or j is None:
		print('\n'.join(''.join(line) for line in matrix))
	else:
		for u, line in enumerate(matrix):
			for v, val in enumerate(line):
				if (u, v) == (i, j):
					print(f'\x1b[31m{val}\x1b[0m', end='')
				else:
					print(val, end='')
			print()

def cost(matrix: M):
	'''
	>>> cost([['F', '-', '7', '#', 'F', '7'],
	...       ['L', '.', '.', '.', '.', '.'],
	...       ['F', '.', '.', 'J', 'F', '.'],
	...       ['L', '.', '.', '7', '.', '.'],
	...       ['F', '.', '.', '.', '.', '.'],
	...       ['L', '-', 'J', '#', 'L', 'J']])
	290521
	'''
	amount = 0
	for i, j in scan(matrix):
		if matrix[i][j] not in COSTS:
			continue

		amount += (1 + 1 * i + 1_000 * j) * COSTS[matrix[i][j]]
	return amount

def get(matrix: M, u: int, v: int) -> str:
	if u < 0 or u >= len(matrix) or v < 0 or v >= len(matrix[0]):
		return '#'

	return matrix[u][v]

@testable(rv=True)
def count_parts(matrix: M) -> int:
	'''
	>>> test_count_parts("""
	... F-7#F7
	... L7|FJ|
	... FJLJFJ
	... L7F7L7
	... FJ|L7|
	... L-J#LJ
	... """)
	34
	'''
	return sum(matrix[u][v] in WIRE_PARTS for u, v in scan(matrix))

@testable(rv=True)
def loop(matrix: M, i: int, j: int) -> int:
	'''
	>>> loop([['F', '7'], ['L', 'J']], 0, 0)
	4

	>>> loop([['F', '7'], ['L', '.']], 0, 1)
	0

	>>> test_loop("""
	... F-7#F7
	... L7|FJ|
	... FJLJFJ
	... L7F7L7
	... FJ|L7|
	... L-J#LJ
	... """, 4, 5)
	34

	>>> test_loop("""
	... F-7
	... L-J
	... """, 0, 1)
	6

	>>> test_loop("""
	... |F7#L7||||
	... |||F-JLJLJ
	... ||||F----7
	... LJLJL----J
	... """, 2, 5)
	12
	'''
	curr = matrix[i][j]
	match curr:
		case '-' | 'L' | 'F':
			dx, dy = (0, 1)
		case '|' | '7':
			dx, dy = (1, 0)
		case 'J':
			dx, dy = (0, -1)
		case c:
			raise ValueError(f'Bad character {c!r}')

	u, v = (i + dx, j + dy)
	size = 1
	while (u, v) != (i, j):
		match get(matrix, u, v):
			case '|' | '-':
				pass
			case 'F' | 'J':
				dx, dy = -dy, -dx
			case 'L' | '7':
				dx, dy = dy, dx
			case _:
				return 0
		u += dx
		v += dy
		size += 1

	return size



def possibilities(matrix: M, i: int, j: int) -> set[str]:
	'''
	>>> possibilities(parse("""
	... F-7#F7
	... L7....
	... F..JF.
	... """), 1, 2) == {'|', 'L'}
	True
	'''
	possibilities = set(WIRE_PARTS)

	above: str = get(matrix,i - 1, j)
	below: str = get(matrix,i + 1, j)
	left: str = get(matrix,i, j - 1)
	right: str = get(matrix,i, j + 1)

	# print(f'{i=} {j=} {above=} {below=} {left=} {right=} {matrix=}')

	# Blocking
	if above in {'-', 'J', 'L', '#'}:
		possibilities &= {'-', 'F', '7'}
	if below in {'-', 'F', '7', '#'}:
		possibilities &=  {'-', 'J', 'L'}

	if left in {'|', 'J', '7', '#'}:
		possibilities &= {'|', 'F', 'L'}
	if right in {'|', 'F', 'L', '#'}:
		possibilities &= {'|', 'J', '7'}

	# Connecting
	if above in {'|', 'F', '7'}:
		possibilities &= {'|', 'J', 'L'}
	if below in {'|', 'J', 'L'}:
		possibilities &= {'|', 'F', '7'}

	if left in {'-', 'F', 'L'}:
		possibilities &= {'-', 'J', '7'}
	if right in {'-', 'J', '7'}:
		possibilities &= {'-', 'F', 'L'}

	return possibilities

def parse(text: str) -> M:
	return [list(line.strip()) for line in text.strip().splitlines()]


def parse_input(filename: str | None = None) -> M:
	if not filename:
		filename = argv[1]
	with open(filename, 'r') as file:
		return parse(file.read())

@testable
def backtrack(matrix: M, parts=None) -> bool:
	'''
	>>> test_backtrack("""
	... F-7#F7
	... L7|FJ|
	... FJLJFJ
	... L7F7..
	... F.....
	... L-J#LJ
	... """)
	F-7#F7
	L7|FJ|
	FJLJFJ
	L7F7L7
	FJ|L7|
	L-J#LJ

	>>> test_backtrack("""
	... F-7#F7
	... L.....
	... F..JF.
	... L..7..
	... F.....
	... L-J#LJ
	... """)
	F-7#F7
	L7|FJ|
	FJLJFJ
	L7F7L7
	FJ|L7|
	L-J#LJ

	>>> test_backtrack("""
	... F7F-.....7
	... |||F..|L..
	... ..||FJL-..
	... ...LJF-..J
	... L..7#L..-7
	... F..JF-.F7|
	... |F7#L..|||
	... |||F...JLJ
	... ||||..---7
	... LJLJL----J
	... """)
	F7F-7F7F-7
	|||FJ||L7|
	||||FJL-J|
	|LJLJF---J
	L--7#L---7
	F--JF-7F7|
	|F7#L7||||
	|||F7|LJLJ
	|||||L---7
	LJLJL----J
	'''
	if parts is None:
		parts = count_parts(matrix)

	max_options = 99
	i = j = None
	for u, v in scan(matrix):
		if matrix[u][v] != '.':
			continue

		options = possibilities(matrix, u, v)
		if len(options) == 1:
			i, j = u, v
			break
		if len(options) < max_options:
			max_options = len(options)
			i, j = u, v

	if i is None or j is None:
		return True

	for possibility in possibilities(matrix, i, j):
		matrix[i][j] = possibility
		loop_size = loop(matrix, i, j)
		if loop_size > 0 and loop_size < parts + 1:
			continue

		if backtrack(matrix, parts + 1):
			return True

	matrix[i][j] = '.'
	return False

@testable
def fill(matrix: M) -> None:
	'''
	>>> test_fill("""
	... ..
	... ..
	... """)
	F7
	LJ
	>>> test_fill("""
	... ...
	... ...
	... """)
	F-7
	L-J
	>>> test_fill("""
	... ..........
	... .|.F..|...
	... ..|....-..
	... ...L.F-..J
	... L...#...-.
	... .....-...|
	... ..7#L..|..
	... |.........
	... ..||..-.-.
	... ..........
	... """)
	F7F-.....7
	|||F..|L..
	..||FJL-..
	...LJF-..J
	L..7#L..-7
	F..JF-.F7|
	|F7#L..|||
	|||F...JLJ
	||||..---7
	LJLJL----J
	'''
	changed = False
	for i, j in scan(matrix):
		if matrix[i][j] != '.':
			continue

		letters: set[str] = possibilities(matrix, i, j)

		if len(letters) == 1:
			matrix[i][j] = letters.pop()
			changed = True

	if changed:
		fill(matrix)

def main():
	matrix = parse_input()
	fill(matrix)

	print('part1\n')
	len(matrix) < 20 and show(matrix)

	print('cost:', cost(matrix))

	print('\npart2\n')

	success = backtrack(matrix)

	success or print('\nFailed to fill.\n')

	len(matrix) < 20 and show(matrix)


	print('\ncost:', cost(matrix))
	return 0 if success else 1

if __name__ == '__main__':
	exit(main())
