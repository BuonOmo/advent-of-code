#!/usr/bin/env python3
from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Iterable
from sys import argv
from typing import ClassVar
from collections import deque
import atexit
from itertools import cycle, pairwise
from functools import reduce
from sys import stderr


# https://ericpony.github.io/z3py-tutorial/guide-examples.htm

type R = dict[str, list[Relation]]

def generate_graphviz(nodes, order, /, *, root='X', name='graph'):
	dark_colors = cycle(['darkblue', 'brown', 'darkmagenta', 'darkgreen', 'red', 'midnightblue', 'green'])
	tab = '\t'

	with open(f'{name}.dot', 'w') as graphviz:
		graphviz.write(f'''digraph {{
		{tab}{root} [style=filled fillcolor=red fontcolor=white]
		''')

		visitedrel = set()
		for node in bfs(order, root=root):
			for rel in nodes[node]:
				if rel in visitedrel:
					continue

				visitedrel.add(rel)
				match rel:
					case Final(key=key):
						graphviz.write(
							f'{tab}{rel.key} [style=filled fillcolor=black fontcolor=white]\n'
						)
					case From(key=key, parent=parent, value=value):
						graphviz.write(
							f'{tab}{key} -> {parent} [label="{value}" color=black]\n'
							f'{tab}{parent} -> {key} [color=black]\n'
						)
					case Between(key=key, p1=p1, p2=p2):
						graphviz.write(
							f'{tab}{key} -> {{{p1} {p2}}} [style=dashed color={next(dark_colors)}]\n'
						)

		graphviz.write('}\n')

def bfs(order, /, *, root='X') -> Iterable[str]:
	q: deque[str] = deque()
	q.append(root)
	visited = set()
	while q:
		curr = q.pop()

		if curr in visited:
			continue

		visited.add(curr)
		q.extendleft(order.get(curr, []))

		yield curr

def tracefunc(fn):
	# from os import devnull
	# stderr = open(devnull, 'w') # noqa

	from sys import stderr
	import inspect

	def wrapper(*args, **kwargs):
		args_ = inspect.signature(fn).bind(*args,**kwargs).arguments
		argstr = ' '.join(f'{arg}={value!r}' for arg, value in args_.items())
		print(f'{fn.__name__}({argstr})')
		result = fn(*args, **kwargs)
		print(f'{fn.__name__}({argstr}) ==> {result!r}', file=stderr)
		return result
	return wrapper

def parse(filename: str | None = None) -> dict[str, list[Relation]]:
	if not filename:
		filename = argv[1]
	with open(filename, 'r') as file:
		return parse_all(file.read())

def parse_all(s: str) -> dict[str, list[Relation]]:
	graph: dict[str, list[Relation]] = {}
	for line in s.splitlines():
		line = line.rstrip()
		if len(line) == 0:
			continue
		current = parse_line(line)
		for node in current.nodes():
			graph.setdefault(node, [])
			graph[node].append(current)
	return graph

def parse_line(line: str) -> Relation:
	key, _, *tokens = line.split()
	match tokens:
		case ['at', value]:
			return Final(key, parse_value(value))
		case [value, 'from', parent]:
			x, y = parse_value(value)
			return From(key, parent, (x, y))
		case ['between', p1, 'and', p2]:
			return Between(key, p1, p2)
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

class Relation(ABC):
	relations: ClassVar[dict[str, list[Relation]]] = {}
	key: str

	@abstractmethod
	@tracefunc
	def result(self) -> tuple[int, int]:
		print('XXXX' * 20)
		visited.add(self.key)

	def nodes(self) -> Iterable[str]:
		yield self.key

	def others(self, node: str) -> Iterable[str]:
		return []

	def __repr__(self) -> str:
		return self.__class__.__name__ + '(' + str(', '.join(repr(v) for v in vars(self).values())) + ')'

@tracefunc
def choose(key):
	choices = Relation.relations[key]
	print(f'{choices=} {visited=}')

	if len(choices) == 1:
		# visited.add(choices[0].key)
		return choices[0]

	for choice in choices:
		if any(child in visited for child in choice.children()):
			continue

		# visited.add(choice.key)
		return choice

	raise ValueError


