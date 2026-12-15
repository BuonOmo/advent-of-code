#!/usr/bin/env python

from functools import reduce
from sys import argv, stderr
from collections.abc import Iterable, Collection
from typing import Callable
from itertools import chain, tee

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

def simplify_ranges(ranges: Iterable[range]) -> Collection[range]:
	'''
	>>> simplify_ranges([range(1, 5), range(2, 8)])
	[range(1, 8)]
	>>> simplify_ranges([range(1, 8), range(2, 4)])
	[range(1, 8)]
	'''
	ranges = sorted(ranges, key=lambda x: x.start)
	rv = ranges[:1]
	for r in ranges[1:]:
		if rv[-1].stop >= r.start:
			rv[-1] = range(rv[-1].start, max(rv[-1].stop, r.stop))
		else:
			rv.append(r)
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

def range_rev_step(acc: range, rhs, op, cond, condval) -> Collection[range]:
	acc1beg, acc1end = acc.start, acc.stop - 1
	acc0beg, acc0end = sorted(
		acc_x - rhs if op == '+' else rhs - acc_x
		for acc_x in [acc1beg, acc1end]
	)

	if cond is None or condval is None:
		return [range(acc0beg, acc0end + 1)]

	ranges = []

	condval_diff = 1 if cond == '__gt__' else -1

	if getattr(acc0beg, cond)(condval):
		if getattr(acc0end, cond)(condval):
			trace('acc0: ok ok')
			ranges.append(range(acc0beg, acc0end + 1))
		else:
			trace('acc0: ok __')
			ranges.append(range(acc0beg, condval + condval_diff + 1))
	else:
		if getattr(acc0end, cond)(condval):
			trace('acc0: __ ok')
			ranges.append(range(condval + condval_diff, acc0end + 1))
		else:
			trace('acc0: __ __')
			pass

	if not getattr(acc1beg, cond)(condval):
		if not getattr(acc1end, cond)(condval):
			trace('acc1: ok ok')
			ranges.append(range(acc1beg, acc1end + 1))
		else:
			trace('acc1: ok __')
			ranges.append(range(acc1beg, condval + 1))
	else:
		if not getattr(acc1end, cond)(condval):
			trace('acc1: __ ok')
			ranges.append(range(condval, acc1end + 1))
		else:
			trace('acc1: __ __')
			pass

	return simplify_ranges(ranges)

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

def bulk_range_rev_step(accs: Collection[range], line: str) -> Collection[range]:
	'''
	>>> bulk_range_rev_step([range(1, 3)], 'acc = 6 - acc if acc > 2')
	[range(1, 3), range(4, 6)]

	>>> bulk_range_rev_step([range(1, 4)], 'acc = 6 - acc if acc > 2')
	[range(1, 6)]

	>>> bulk_range_rev_step([range(5, 10)], 'acc = 7 - acc')
	[range(-2, 3)]

	>>> bulk_range_rev_step([range(-126278, 252388)], 'acc = acc + -374324 if acc > 248700')
	[range(-126278, 626712)]

	>>> bulk_range_rev_step([range(-10, 100)], 'acc = acc + 50 if acc < -5')
	[range(-60, 100)]

	>>> bulk_range_rev_step([range(-292_990, 8_761_872)], 'acc = acc + 883_753 if acc > -1_126_884')
	[range(-1126883, 7878119)]
	'''
	rhs, op, cond, condval = parse_line(line)

	result = simplify_ranges(*range_rev_step(acc, rhs, op, cond, condval) for acc in accs)

	info(line)
	info(lambda: f'\t   {sorted(accs, key=lambda x: x.start)} {len(accs)=}')
	info(lambda: f'\t=> {sorted(result, key=lambda x: x.start)} {len(result)=}')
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

	min_run_count = 10
	global_start = t()

	times = []

	for _ in range(min_run_count):
		start = t()
		func()
		times.append(t() - start)

	if t() - global_start < 3 * 1e9:
		# TODO: compute required iterations
		pass

	print(f"{fmean(times) / 1e9:.3f} ± {stdev(times) / 1e9:.3f}")


if __name__ == '__main__':
	import timeit
	input = read_input()
	timer(lambda: reduce(bulk_range_rev_step, input.splitlines()[::-1], [range(2026, 2027)]))
	ranges = reduce(bulk_range_rev_step, input.splitlines()[::-1], [range(2026, 2027)])
	print(sum(len(r) for r in ranges))
