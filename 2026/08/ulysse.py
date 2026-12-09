#!/usr/bin/env python3

from sys import argv
import math


def parse(filename: str | None = None) -> tuple[str, int, int]:
	if not filename:
		filename = argv[1]
	with open(filename, 'r') as file:
		seed = file.readline().split(': ')[1].rstrip()
		start = int(file.readline().split(': ')[1].rstrip()) - 1
		length = int(file.readline().split(': ')[1].rstrip())
		return (seed, start, length)

def steps(s, n):
	'''
	>>> steps('abcde', 0)
	'abcde'
	>>> steps('abcde', 2)
	'abcdeacb'
	'''
	for i in range(n):
		s = step(s, i)

	return s

def step(current, n):
	'''
	>>> step('abcde', 0)
	'abcdea'

	>>> step('abcdea', 1)
	'abcdeacb'

	>>> step('abcdeacb', 2)
	'abcdeacbedc'

	>>> step('abcdeacbedc', 3)
	'abcdeacbedccaed'
	'''
	if n == 0:
		return current + current[0]
	return current + current[n*2:n - 1:-1]


def size(seed, n):
	'''
	>>> size('abcde', 0)
	5
	>>> size('abcde', 1)
	6
	>>> size('abcde', 2)
	8
	>>> size('abcde', 3)
	11
	>>> size('abcde', 4)
	15
	'''
	return len(seed) + (n * (n + 1)) // 2


def step_at(seed, pos: int) -> int:
	'''
	>>> [step_at('abcde', i) for i in range(21)]
	[0, 0, 0, 0, 0, 1, 2, 2, 3, 3, 3, 4, 4, 4, 4, 5, 5, 5, 5, 5, 6]
	>>> step_at('abcde', 2)
	0
	>>> step_at('abcde', 5)
	1
	>>> step_at('abcde', 6)
	2
	>>> step_at('abcde', 6)
	2
	>>> {step_at('abcde', len(steps('abcde', 5)) + i) for i in range(6)}
	{6}
	'''
	if pos < len(seed):
		return 0

	sum = pos - len(seed)

	return int((math.sqrt(1 + 8 * sum) - 1) / 2) + 1

def char(seed, pos):
	'''
	>>> char('abcde', 4)
	'e'
	>>> char('abcde', 5)
	'a'
	>>> char('abcde', 6)
	'c'
	>>> char('abcde', 10)
	'c'
	>>> char('abcde', 12)
	'a'
	'''
	current_step = step_at(seed, pos)

	if current_step == 0:
		return seed[pos]

	current_size = size(seed, current_step - 1)
	char_from = 2 * current_step - 1 - (pos - current_size + 1)
	return char(seed, char_from)



def part1():
	seed, start, length = parse()

	i = 0
	while len(seed) < start + length:
		seed = step(seed, i)
		i+=1

	return seed[start:start + length]

def part2():
	'''
	>>> from sys import argv
	>>> argv[1] = 'example'
	>>> part2()
	'edebcaac'
	'''
	seed, start, length = parse()
	start += 100000000000000

	rv = ''
	for i in range(start, start + length):
		rv += char(seed, i)
	return rv

if __name__ == '__main__':
	print(part2())
