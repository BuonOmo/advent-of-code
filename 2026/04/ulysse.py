#!/usr/bin/env python3

from os import devnull
from sys import argv

# from sys import stderr
stderr = open(devnull, 'w') # noqa


def tracefunc(fn):
	import inspect

	def wrapper(*args, **kwargs):
		result = fn(*args, **kwargs)
		args = inspect.signature(fn).bind(*args,**kwargs).arguments
		argstr = ' '.join(f'{arg}={value!r}' for arg, value in args.items())
		print(f'{fn.__name__}({argstr}) ==> {result!r}', file=stderr)
		return result
	return wrapper


def shortest_sequence(seq: str) -> str:
	'''
	>>> shortest_sequence('rgbrgbrgbr')
	'rgb'
	>>> shortest_sequence('?rv')
	'vr'
	>>> shortest_sequence('o??v???y')
	'o?yv?'
	>>> shortest_sequence('??bg?v??')
	'?vbg'
	>>> shortest_sequence('??b?????')
	'b'
	>>> shortest_sequence('???')
	'?'

	Trailing `?` are whatever. Head `?` are just a pattern rotation. So this is true:

	>>> all(len(shortest_sequence(line)) <= max([len(line.strip('?')), 1]) for line in parse('example'))
	True
	'''
	from functools import reduce
	from itertools import batched


	_old_len = len(seq)
	seq = seq.lstrip('?')
	rotation =  len(seq) - _old_len
	seq = seq.rstrip('?') # might be useless, but clearer for now.

	if len(seq) == 0:
		return '?'

	for i in range(1, len(seq)):
		batches = list(map(''.join, batched(seq, i)))
		pattern = reduce(match_sequences, batches)
		if pattern:
			return pattern

	return seq[rotation:] + seq[0:rotation]

@tracefunc
def match_sequences(seqa, seqb):
	'''
	>>> match_sequences('?oo', 'f??')
	'foo'
	>>> match_sequences('?', 'x')
	'x'
	>>> match_sequences('r', 'v') is None
	True
	'''
	from itertools import zip_longest


	if not seqa or not seqb:
		return

	rv = ''
	for a, b in zip_longest(seqa, seqb, fillvalue='?'):
		match (a, b):
			case (x, y) if x == y:
				rv += x
			case ('?', x) | (x, '?'):
				rv += x
			case _:
				return None
	return rv

def parse(filename: str | None = None):
	if not filename:
		filename = argv[1]
	with open(filename, 'r') as file:
		for line in file:
			yield line.strip()

if __name__ == '__main__':
	print('part1:', sum(len(shortest_sequence(line)) for line in parse()))
	part2input = ''.join(parse())
	print('part2:', len(shortest_sequence(part2input)))
