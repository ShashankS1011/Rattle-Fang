"""Check that each deliberate defect in the scheduler fails the named test."""
import os
import pathlib
import subprocess
import sys

POOL, LIB = "src/pool.rt", "src/lib.rt"
MUTATIONS = [
    ("answered connections never give way", POOL,
     "if room.lingering.len() > room.free.len() {", "if room.lingering.len() > self.slots.len() {",
     "a_new_connection_replaces_the_oldest_answered_one"),
    ("the newest answered connection gives way", POOL,
     "room.lingering.pop_front()", "room.lingering.pop_back()",
     "a_new_connection_replaces_the_oldest_answered_one"),
    ("an answered connection gives way unread", POOL,
     "if let Some(mut linger) = evicted { let _ = linger.discard(); }", "drop(evicted);",
     "a_new_connection_replaces_the_oldest_answered_one"),
    ("a stop drops requests that have arrived", POOL,
     "waited >= limit || (is_late && !readiness::has_bytes(&connection.stream))",
     "waited >= limit || (is_followup && !self.may_continue())"
     " || (is_late && !readiness::has_bytes(&connection.stream))",
     "a_stop_ends_only_the_followups_that_have_not_arrived"),
    ("a stop keeps connections between requests", POOL,
     "let is_late = waited >= idle || (is_followup && !self.may_continue());", "let is_late = waited >= idle;",
     "a_stop_ends_only_the_followups_that_have_not_arrived"),
    ("a waiting follow-up has no limit", POOL,
     "if is_followup { idle + read } else { read }", "if is_followup { idle + read + read } else { read }",
     "a_followup_that_arrives_in_time_waits_for_one_more_read_timeout"),
    ("a failed wait stays unreported", POOL,
     "*self.failure.lock().unwrap() = Some(error);", "drop(error);",
     "a_failed_wait_reaches_the_acceptor"),
    ("the last watcher calls nobody", POOL,
     "        self.call.notify_one();\n", "",
     "close_reaches_a_resting_worker"),
    ("a late report reaches the next connection", POOL,
     "if turn != (token >> 32) as u32 { return None; }", "",
     "late_report_does_not_reach_the_next_connection_of_a_slot"),
    ("a partial write starts over", LIB,
     "stream.write(&wire[offset..])", "stream.write(wire)",
     "a_full_send_buffer_does_not_change_the_response"),
    ("an incomplete follow-up outlives the drain", POOL,
     "served == 0 || self.may_start()", "true",
     "an_incomplete_followup_ends_with_the_drain"),
    ("a worker rests without looking", POOL,
     "            if ready.is_some() { return Ok(ready); }\n", "",
     "a_worker_looks_for_a_ready_report_before_it_rests"),
    ("workers take turns although each has a CPU", POOL,
     "watch.watchers + watch.resting < spare", "watch.watchers + watch.resting <= spare",
     "workers_take_turns_only_while_more_are_busy_than_cpus"),
    ("resting workers count as busy", POOL,
     "watch.watchers + watch.resting < spare", "watch.watchers < spare",
     "workers_take_turns_only_while_more_are_busy_than_cpus"),
    ("workers never take turns", POOL,
     "watch.watchers + watch.resting < spare", "watch.watchers + watch.resting + 64 < spare",
     "workers_take_turns_only_while_more_are_busy_than_cpus"),
]


def main():
    root, shard, shards = pathlib.Path(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
    command = ["bazel", "test", "--override_module=rattle=" + os.environ["RATTLE_WORKSPACE"],
               "--sandbox_default_allow_network=false", "--test_output=errors", "//:protocol_test"]
    survivors = 0
    for name, file, old, new, test in MUTATIONS[shard::shards]:
        path = root / file
        text = path.read_text()
        if text.count(old) != 1: sys.exit(f"{name}: {text.count(old)} places match")
        path.write_text(text.replace(old, new))
        run = subprocess.run(command, cwd=root, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        path.write_text(text)
        # Bazel exits with 3 when the build passes and a test fails.
        is_caught = run.returncode == 3 and test in run.stdout
        survivors += not is_caught
        print(f"{'caught' if is_caught else 'MISSED'}: {name} (exit {run.returncode}, {test})", flush=True)
        lines = [line for line in run.stdout.splitlines() if line.strip()]
        print("\n".join("    " + line[:300] for line in lines[-(12 if is_caught else 60):]), flush=True)
    sys.exit(survivors != 0)


main()
