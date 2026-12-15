#!/usr/bin/env python

from functools import reduce
from sys import argv, stderr
from collections.abc import Iterable, Collection
from typing import Callable

type Range = tuple[int, int]

LOG_LEVEL = {
	'warn': 2,
	'info': 3,
	'trace': 4
}['warn']

def info(*args, **kwargs):
	if LOG_LEVEL < 3:
		return

	if len(args) == 1 and callable(args[0]):
		print(args[0](), **kwargs, file=stderr)
	else:
		print(*args, **kwargs, file=stderr)

def trace(*args, **kwargs):
	if LOG_LEVEL < 4:
		return

	if len(args) == 1 and callable(args[0]):
		print(args[0](), **kwargs, file=stderr)
	else:
		print(*args, **kwargs, file=stderr)

def sort_and_merge(l1, l2):
	rv = []
	last = None
	i = j = 0
	imax = len(l1)
	jmax = len(l2)

	while i < imax and j < jmax:
		to_append = None

		if l1[i] is None:
			i+=1
		elif l2[j] is None:
			j+=1
		elif l1[i][0] <= l2[j][0]:
			to_append = l1[i]
			i += 1
		else:
			to_append = l2[j]
			j += 1

		if to_append:
			if last is None or last[1] + 1 < to_append[0]:
				rv.append(last := to_append)
			else:
				last = (last[0], max(last[1], to_append[1]))
				rv[-1] = last

	l, i, imax = (l1, i, imax) if i < imax else (l2, j, jmax)

	while i < imax:
		if l[i] is None:
			pass
		elif last is None or last[1] + 1 < l[i][0]:
			rv.append(last := l[i])

		else:
			last = (last[0], max(last[1], l[i][1]))
			rv[-1] = last

		i += 1

	return rv

def parse_line(line: str) -> tuple[int, str, str | None, int | None]:
	'''
	>>> parse_line('acc = acc + 1 if acc > 2380')
	(1, '+', '__gt__', 2380)
	>>> parse_line('acc = 4765 - acc if acc < 2382')
	(4765, '-', '__lt__', 2382)
	>>> parse_line('acc = acc + 513')
	(513, '+', None, None)
	'''
	tokens = line.split()
	match tokens[:5]:
		case ['acc', '=', 'acc', '+', x]:
			op = '+'
			rhs = int(x)
		case ['acc', '=', x, '-', 'acc']:
			op = '-'
			rhs = int(x)
		case _:
			raise ValueError

	match tokens[5:]:
		case ['if', 'acc', '>', x]:
			cond = '__gt__'
			condval = int(x)
		case ['if', 'acc', '<', x]:
			cond = '__lt__'
			condval = int(x)
		case _:
			cond = None
			condval = None

	return (rhs, op, cond, condval)

def rev_step(acc, rhs, op, cond, condval) -> Iterable[int]:
	acc0: int = acc - rhs if op == '+' else rhs - acc

	if not cond:
		yield acc0
		return

	if getattr(acc0, cond)(condval):
		yield acc0

	if not getattr(acc, cond)(condval):
		yield acc

def bulk_rev_step(accs: Collection[int], line: str) -> Collection[int]:
	'''
	>>> bulk_rev_step({1, 2}, 'acc = 6 - acc if acc > 2')
	{1, 2, 4, 5}

	>>> bulk_rev_step({9}, 'acc = acc + -1 if acc < 10')
	set()

	>>> bulk_rev_step({10}, 'acc = acc + 1 if acc < 10')
	{9, 10}

	>>> bulk_rev_step({11}, "acc = acc + 1 if acc > 10")
	set()
	'''
	rhs, op, cond, condval = parse_line(line)

	return {*rev_step(acc, rhs, op, cond, condval) for acc in accs}

def bulk_range_rev_step(acc1s: list[Range], line: str) -> list[Range]:
	'''
	>>> bulk_range_rev_step([(1, 2)], 'acc = 6 - acc if acc > 2')
	[(1, 2), (4, 5)]

	>>> bulk_range_rev_step([(1, 3)], 'acc = 6 - acc if acc > 2')
	[(1, 5)]

	>>> bulk_range_rev_step([(5, 9)], 'acc = 7 - acc')
	[(-2, 2)]

	>>> bulk_range_rev_step([(-126278, 252387)], 'acc = acc + -374324 if acc > 248700')
	[(-126278, 626711)]

	>>> bulk_range_rev_step([(-10, 99)], 'acc = acc + 50 if acc < -5')
	[(-60, 99)]

	>>> bulk_range_rev_step([(-292_990, 8_761_871)], 'acc = acc + 883_753 if acc > -1_126_884')
	[(-1126883, 7878118)]
	'''
	rhs, op, cond, condval = parse_line(line)

	acc0s = (
		[(a - rhs, b - rhs) for a, b in acc1s]
		if op == '+' else
		[(rhs - b, rhs - a) for a, b in acc1s[::-1]]
	) # List is sorted.

	if cond is None or condval is None:
		result = acc0s
	else:
		condval_diff = 1 if cond == '__gt__' else -1
		imax = len(acc1s)
		i = 0
		while i < imax:
			acc1beg, acc1end = acc1s[i]
			if not getattr(acc1beg, cond)(condval):
				if getattr(acc1end, cond)(condval):
					# a, b = sorted([acc1beg, condval])
					acc1s[i] = (acc1beg, condval)
			else:
				if not getattr(acc1end, cond)(condval):
					# a, b = sorted([condval, acc1end])
					acc1s[i] = (condval, acc1end)
				else:
					acc1s[i] = None
			i+=1

		imax = len(acc0s)
		i = 0
		while i < imax:
			acc0beg, acc0end = acc0s[i]
			if getattr(acc0beg, cond)(condval):
				if not getattr(acc0end, cond)(condval):
					# a, b = sorted([acc0beg, condval + condval_diff])
					acc0s[i] = (acc0beg, condval + condval_diff)
			else:
				if getattr(acc0end, cond)(condval):
					# a, b = sorted([condval + condval_diff, acc0end])
					acc0s[i] = (condval + condval_diff, acc0end)
				else:
					acc0s[i] = None
			i+=1

		result = sort_and_merge(acc0s, acc1s)

	info(line)
	info(lambda: f'\t   {sorted(filter(None, acc1s), key=lambda x: x[0])} {len(acc1s)=}')
	info(lambda: f'\t=> {sorted(result, key=lambda x: x[0])} {len(result)=}')
	return result

def read_input(filename: str | None = None) -> str:
	from pathlib import Path
	from sys import argv

	if not filename:
		filename, = argv[1:2] or ['example']

	file = Path(__file__).resolve().parent / filename

	return file.read_text()

def timer(func: Callable):
	from time import perf_counter_ns as t
	from statistics import fmean, stdev

	min_run_count = 2
	global_start = t()

	times = []

	for _ in range(min_run_count):
		start = t()
		func()
		times.append(t() - start)

	if t() - global_start < 3e9:
		total_run_count = 3e9 / fmean(times)

		for _ in range(int(total_run_count) - len(times)):
			start = t()
			func()
			times.append(t() - start)

	print(f"{fmean(times) / 1e9:.3f} ± {stdev(times) / 1e9:.3f}")


if __name__ == '__main__':
	import timeit
	input = read_input()
	timer(lambda: reduce(bulk_range_rev_step, input.splitlines()[::-1], [(2026, 2026)]))
	ranges = reduce(bulk_range_rev_step, input.splitlines()[::-1], [(2026, 2026)])

	print(sum(b - a + 1 for a, b in ranges))