class Final(Relation):
	def __init__(self, key, value: tuple[int, int]):
		self.key = key
		self.value: tuple[int, int] = value

	def result(self) -> tuple[int, int]:
		super().result()
		return self.value

class From(Relation):
	def __init__(self, key, parent, value):
		self.key = key
		self.parent = parent
		self.value = value

	def nodes(self) -> Iterable[str]:
		yield from super().nodes()
		yield self.parent

	def other(self, node: str) -> str:
		if node == self.key:
			return self.parent
		elif node == self.parent:
			return self.key
		else:
			raise ValueError(f'{node} is not part of {self}')

	def others(self, node: str) -> Iterable[str]:
		yield self.other(node)


	def result(self) -> tuple[int, int]:
		super().result()
		x, y = choose(self.parent).result()
		dx, dy = self.value
		return (x + dx, y + dy)

	def __add__(self, other: From) -> From:
		'''
		>>> From('a', 'b', (1, 2)) + From('b', 'c', (2, 1))
		From('a', 'c', (3, 3))
		>>> From('a', 'b', (1, 2)) + From('c', 'b', (-2, -1))
		From('a', 'c', (3, 3))
		'''
		common = set(self.nodes()) & set(other.nodes())
		if len(common) != 1:
			raise ValueError(f'Cannot add {self} to {other}')

		# a, b = (other, self) if common == self.key else (self, other)
		common = common.pop()
		sx, sy = self.value
		ox, oy = other.value

		if   self.parent == common and other.key == common:
			return From(self.key, other.parent, (sx + ox, sy + oy))
		elif self.key == common and other.key == common:
			return From(self.parent, other.parent, (-sx + ox, -sy + oy))
		elif self.parent == common and other.parent == common:
			return From(self.key, other.key, (sx - ox, sy - oy))
		elif self.key == common and other.parent == common:
			return From(self.parent, other.key, (-sx - ox, -sy - oy))
		else:
			raise ValueError(f'Cannot add {self} to {other}')

	def __neg__(self) -> From:
		'''
		>>> -From('x','y', (12, 20))
		From('y', 'x', (-12, -20))
		'''
		x, y = self.value
		return From(self.parent, self.key, (-x, -y))

	def __eq__(self, other) -> bool:
		'''
		>>> From('x','y', (12, 20)) == From('y','x', (-12, -20))
		True
		'''
		return isinstance(other, From) and hash(other) == hash(self)

	def __hash__(self) -> int:
		'''
		>>> hash(From('x','y', (12, 20))) == hash(From('y','x', (-12, -20)))
		1
		'''
		a, b = self.nodes()
		x, y = self.value

		if a > b:
			return hash((b, a, -x, -y))
		else:
			return hash((a, b, x, y))



