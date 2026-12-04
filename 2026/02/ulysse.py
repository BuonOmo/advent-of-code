#!/usr/bin/env python3

from sys import argv

def distance(s) -> int:
	'''
	>>> distance('roygbv')
	11
	>>> distance('vbgyor')
	30
	>>> distance('vvvvvv')
	35
	'''
	order = 'roygbvroygbv'
	prev = 'r'
	distance = 0
	for letter in s:
		distance += order.index(letter, order.index(prev) + 1) - order.index(prev)
		prev = letter

	return distance

def rearrange(s, debug=False) -> int:
	'''
	>>> rearrange('vrvbvg', debug=True)
	rvvvbg
	33
	>>> rearrange('groovyyoyo')
	55
	>>> rearrange('roygbvroygbvroygbv')
	103
	'''
	rearranged = ''.join(sorted(s, key='rvbgyo'.index))
	if debug:
		print(rearranged)
	return distance(rearranged)


def parse(filename: str | None = None) -> str:
	if not filename:
		filename = argv[1]
	with open(filename, 'r') as file:
		for line in file:
			return line.strip() # one line

if __name__ == '__main__':
	print(f'part1: {distance(parse())}')
	print(f'part2: {rearrange(parse())}')
