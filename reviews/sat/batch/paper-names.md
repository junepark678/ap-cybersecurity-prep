# ROOM-CLEAN offline proof QA

## Coverage inspected

- Verified each proof manifest from its own proof root: all listed files passed `sha256sum -c`.
- Read both build logs. Each records zero render-check failures and a passing inventory for A4 and Letter.
- Compared upper Reading Q02 (SAT-2, Ivara) and Q15 (SAT-5, Nerin) in the booklet PDFs and answer/explanation PDFs against the packaged source question content and answer explanations.
- Rendered and inspected at 300 dpi (print-size page renders) the pages containing each requested question and its explanation, for both A4 and Letter: 16 pages total (two questions × booklet/explanations × two paper sizes × two forms).

## Findings

- No discrepancies found between source, booklet text/options, and explanations for the four requested question instances.
- SAT-2 Q02: booklet presents Ivara’s mural/ledger passage and all four choices; explanation gives D and supports “corroborative.”
- SAT-2 Q15: booklet presents the ceramic-filter quotation item and all choices; explanation gives B with the comma-interrupted quotation rationale.
- SAT-5 Q02: booklet presents the uncanny-setting item and all choices; explanation gives C and matches the passage.
- SAT-5 Q15: booklet presents Nerin’s greenhouse-trial item and all choices; explanation gives A and supports the colon introducing the pattern detail.
- Inspected pages are legible, with no clipping, overlap, or missing target content at either paper size.

## Proof manifest digests

- SAT-2 proof `proof.sha256`: `268a87f89825e6375b7c49a4f010efbad726b805d638be08e91f2838ce68afbe`
- SAT-5 proof `proof.sha256`: `7bf637f2b3a034ebd7d9fbf6f65675612455293b65e7a1bcd2550b8f01b4ad1a`
