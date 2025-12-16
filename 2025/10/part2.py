#!/usr/bin/env python3

from collections import deque
from pprint import pp
from sys import argv
from time import time

type state = list[int]
type button = list[int]

def bench(method):
	"""
	from time import sleep
	bench(sleep)(1)
	"""
	def fn(*args):
		t0 = time()
		r = method(*args)
		t1 = time()
		print(f'{method.__name__} took {(t1 - t0) * 1_000:.3f} ms')
		return r
	return fn


class Machine:
	def __init__(self, line: str):
		"""
		>>> Machine('[.##.] (3) (1,3) (2) {3,5,4,7}').final_state
		[3, 5, 4, 7]
		>>> Machine('[.##.] (3) (1,3) (2) {3,5,4,7}').buttons
		[[3], [1, 3], [2]]
		>>> Machine('[.##.] (3) (1,3) (2) {3,5,4,7}').initial_state
		[0, 0, 0, 0]
		"""
		lights, *buttons, joltage = line.split(' ')
		self.final_state: state = [int(j) for j in joltage[1:-1].split(',')]
		self.buttons: list[button] = [
			[int(val) for val in button[1:-1].split(',')] for button in buttons
		]
		self.initial_state: state = [0] * len(self.final_state)


def joli(state: state) -> str:
	"""
	>>> joli([1, 3])
	'{1,3}'
	>>> joli([13])
	'{13}'
	"""
	return f'{{{','.join(str(a) for a in state)}}}'


def neighbors(state: state, buttons: list[button]) -> list[state]:
	"""
	>>> neighbors(state=[1, 2], buttons=[[0], [0, 1], [1]])
	[[0, 2], [0, 1], [1, 1]]
	"""
	neighbors = []
	for button in buttons:
		new_state = state[:]
		for i in button:
			new_state[i] = state[i] - 1
		neighbors.append(new_state)
	return neighbors


@bench
def bfs(machine: Machine) -> int:
	"""
	>>> bfs(Machine("[.##.] (3) (1,3) (2) (2,3) (0,2) (0,1) {3,5,4,7}"))
	10
	"""
	q = deque()
	visited = {joli(machine.initial_state)}
	q.append(machine.initial_state)
	rv = 0
	while q:
		v = q.popleft()
		rv += 1
		if v == machine.final_state:
			return rv
		if any(v[i] > machine.final_state[i] for i in range(len(v))):
			# On dépasse la valeur souhaitée.
			continue
		for w in neighbors(v, machine.buttons):
			jw = joli(w)
			if jw not in visited:
				visited.add(jw)
				q.append(w)
	raise ValueError('Final state not accessible')


# On a changé de sens
def dfs(machine: Machine, state: state, mem: dict[str, int] = {}) -> int:
	"""
	>>> m = Machine("[.##.] (3) (1,3) (2) (2,3) (0,2) (0,1) {3,5,4,7}")
	>>> dfs(m, m.final_state)
	10
	"""
	if state == machine.initial_state:
		return 0
	if any(v < 0 for v in state):
		return 1_000_000
	key = joli(state)
	if key in mem:
		return mem[key]

	rv = min(
		dfs(machine, n, mem)
		for n in sorted(neighbors(state, machine.buttons), key=sort_key)
	) + 1
	mem[key] = rv
	return rv

def sort_key(state: state) -> int:
	"""
	>>> sorted(neighbors(state=[1, 2], buttons=[[0], [0, 1], [1]]), key=sort_key)
	[[0, 1], [1, 1], [0, 2]]
	"""
	return sum(v*v for v in state)

@bench
def start_dfs(machine: Machine) -> int:
	return dfs(machine, machine.final_state)

# def ndim(dim):
# 	match dim:
# 		case 1:
# 			return []
# 		case _:
# 			return [ndim(dim - 1)]

# def dp(machine: Machine) -> int:
# 	buttons = machine.buttons
# 	joltage = machine.final_state
# 	m = ndim(len(joltage))
# 	for chaque dimension:
# 		m[dimension, joltage + 1] = inf
# 	for button in buttons:
# 		i = 0
# 		while not m[machin] == infinity:
# 			i+=1
# 			machin += distance_bouton
# 			m[machin] = i

# 	for chaque dimension:
# 		for 1 to joltage:
# 			min_ = min(boutons des rangs d'avant)
# 			m[ou on est] = min_ + 1

# 	return m[max de chaque dimension]

def parse(filename: str | None = None) -> list[Machine]:
	if not filename:
		filename = argv[1]
	with open(filename, 'r') as file:
		return [Machine(line.strip()) for line in file]


if __name__ == '__main__':
	machines = parse()
	print(sum(start_dfs(machine) for machine in machines))
	# print(sum(bfs(machine) for machine in machines))