class Between(Relation):
	p1: str
	p2: str

	def __init__(self, key, p1, p2):
		self.key = key
		self.p1 = p1
		self.p2 = p2

	def nodes(self) -> Iterable[str]:
		yield from super().nodes()
		yield self.p1
		yield self.p2


	def others(self, node: str) -> tuple[str, str]:
		filtered = tuple(n for n in [self.p1, self.key, self.p2] if n != node)
		if len(filtered) != 2:
			raise ValueError(f'{node} is not part of {self}')
		return filtered

	def result(self) -> tuple[int, int]:
		super().result()
		x1, y1 = choose(self.p1).result()
		x2, y2 = choose(self.p2).result()

		return ((x1 + x2) // 2, (y1 + y2) // 2)


def dijkstra(nodes, /, *, root='X'):
	'''
	>>> dijkstra({
	... 	'A': [From('A', 'B', (12, 21))],
	... 	'B': [From('A', 'B', (12, 21)), From('B', 'C', (1, 1))],
	... 	'C': [From('B', 'C', (1, 1)), From('D', 'C', (2, 0))],
	... 	'D': [From('D', 'C', (2, 0))],
	... }, root='A')
	({'B': ['A'], 'C': ['B'], 'D': ['C']}, {'A': ['B'], 'B': ['C'], 'C': ['D']})
	>>> dijkstra(parse_all("""
	... X is between P and T
	... W is +166,-60 from P
	... T is -166,+60 from F
	... G is between F and W
	... """))
	({'P': ['X'], 'T': ['X'], 'W': ['P'], 'F': ['T'], 'G': ['W', 'F']}, {'X': ['P', 'T'], 'P': ['W'], 'T': ['F'], 'W': ['G'], 'F': ['G']})
	'''
	dist = {}
	prev = {}
	succ = {}
	queue = []

	for node in nodes:
		dist[node] = float('inf')
		queue.append(node)
	dist[root] = 0

	while queue:
		current = min(queue, key=dist.__getitem__)
		queue.remove(current)

		for rel in nodes[current]:
			for other in rel.others(current):
				d = dist[current] + 1
				if d < dist[other]:
					dist[other] = d
					prev[other] = [current]
					succ.setdefault(current, [])
					succ[current].append(other)
				elif d == dist[other]:
					succ.setdefault(current, [])
					succ[current].append(other)
					prev.setdefault(other, [])
					prev[other].append(current)

	return prev, succ



def group_same_between(rels: R, node='X') -> R:
	'''
	>>> group_same_between(parse_all("""
	... X is between A and B
	... Y is between A and B
	... """))
	{'X': [From('X', 'Y', (0, 0))], 'Y': [From('X', 'Y', (0, 0))]}
	'''

	for r1 in rels[node]:
		if not isinstance(r1, Between):
			continue

		any_other = r1.others(node)[0]

		for r2 in rels[any_other]:
			if not isinstance(r2, Between):
				continue

			if sum(1 for u, v in zip(r1.nodes(), r2.nodes()) if u == v) == 2:
				same = r2
				break
		else:
			continue

		d1, d2 = next(((u, v) for u, v in zip(r1.nodes(), r2.nodes()) if u != v))

		noop = From(d1, d2, (0, 0))
		a, b = same.others(d2)
		if len(rels[a]) == 2 and len(rels[b]) == 2:
			del rels[a]
			del rels[b]
			rels[d1][rels[d1].index(r1)] = noop
			rels[d2][rels[d2].index(r2)] = noop
		else:
			rels[d1].append(noop)
			rels[d2].append(noop)

	return rels




def group_translated_circles(rels: R, node='X') -> R:
	'''
	>>> group_translated_circles(parse_all("""
	... X is between P and T
	... W is +166,-60 from P
	... T is -166,+60 from F
	... G is between F and W
	... """))
	{'X': [From('X', 'G', (-166, 60))], 'G': [From('X', 'G', (-166, 60))]}
	'''
	for rel in rels[node]:
		if not isinstance(rel, Between):
			continue

		if rel.key != node: # Must be in the center
			continue

		for p1_rel in rels[rel.p1]:
			if not isinstance(p1_rel, From):
				continue

			if p1_rel.key != rel.p1:
				p1_rel = -p1_rel

			for p2_rel in rels[rel.p2]:
				if not isinstance(p2_rel, From):
					continue

				if p2_rel.key != rel.p2:
					p2_rel = -p2_rel

				if p2_rel.value == p1_rel.value:
					p1_to = p1_rel.parent
					p2_to = p2_rel.parent
					translation_value = p1_rel.value
					break
			else:
				continue
			break
		else:
			continue

		for r in rels[p1_to]:
			if isinstance(r, Between) and len({r.p1, r.p2} & {p1_to, p2_to}) == 2:
				translate_to = r
				break
		else:
			continue

		translation = From(node, translate_to.key, translation_value)

		can_del_1 = len(rels[rel.p1]) == 2 and len(rels[p1_to]) == 2
		can_del_2 = len(rels[rel.p2]) == 2 and len(rels[p2_to]) == 2

		if can_del_1 and can_del_2:
			del rels[rel.p1]
			del rels[p1_to]
			del rels[rel.p2]
			del rels[p2_to]

			rels[node][rels[node].index(rel)] = translation
			rels[translate_to.key][rels[translate_to.key].index(translate_to)] = translation
		else:
			rels[node].append(translation)
			rels[translate_to.key].append(translation)


	return rels
# def bfs(nodes: dict[str, list[Relation]], /, *, start='X'):
# 	'''
# 	>>> bfs({
# 	... 	'A': [From('A', 'B', (12, 21))],
# 	... 	'B': [From('A', 'B', (12, 21)), From('B', 'C', (1, 1))],
# 	... 	'C': [From('B', 'C', (1, 1)), From('D', 'C', (2, 0))],
# 	... 	'D': [From('D', 'C', (2, 0))],
# 	... }, start='A')
# 	({'B': 'A', 'C': 'B', 'D': 'C'}, {'A': 'B', 'B': 'C', 'C': 'D'})
# 	>>> bfs(parse_all("""
# 	... X is between P and T
# 	... W is +166,-60 from P
# 	... T is -166,+60 from F
# 	... G is between F and W
# 	... """))
# 	'''
# 	queue = deque([start])
# 	visited = set()
# 	relvisited = set()
# 	prev: dict[str, str] = {}
# 	succ: dict[str, list[str]] = {}
# 	while queue:
# 		current = queue.popleft()
#
# 		for rel in nodes[current]:
# 			if rel in relvisited:
# 				continue
#
# 			relvisited.add(rel)
# 			for other in rel.others(current):
# 				if other not in visited:
# 					queue.append(other)
# 					prev[other] = current
# 					succ.setdefault(current, [])
# 					succ[current].append(other)
# 					visited.add(current)
#
#
# 	return prev, succ
#

def group_consecutive_froms(rels: R, node='X') -> R:
	'''
	>>> group_consecutive_froms({
	... 	'X': [From('X', 'Y', (12, 21))],
	... 	'Y': [From('X', 'Y', (12, 21)), From('Y', 'Z', (1, 1))],
	... 	'Z': [From('Y', 'Z', (1, 1))]
	... })
	{'X': [From('X', 'Z', (13, 22))], 'Z': [From('X', 'Z', (13, 22))]}
	>>> group_consecutive_froms({
	... 	'A': [From('A', 'B', (12, 21))],
	... 	'B': [From('A', 'B', (12, 21)), From('B', 'C', (1, 1))],
	... 	'C': [From('B', 'C', (1, 1)), From('D', 'C', (2, 0))],
	... 	'D': [From('D', 'C', (2, 0))],
	... }, node='A')
	{'A': [From('A', 'D', (11, 22))], 'D': [From('A', 'D', (11, 22))]}
	'''
	while True:
		modifying = False
		for rel in rels[node]:
			if not isinstance(rel, From):
				continue

			if len(rels[rel.other(node)]) != 2:
				continue

			a, b = rels[rel.other(node)]

			if b == rel:
				a, b = (b, a)

			if a != rel:
				continue

			if not isinstance(b, From):
				continue

			modifying = True
			next_node = rel.other(node)
			after_node = b.other(next_node)

			chain = a + b

			rels[node][rels[node].index(a)] = chain
			rels[after_node][rels[after_node].index(b)] = chain
			del rels[next_node]

		if not modifying:
			break
	return rels


if __name__ == '__main__':
	print('See solver.py for actual solution.')
	nodes: dict[str, list[Relation]] = parse()
	root = 'X'
	_, order = dijkstra(nodes, root=root)

	for node in bfs(order, root=root):
		if node not in nodes:
			continue
		nodes = group_consecutive_froms(nodes, node)

	for node in bfs(order, root=root):
		if node not in nodes:
			continue

		nodes = group_translated_circles(nodes, node)

	for node in bfs(order, root=root):
		if node not in nodes:
			continue

		nodes = group_same_between(nodes, node)

	_, order = dijkstra(nodes, root=root)
	generate_graphviz(nodes, order, root=root, name='graph')
