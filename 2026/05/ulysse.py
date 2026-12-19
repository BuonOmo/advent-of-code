#!/usr/bin/env python
from __future__ import annotations

from sys import path; path.insert(0, '/Users/ody/Dev/BuonOmo/advent')

import re
from abc import ABC, abstractmethod
from collections import deque
from collections.abc import Callable, Iterable
from sys import argv

from pyutil import timed

def dbg(*args, **kwargs):
	from sys import stderr

	print(*args, **kwargs, file=stderr)

class Action(ABC):
	@classmethod
	def match(cls, token: str) -> Action:
		'''
		>>> Action.match('[3]')
		Append(3)
		>>> Action.match('[/2]')
		Div(2)
		>>> Action.match('[*5]')
		Mul(5)
		'''
		match re.findall(r'bksp|oct|->|\d|[*/]', token):
			case [x, '->', y]: return Replace(int(x), int(y))
			case ['*', x]: return Mul(int(x))
			case ['/', x]: return Div(int(x))
			case ['bksp']: return Bksp()
			case ['oct']: return Oct()
			case [x]: return Append(int(x))
			case _: raise ValueError(f'Cannot parse {token!r}')

	def __init__(self, a: int|None = None, b: int|None = None):
		self.a = a
		self.b = b

	@abstractmethod
	def run(self, state: int) -> int:
		pass

	def __call__(self, state: int) -> int:
		'''
		>>> Mul(8)(2)
		16
		'''
		return self.run(state)

	def __repr__(self) -> str:
		return f'{self.__class__.__name__}({str(self.a) if self.a else ''}{', ' + str(self.b) if self.b else ''})'

	def __ror__(self, state: int) -> int:
		'''
		>>> 8 | Div(2)
		4
		'''
		return self.run(state)

class Append(Action):
	a: int
	b: None

	def run(self, state: int) -> int:
		'''
		>>> Append(3).run(0)
		3
		>>> Append(3).run(3)
		33
		>>> Append(9).run(81)
		819
		'''
		if state == 0:
			return self.a
		return state * 10 + self.a

class Replace(Action):
	a: int
	b: int

	def run(self, state: int) -> int:
		'''
		>>> Replace(1, 8).run(101)
		808
		'''
		return int(re.sub(str(self.a), str(self.b), str(state)))

class Mul(Action):
	a: int
	b: None

	def run(self, state: int) -> int:
		'''
		>>> Mul(11).run(123)
		1353
		>>> Mul(11).run(0)
		0
		'''
		return state * self.a

class Div(Action):
	a: int
	b: None

	def run(self, state: int) -> int:
		'''
		>>> Div(7).run(118)
		16
		>>> Div(7).run(16)
		2
		'''
		return state // self.a

class Bksp(Action):
	a: None
	b: None

	def run(self, state: int) -> int:
		'''
		>>> Bksp().run(26)
		2
		>>> Bksp().run(2)
		0
		'''
		if state < 10:
			return 0
		return int(str(state)[:-1])

class Oct(Action):
	a: None
	b: None

	def run(self, state: int) -> int:
		'''
		>>> Oct().run(123)
		173
		>>> Oct().run(173)
		255
		'''
		return int(oct(state)[2:])

def bfs(actions: list[Action], start_node: int = 0, /, *, stop: Callable[[int, int], bool]) -> Iterable[int]:
	'''
	Return a list of parcoured values. But better.
	See https://cp-algorithms.com/graph/01_bfs.html

	>>> bfs01([Mul(2), Append(1)], stop=lambda _, dist: dist > 1)
	{0: 0, 1: 1}
	>>> bfs01([Mul(2)], 8000, stop=lambda val, _: val > 9999)
	{8000: 0}
	'''

	visited: dict[int, int] = {}
	distance = 0
	q0, q1 = [start_node], []
	while q0:
		current = q0.pop()

		if not stop(current, distance) and current not in visited:
			visited[current] = distance
			q1.extend(action(current) for action in actions)

		if not q0:
			distance += 1
			q0, q1 = q1, q0

	return visited.keys()


def parse(filename: str | None = None) -> list[Action]:
	if not filename:
		filename = argv[1]
	with open(filename, 'r') as file:
		return [Action.match(token) for token in file.readline().split()]

def part1() -> int:
	'''
	>>> 0 | Append(9) | Oct() | Append(9)
	119
	>>> 0 | Append(9) | Mul(9) | Append(9)
	819
	'''
	return sum(bfs(parse(), stop=lambda _, dist: dist > 3))

@timed
def part2() -> int:
	return sum(bfs(parse(), stop=lambda value, _: value > 9999))


if __name__ == '__main__':
	print(f'{part1()=}')
	print(f'{part2()=}')
