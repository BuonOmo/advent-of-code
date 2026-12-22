from sys import stderr, argv
from os import environ
from typing import Callable
from collections.abc import Iterable, Iterator

# import code; code.interact(local=dict(globals(), **locals()))

LOG_LEVEL = {
	'warn': 2,
	'info': 3,
	'trace': 4
}[environ.get('LOG_LEVEL', environ.get('L', 'warn'))]

def info(*args, **kwargs):
	LOG_LEVEL >= 3 and print(*args, **kwargs, file=stderr)

def trace(*args, **kwargs):
	LOG_LEVEL >= 4 and print(*args, **kwargs, file=stderr)

def read_input(filename: str | None = None) -> str:
	from pathlib import Path

	if not filename:
		filename, = argv[1:2] or ['example']

	file = Path.cwd() / filename

	return file.read_text()

def timer(func: Callable, *args, **kwargs):
	'''
	hyperfine-like analysis, quite dull for now.
	'''
	from time import perf_counter_ns as t
	from statistics import fmean, stdev

	min_run_count = 2
	global_start = t()

	times = []

	for _ in range(min_run_count):
		start = t()
		rv = func(*args, **kwargs)
		times.append(t() - start)

	if t() - global_start < 3e9:
		total_run_count = 3e9 / fmean(times)

		for _ in range(int(total_run_count) - len(times)):
			start = t()
			func(*args, **kwargs)
			times.append(t() - start)

	print(f"{func.__name__} => {fmean(times) / 1e9:.3f} ± {stdev(times) / 1e9:.3f}")
	return rv

def timed(func: Callable):
	def wrapper(*args, **kwargs):
		return timer(func, *args, **kwargs)
	return wrapper

def find[T](func: Callable[[T], object], haystack: Iterable[T]) -> T | None:
	'''
	Return the first `item` that is truthy when calling `func(item)`, or
	`None` if not found.
	'''
	return next((needle for needle in haystack if func(needle)), None)


def chunk[T, U](func: Callable[[T], U], array: Iterable[T]) -> Iterator[tuple[U, list[T]]]:
	'''
	>>> it = chunk(lambda x: x // 3, range(0, 10))
	>>> next(it)
	(0, [0, 1, 2])
	'''
	first = True
	curr = []
	for item in array:
		if first:
			first = False
			category = func(item)
			curr.append(item)
			continue

		new_category = func(item)

		if new_category == category:
			curr.append(item)
		else:
			yield category, curr[:]
			category = new_category
			curr.clear()
			curr.append(item)

	yield category, curr
