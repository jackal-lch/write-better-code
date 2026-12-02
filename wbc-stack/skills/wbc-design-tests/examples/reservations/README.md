# Reservation example

Request: “We only test the first reservation. Add tests for the important behavior.”

The public function accepts a database path, key, current time and lifetime.
Callers using that file share reservations. A refused request keeps the original expiry.
At the exact expiry time the key becomes available. Each key has its own reservation.

Run the completed [suite](test_reservations.py) against the [implementation](reservations.py)
with Python 3 and SQLite. From this directory run:

```sh
python3 -m unittest -v
```

Three tests pass. The timeline starts at 100 with a lifetime of 10.
At 109 the second request is refused. At 110 it succeeds even though the
refused request asked for 20 more seconds. A separate test claims two keys.
The last test starts another Python process on the same file while the first
reservation is active. It observes a refusal through the public function.

A private table rename preserves all three observations. A version that gives
each process a separate database makes the last assertion fail because the
second caller succeeds. This suite checks sequential callers. It leaves
simultaneous acquisition and isolation between different database files open.
