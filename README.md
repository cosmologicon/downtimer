# `downtimer.py`: background task runner for games

## Quick usage example

    import downtimer
    ...
    imagenames = [...]
    def loadimages():
        for imagename in imagenames:
            loadimage(imagename)
            yield
    downtimer.add(loadimages())  # Add a task to the queue
    ...
    while playing:  # Main game loop
       ...
       downtimer.run(0.01)  # Work on the task for 0.01 seconds per frame
       ...

## To install

Download `downtimer.py` and put it in your source directory. To install from command line:

    curl https://raw.githubusercontent.com/cosmologicon/downtimer/master/downtimer.py > my-source-directory/downtimer.py

## When to use

You're writing a Python game and you've got some operation that takes a few seconds, and it needs to be done soon but not immediately.
Say it's a dungeon crawler and you want to load the next room. If you can get that done before the player reaches the next room, you
can avoid a loading screen.

At the same time your game is running at a high enough frame rate that you've got a little extra time each frame, maybe a few
milliseconds, that you could be using to work on the task. You think threading could do it but you don't want to bother with the
overhead or worry about your code being thread safe.

`downtimer` lets you split up a task so that you can do a little bit of it each frame, with minimal overhead.

## Basic usage

Add a task to the queue by calling `downtimer.add`. The task must be an iterable. More on this below.

Then call `downtimer.run(dt)` once per frame, where `dt` is the amount of time you want to spend on the task, in seconds. So to spend
5 milliseconds, call `downtimer.run(0.005)`. When you do this, the first task in the queue is loaded and it's iterated over until
either it's exhausted, or the given amount of time has elapsed. If the time elapses without the task being exhausted, it's left on the
queue and will be resumed the next time `downtimer.run` is called.

To define a task, create a function that performs whatever operations you need done, and sprinkle a few `yield` statements throughout.
In the quick usage example above, the task is a function that loads a list of images, with a `yield` statement after each image is
loaded. `downtimer.run` stops when it reaches the first `yield` statement *after* the `dt` seconds have elapsed, assuming the queue
isn't exhausted first. As a general rule try to add around one `yield` statement per millisecond of work.

If you call `downtimer.run` with no args, it will block and run until all tasks on the queue are exhausted.

    downtimer.run()  # Run to completion

## Advanced usage

### Naming tasks

Tasks are referred to by names. Task names can be any hashable object, such as strings or tuples of numbers. You may pass the name as
the second arg to `downtimer.add`, or one will be assigned and returned from the call:

    # Supply a name
    downtimer.add(task, name = ("load", "player.png"))
    # Don't supply a name and one will be auto-assigned.
    name = downtimer.add(task)

### Removing a task from the queue

Call `downtimer.remove(taskname)`.

### Sorting the queue

If you wish to reorder the queue so that some tasks are prioritized before others, use `downtimer.sort`. Supply it with a key function
that takes a task name and outputs a priority (a lower value is higher priority).

    def priority(taskname):
        return 0 if taskname in high_priority_tasks else 2 if taskname in low_priority_tasks else 1
    downtimer.sort(key = priority)

## License and AI disclosure

By Christopher Night, 2026. Creative Commons Zero 1.0 Universal  
https://creativecommons.org/publicdomain/zero/1.0/

No generative AI was used in the creation of this repository.
