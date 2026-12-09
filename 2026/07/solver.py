#!uv run
# /// script
# requires-python = ">=3.15"
# dependencies = [
#     "sympy>=1.14.0",
# ]
# ///

from sympy import *
from sys import argv


symbol_cache = {}
def fetch(s: str):
	if s not in symbol_cache:
		symbol_cache[s] = symbols(s)

	return  symbol_cache[s]

def parse(filename: str | None = None) -> dict[str, list[Eq]]:
	if not filename:
		filename = argv[1]
	with open(filename, 'r') as file:
		return parse_all(file.read())

def parse_all(s: str) -> dict[str, list[Eq]]:
	graph: dict[str, list[Eq]] = {}
	for line in s.splitlines():
		line = line.rstrip()
		if len(line) == 0:
			continue
		current = parse_line(line)
		for node in current.free_symbols:
			graph.setdefault(str(node), [])
			graph[str(node)].append(current)
	return graph

def parse_line(line: str) -> Eq:
	key, _, *tokens = line.split()
	skey = fetch(key)
	match tokens:
		case ['at', value]:
			x, y = parse_value(value)
			return Eq(skey, x + I * y)
		case [value, 'from', parent]:
			x, y = parse_value(value)
			return Eq(skey, (x + I * y) + fetch(parent))
		case ['between', p1, 'and', p2]:
			return Eq(2 * skey, fetch(p1) + fetch(p2))
		case _:
			raise ValueError(f'could not parse {line!r}')

def parse_value(s: str) -> tuple[int, int]:
	'''
	>>> parse_value('+17,-161')
	(17, -161)
	>>> parse_value('10606,13707')
	(10606, 13707)
	'''
	a, b = map(int, s.split(','))
	return (a , b)


def resolve(syms, key='SHOVEL'):
	'''
	>>> resolve(parse_all("""
	... A is at 10606,13707
	... B is +17,-161 from A
	... """), key='B')
	10623 + 13546*I
	'''
	eqs = [*v for v in syms.values()]
	result = solve([*v for v in syms.values()], {s for eq in eqs for s in eq.free_symbols})
	return result[fetch(key)]

if __name__ == '__main__':
	# part1
	# example: 10185,13797
	# input: 14500,16325
	# part2
	#
	print(resolve(parse(), 'X'))
