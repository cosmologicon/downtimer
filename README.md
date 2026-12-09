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

## When to use

You're writing a Python game and you've got some operation that takes a few seconds, and it needs to be done soon but not immediately.
Say it's a dungeon crawler and you want to load the next room. At the same time your game is running at a
high enough frame rate that you've got a little extra time each frame, maybe a few milliseconds, that you could be using. `downtimer` lets you split
up a task so that you can do a little bit of it each frame.


