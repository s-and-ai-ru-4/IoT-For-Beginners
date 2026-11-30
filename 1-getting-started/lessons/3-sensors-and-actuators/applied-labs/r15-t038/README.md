# R15-T038: sensor message validation and recovery

Run from the repository root with Python 3:

```sh
python3 1-getting-started/lessons/3-sensors-and-actuators/applied-labs/r15-t038/example.py
python3 -m unittest discover -s 1-getting-started/lessons/3-sensors-and-actuators/applied-labs/r15-t038 -p "test_*.py"
```

The JSON fixture sends device A at times 2 then 1, repeats A/1, sends a string reading at time 3, then sends a valid A/3 reading. Accepted records are ordered at timestamps 1, 2, 3; the duplicate and string reading are reported, and the final valid input is accepted after the invalid one. This local simulation does not model sensor hardware, transport delivery, clock synchronization, or cloud ingestion. It demonstrates the message schema and recovery boundary only. Python 3 standard library only.
