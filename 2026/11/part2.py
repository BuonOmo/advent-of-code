#!/usr/bin/env python
'''
We are exploring a tree. It seems to never collide (e.g. it is not a DAG but a tree,
at least by looking at the 70 first values.)

the values in the example are in the end all within the range [460 - 48 ; 460 + 48[

Overall we have to think in terms of intervals. We only split or revoke if within a specific interval
'''

from functools import reduce
from sys import argv, stderr
from collections.abc import Iterable, Collection
from itertools import chain, tee

LOG_LEVEL = {
	'warn': 2,
	'info': 3,
	'trace': 4
}['warn']

def info(*args, **kwargs):
	LOG_LEVEL >= 3 and print(*args, **kwargs, file=stderr)

def trace(*args, **kwargs):
	LOG_LEVEL >= 4 and print(*args, **kwargs, file=stderr)

def formatted_ranges(l: list[int]) -> str:
	'''
	>>> formatted_ranges([4, 5, 6, 7, 15, 21, 22, 23])
	'[range(4, 8), 15, range(21, 24)]'
	'''
	rv = []
	i = 0
	while i < len(l):
		j = i + 1
		while j < len(l) and abs(l[i] - l[j]) == abs(i-j):
			j += 1

		if j - i == 1:
			rv.append(str(l[i]))
		else:
			rv.append(str(range(l[i], l[j - 1] + 1)))
		i = j

	return '[' + ', '.join(rv) + ']'

def simplify_ranges(ranges: Iterable[range]) -> Collection[range]:
	'''
	>>> simplify_ranges([range(1, 5), range(2, 8)])
	[range(1, 8)]
	'''
	ranges = sorted(ranges, key=lambda x: x.start)
	rv = ranges[:1]
	for r in ranges[1:]:
		if rv[-1].stop >= r.start:
			rv[-1] = range(rv[-1].start, r.stop)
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

depth = 0
def bulk_rev_step(accs: Iterable[int], line: str) -> Iterable[int]:
	'''
	>>> bulk_rev_step({1, 2}, 'acc = 6 - acc if acc > 2')
	{1, 2, 4, 5}

# 	>>> bulk_rev_step({9}, 'acc = acc + -1 if acc < 10')
# 	set()
#
# 	>>> bulk_rev_step({10}, 'acc = acc + 1 if acc < 10')
# 	{9, 10}
#
# 	>>> bulk_rev_step({11}, "acc = acc + 1 if acc > 10")
# 	set()
	'''
	rhs, op, cond, condval = parse_line(line)

	result = chain.from_iterable(rev_step(acc, rhs, op, cond, condval) for acc in accs)
	# global depth
	# depth += 1
	# info(f'{depth}:', line)
	# info(f'\t   {formatted_ranges(sorted(accs))} {len(accs)=}')
	# info(f'\t=> {formatted_ranges(sorted(result))} {len(result)=}')

	return result

def range_rev_step(acc: range, line: str) -> Collection[range]:
	'''
	>>> range_rev_step(range(1, 3), 'acc = 6 - acc if acc > 2')
	[range(1, 3), range(4, 6)]

	>>> range_rev_step(range(1, 4), 'acc = 6 - acc if acc > 2')
	[range(1, 6)]

	>>> range_rev_step(range(5, 10), 'acc = 7 - acc')
	[range(-2, 3)]

	>>> range_rev_step(range(-126278, 252388), 'acc = acc + -374324 if acc > 248700')
	[range(-126278, 626712)]

	>>> range_rev_step(range(-10, 100), 'acc = acc + 50 if acc < -5')
	[range(-60, 100)]

	>>> range_rev_step(range(-292_990, 8_761_872), 'acc = acc + 883_753 if acc > -1_126_884')
	[range(-1126883, 7878119)]
	'''
	rhs, op, cond, condval = parse_line(line)

	acc1beg, acc1end = acc.start, acc.stop - 1
	acc0beg, acc0end = sorted(
		acc_x - rhs if op == '+' else rhs - acc_x
		for acc_x in [acc1beg, acc1end]
	)
	acc0: range = range(acc0beg, acc0end + 1)

	if cond is None or condval is None:
		return [acc0]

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
			trace('acc1: __ ok') # condval here should be condval + 1 in some cases, all?
			ranges.append(range(condval, acc1end + 1))
		else:
			trace('acc1: __ __')
			pass

	return simplify_ranges(ranges)

def bulk_range_rev_step(accs: Collection[range], line: str) -> Collection[range]:
	result = simplify_ranges(*range_rev_step(acc, line) for acc in accs)

	global depth
	depth += 1
	info(f'{depth}:', line)
	info(f'\t   {sorted(accs, key=lambda x: x.start)} {len(accs)=}')
	info(f'\t=> {sorted(result, key=lambda x: x.start)} {len(result)=}')
	return result

def dfs(acc, parsed_rev_lines, max_depth, depth) -> int:
	if depth == max_depth:
		return 1

	total = 0
	for child in rev_step(acc, *parsed_rev_lines[depth]):
		total += dfs(child, parsed_rev_lines, max_depth, depth + 1)
		# global max_
		# if total > max_:
		# 	max_ = total
		# 	print(max_)

	return total



def read_input(filename: str | None = None) -> str:
	from pathlib import Path
	from sys import argv

	if not filename:
		filename, = argv[1:2] or ['example']

	file = Path(__file__).resolve().parent / filename

	return file.read_text()

if __name__ == '__main__':
	input = read_input()
	how_much = int([*argv[2:3], 9999][0])

	# 87 ok
	print(reduce(bulk_range_rev_step, input.splitlines()[::-1][:87], [range(2026, 2027)])) # [range(-292990, 8761872)]
	print(reduce(bulk_range_rev_step, input.splitlines()[::-1][:88], [range(2026, 2027)])) # [range(-1126884, 7878119)]
	# Pour 88, 1 de trop (9005003)
	ranges = reduce(bulk_range_rev_step, input.splitlines()[::-1][:how_much], [range(2026, 2027)])
	print(sum(len(r) for r in ranges))
	# 142616960685504 too high
	# 142616960451960 too high
	# 142616960451768 !!!!

# 	loc_ids = reduce(bulk_rev_step, input.splitlines()[::-1][:how_much], [2026])
# 	counter, loc_ids = tee(loc_ids, 2)
# 	print(sum(1 for _ in counter))
#
# 	i = 1
#
# 	def one_more():
# 		global i, ranges, loc_ids
# 		ranges = reduce(bulk_range_rev_step, input.splitlines()[::-1][:(how_much + i)], ranges)
# 		print(sum(len(r) for r in ranges))
# 		loc_ids = reduce(bulk_rev_step, input.splitlines()[::-1][:(how_much + i)], loc_ids)
# 		counter, loc_ids = tee(loc_ids, 2)
# 		print(sum(1 for _ in counter))
# 		i += 1
#
# 	import code
# 	code.interact(local=locals())
#
# 	parsed_rev_lines = [parse_line(line) for line in input.splitlines()[::-1]][:how_much]
# 	print(dfs(2026, parsed_rev_lines, len(parsed_rev_lines), 0))
