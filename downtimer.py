import time

_queue = []

_nextname = 0
def _pickname():
	global _nextname
	used_names = set(name for name, task in _queue)
	while _nextname in used_names:
		_nextname += 1

def add(task, name=None):
	if name is None:
		name = _pickname()
	_queue.append((name, task))

def remove(name):
	_queue[:] = [(n, task) for n, task in _queue if name != n]

def sort(key):
	_queue.sort(key = lambda item: key(item[0]))

def run(dt = None, mustkey = None):
	t0 = time.time()
	tend = None if dt is None else t0 + dt
	while _queue:
		name, task = _queue[0]
		must = tend is None or (mustkey is not None and mustkey(name))
		while must or time.time() < tend:
			try:
				next(task)
			except StopIteration:
				_queue.pop(0)
				break
		else:
			return
