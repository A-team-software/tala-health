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
- **RD-2. This computer only, with a password.** `bind 127.0.0.1`, a random password at each start, given to Redis through stdin and to our own programs in
  their environment. Never on a command line, in a log or in a file.
- **RD-3. Every key that holds an exam or a result expires**, and its expiry is set in the same `pipeline` as its content: a crash between the two would leave images in memory.
  *Check:* a test reads the time left of each new key.
- **RD-4. Delete as soon as it is used**: the exam after the analysis or when the request gives up, the result once read.
  *Check:* `test_same_answers_as_without_a_queue_and_nothing_stays_in_redis`, `test_gives_up_when_no_worker_answers_and_deletes_the_images`.
- **RD-5. Keys, Celery messages and logs carry a random identifier only**, never a file name or anything else about a patient.
  *Check:* `test_file_names_are_neither_logged_nor_sent_through_celery`.
- **RD-6. Our keys start with `tala:`**, and only `api/queue.py` reads or writes exams there.
- **RD-7. Nothing that must last is only in Redis.** What must survive a restart is in the database.
- **RD-8. The memory has a limit, and never evicts by itself**: `maxmemory` with `noeviction`. An exam pushed out would be an analysis lost without a word. Before sending
  something larger, compare it with the limit and with the computer's memory (8 GB, `client/README.md`), counting every exam that may wait at once. Redis also refuses a single file over 512 MB.
- **RD-9. The server answers before the app gives up**: `WAIT_SECONDS` is shorter than the app's own wait (`_timeout` in `client/lib/features/breast/data/tala_api.dart`), and the
  same for chest scans. Change both sides together. The connection's `socket_timeout` is longer than the server's longest wait.
- **RD-10. Redis stopped, full or slow gives a 503 with a message in French**, never a blank or invented result.
  *Check:* `test_says_so_when_redis_is_stopped`. Not yet so in one case: when Redis is full as the worker writes its answer, the answer is lost and the request waits until its limit.
- **RD-11. The answers are the same with and without the queue.** A new kind of analysis works both ways, and has its own queue if it is slow.
- **RD-12. No `KEYS`, `FLUSHALL`, `FLUSHDB` or `CONFIG SET`** in the program: they stop or empty what other requests use.
- **RD-13. Stay on Redis 7.2**, pinned in `scripts/fetch_redis.sh`: later versions have another licence (`docs/legal/licences.md`).
- **RD-14. Tests use `fakeredis`**, never a Redis that is already running on the computer.
- **RD-15. Messages are JSON, never `pickle`**: reading a `pickle` can run a program hidden in it. Celery's `accept_content` stays at JSON only.
- **RD-16. An analysis runs once.** No automatic retry, and `task_acks_late` stays off: an exam that stops the worker would stop it again each time. The person who asked is told, and decides.
  An exam that nobody waits for any more is skipped.
- **RD-17. A worker does one exam at a time, and always ends it.** The pool stays `solo`, the only one that works everywhere, and it cannot interrupt a task: Celery's time limits do nothing there. So
  nothing in an analysis waits without a limit of its own. Another worker means another model in memory: count it, and start it only where its model is installed.
- **RD-18. Redis, the workers and the server stop together**, also when the app is killed. A program left running would keep patients' images in memory.
  *Check:* `packaging/smoke_test.py` kills the app, but only looks at the server: look for the other programs too.
- **RD-19. Security updates of Redis 7.2 are taken**, before each version of TALA Health, for macOS and Windows, with their checksum. The Windows program is built by another project
  and may come later: say so in the pull request.
- **RD-20. A change of the settings, the memory, the expiry or the workers is tried with the real Redis**, through `packaging/smoke_test.py`: `fakeredis` has no memory limit, no password and no files.
