TachyonPulse – Stack Trace Collection Commands

1. Run Dummy Target

Start the dummy Python program:

py -3.15 profiler\dummy_target.py

Note the Process ID (PID) displayed in the terminal.

2. Dump Command

Capture the stack trace of a running process:

py -3.15 -m profiling.sampling dump <PID>

Save the stack trace:

py -3.15 -m profiling.sampling dump <PID> > captures\dump_<PID>.txt

3. Normal Attach Command

Capture profiling data in JSONL format:

py -3.15 -m profiling.sampling attach -d 5 --jsonl -o captures\attach_normal.jsonl <PID>

4. Async-Aware Attach Command

Capture async-aware profiling data:

py -3.15 -m profiling.sampling attach -d 5 --async-aware --jsonl -o captures\attach_async.jsonl <PID>

5. Verify Captured Files

Run the verification script:

py -3.15 profiler\verify_capture.py

Expected Output

- Normal Attach JSONL: SUCCESS
- Async-Aware Capture: SUCCESS
- Stack Dump TXT: SUCCESS

Note: Replace "<PID>" with the actual process ID displayed when running the dummy target.


Output Format Verification

Command executed:

py -3.15 -m profiling.sampling attach --help

Available output formats:

- "--pstats": Profiling statistics (default).
- "--collapsed": Collapsed stack traces.
- "--flamegraph": Interactive flamegraph.
- "--gecko": Firefox Profiler format.
- "--heatmap": Interactive heatmap.
- "--jsonl": Newline-delimited JSON.
- "--binary": Binary profiling format.

Selected Formats

- Stack dump: TXT output using the "dump" command.
- Structured profiling output: JSONL using "--jsonl".
- Async-aware profiling: JSONL using "--async-aware --jsonl".