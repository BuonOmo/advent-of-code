#!/usr/bin/env python3
from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Iterable
from sys import argv
from typing import ClassVar

def tracefunc(fn):
	# from os import devnull
	# stderr = open(devnull, 'w') # noqa

	from sys import stderr
	import inspect

	def wrapper(*args, **kwargs):
		result = fn(*args, **kwargs)
		args = inspect.signature(fn).bind(*args,**kwargs).arguments
		argstr = ' '.join(f'{arg}={value!r}' for arg, value in args.items())
		print(f'{fn.__name__}({argstr}) ==> {result!r}', file=stderr)
		return result
	return wrapper

def parse(filename: str | None = None) -> Iterable[Relation]:
	if not filename:
		filename = argv[1]
	with open(filename, 'r') as file:
		for line in file:
			yield parse_line(line.rstrip())

def parse_line(line: str) -> Relation:
	key, _, *tokens = line.split()
	match tokens:
		case ['at', value]:
			return Final(key, parse_value(value))
		case [value, 'from', parent]:
			return From(key, parent, parse_value(value))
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
	relations: ClassVar[dict[str, Relation]] = {}
	key: str

	@abstractmethod
	@tracefunc
	def result(self) -> tuple[int, int]:
		pass

	def __repr__(self) -> str:
		return self.__class__.__name__ + str(vars(self))

class Final(Relation):
	def __init__(self, key, value: tuple[int, int]):
		self.key = key
		self.value: tuple[int, int] = value

	@tracefunc
	def result(self) -> tuple[int, int]:
		return self.value

class From(Relation):
	def __init__(self, key, parent, value):
		self.key = key
		self.parent = parent
		self.value = value

	@tracefunc
	def result(self) -> tuple[int, int]:
		x, y = self.relations[self.parent].result()
		dx, dy = self.value
		return (x + dx, y + dy)


class Between(Relation):
	def __init__(self, key, p1, p2):
		self.key = key
		self.p1 = p1
		self.p2 = p2

	@tracefunc
	def result(self) -> tuple[int, int]:
		x1, y1 = self.relations[self.p1].result()
		x2, y2 = self.relations[self.p2].result()

		return ((x1 + x2) // 2, (y1 + y2) // 2)

if __name__ == '__main__':
	for rel in parse():
		Relation.relations[rel.key] = rel

	print(f'SHOVEL: {Relation.relations['SHOVEL'].result()}')
