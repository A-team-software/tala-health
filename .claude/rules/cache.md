---
paths:
  - "backend/src/tala/api/queue.py"
  - "backend/src/tala/desktop/**"
  - "backend/tests/api/test_queue.py"
  - "scripts/fetch_redis.sh"
---

# Redis rules

Redis passes an exam from the server to the worker that analyses it, inside the desktop app. It is not a database, nor a cache of results: it holds patients' images, in memory
only, while a request waits. `make run` and the hospital server work without it.

- **RD-1. Nothing reaches the disk.** `save ""` and `appendonly no` stay in `desktop/programs.py`: images would be written to a hospital's computer.
- **RD-2. This computer only, with a password.** `bind 127.0.0.1`, a random password at each start, given through stdin. Never on a command line, in a log or in a file.
- **RD-3. Every key that holds an exam or a result expires**, and its expiry is set in the same `pipeline` as its content: a crash between the two would leave images in memory.
  *Check:* a test reads the time left of each new key.
- **RD-4. Delete as soon as it is used**: the exam after the analysis or when the request gives up, the result once read.
  *Check:* `test_same_answers_as_without_a_queue_and_nothing_stays_in_redis`, `test_gives_up_when_no_worker_answers_and_deletes_the_images`.
- **RD-5. Keys, Celery messages and logs carry a random identifier only**, never a file name or anything else about a patient.
  *Check:* `test_file_names_are_neither_logged_nor_sent_through_celery`.
- **RD-6. Our keys start with `tala:`**, and only `api/queue.py` reads or writes exams there.
- **RD-7. Nothing that must last is only in Redis.** What must survive a restart is in the database.
- **RD-8. The memory has a limit, and never evicts by itself**: `maxmemory` with `noeviction`. An exam pushed out would be an analysis lost without a word. Before sending
  something larger, compare it with the limit and with the computer's memory (8 GB, `client/README.md`).
- **RD-9. The server answers before the app gives up**: `WAIT_SECONDS` is shorter than the app's own wait (`_timeout` in `client/lib/features/breast/data/tala_api.dart`), and the
  same for chest scans. Change both sides together. The connection's `socket_timeout` is longer than the server's longest wait.
- **RD-10. Redis stopped, full or slow gives a 503 with a message in French**, never a blank or invented result.
  *Check:* `test_says_so_when_redis_is_stopped`.
- **RD-11. The answers are the same with and without the queue.** A new kind of analysis works both ways, and has its own queue if it is slow.
- **RD-12. No `KEYS`, `FLUSHALL`, `FLUSHDB` or `CONFIG SET`** in the program: they stop or empty what other requests use.
- **RD-13. Stay on Redis 7.2**, pinned in `scripts/fetch_redis.sh`: later versions have another licence (`docs/licences.md`).
- **RD-14. Tests use `fakeredis`**, never a Redis that is already running on the computer.
