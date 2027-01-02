---
id: TASK-28.18
title: Reserve enough local space for parallel release tests and the draft
status: Done
assignee: []
created_date: '2027-01-01T13:46:38Z'
updated_date: '2027-01-02T05:48:54Z'
labels:
  - release
  - tooling
dependencies: []
parent_task_id: TASK-28
priority: high
type: chore
ordinal: 115000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
The project volume starts with about 19 GiB free. Inventory test copies and budget the peak disk use. Preserve previous evidence, personal files, active gameplay and rollback data.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 Plan and verify space for the suite and for publication, reclaiming only confirmed reproducible scratch copies after checks.
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 The card records the result, evidence and any remaining limitations.
<!-- DOD:END -->

## Implementation Plan

<!-- SECTION:PLAN:BEGIN -->
Measure unshared data and previous test footprints. Prefer moving generated package copies to verified temporary storage if needed. Recheck free space before the suite and publication. Keep the launcher-installed current game and user data intact.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Measurement before prepare showed 19.2 GiB free on E and 37.1 GiB on the Windows volume. One launcher sync is about 1.64 GiB plus hard-linked stock. Keep previous versions intact. Stage the verified previous public package in a private temporary directory and use temporary storage for this run's generated local candidate after verification. Retire only this run's isolated scratch games after preserving results. Recheck before draft download.

Copied and independently hashed all five generated local candidate artifacts to temporary storage on the Windows volume before reclaiming 3.13 GiB on the project volume. The verified manifest is local/releases/1.2.0/local-candidate-hashes.json. Candidate staging paths are recorded only in local/120-temp.txt. Old releases and the play copy are intact.

The campaign evidence remains intact. A proposed recursive cleanup of its disposable test folder was blocked by the local execution policy before running. Keep the folder and use the extra space already reserved instead. Monitor the free space as new slots start. Do not remove any historical work.

At 18 of 430 cases, the existing volume has 4.09 GiB free. Prior runs for the remaining scenarios occupy 5.06 GiB. To protect the running tests, temporarily relocate only the three redundant generated draft binaries from 1.1.0, after comparing public and draft sizes and SHA-256 with the saved release record. Keep the public copies and both manifests intact. Hash each temporary copy, record how to restore, and put the files back after reclaiming finished test space.

Verified both copies of all three 1.1.0 draft binaries against the original release hashes, moved only the redundant draft binaries to the local temporary previous-draft-copy folder and verified again. Public copies retained. Exact names in local/120-held-draft-110.json. 8.72 GiB available for the remaining checks. Return them after the suite has freed its worker space.

After all 430 results and five serial diagnostics the five temporary worker folders occupy 8.205 GiB of unique files. The results are outside these folders. No active games. Confirm the exact worker names, markers, version, digest, no reparse points, and no active job before using the release runner's normal worker cleanup. Keep raw and campaign. Restore the three historical draft binaries from the private verified copies and check all hashes again.

After confirming the protected copies and no users of the worker roots, retired all five marked test workers. 11.497 GiB available after cleanup. Returned the three held 1.1.0 draft binaries and verified each before and after the move. 6.846 GiB left on the project volume. Keep the existing private candidate on the other volume and reserve space for draft and published downloads.

Before publication stage the draft and public downloads in dedicated temporary folders on the Windows volume. Keep the installation and game on the project volume. Measure both drives before the hosted run. The temporary per-user launcher trials are disposable, but keep the evidence and the previous release package intact.

Verified two empty dedicated download targets under the temporary Windows staging directory and created only the draft and public junctions in the 1.2.0 release workspace. At staging time the Windows volume had 11.40 GiB for two asset sets of up to about 4.7 GiB each. The game volume had 6.81 GiB for the isolated installed launcher and raw test folder, about 4.9 GiB. Keep evidence and restore final storage after release under TASK-44.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Completed the full matrix with staged workers, restored the previous release binaries and reserved separate download and game locations for the draft.
<!-- SECTION:FINAL_SUMMARY:END -->
