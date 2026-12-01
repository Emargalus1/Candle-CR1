# CR-1 offline integration acceptance plan

Status: NOT APPROVED FOR MACHINE USE. Run only with no physical controller connected, using an independently cleared application. A successful compile or regex test is not an integration test.

## Known source findings
- The command queue is drained from the response handler before subsequent program-response error processing.
- The file streaming loop marks a row Sent and advances its index without checking the send result.
- sendCommand returns SendDone when disconnected or reset is incomplete.
- Feed resume and several realtime controls send directly through the connection, outside sendCommand.
- Status timeout is diagnostic only, not a stop or interlock.
- Work offset is retained between reports; session invalidation and initial offset availability need verification.
- Do not assume a software warning or a disconnected cable stops buffered motion.

## Required offline acceptance cases
| Case | Expected result | Status |
|---|---|---|
| Initial connection without coordinates/offset | Position explicitly unverified; no job start | Not run |
| Nonzero offsets then intermittent omission | Correct retained offset only within validated session | Not run |
| Reconnect with changed offsets | No reuse of prior session offsets as valid | Not run |
| Malformed or incomplete report | No false position update; warning | Not run |
| Silent controller | Timeout warning; no further ordinary motion commands | Not run |
| Disconnect while streaming | No additional transmission or false Sent rows; explicit operator recovery | Not run |
| Alarm status and asynchronous ALARM message | Stop ordinary motion dispatch; preserve recovery/stop controls | Not run |
| Late acknowledgment following alarm | No queue drain or automatic resume | Not run |
| Feed hold / resume | Correct realtime behavior; no resume during invalid state | Not run |
| Valid sample file | Ordered commands and acknowledgments, no duplicates | Not run |

Capture raw simulated controller traffic, application state, and expected/actual results. Treat any failure as a blocker. Verify recovery semantics against controller documentation and qualified supervision before implementing or approving a motion interlock.

## Physical acceptance gate
Independent malware review, site IT authorization, qualified operator supervision, verified physical emergency stop, homing, axis direction, limits and travel clearance are required before a dry run. No cutting tool and spindle off for the first approved dry run. This checklist is not a safety certification.
