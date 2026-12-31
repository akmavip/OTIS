# Progress â€” QC-01

## 2026-12-31

- Preflight Ä‘Ã£ Ä‘á»c tÃ i liá»‡u dá»± Ã¡n, active plan, branch vÃ  working tree. CÃ¡c thay Ä‘á»•i cÃ³ sáºµn cá»§a chá»§ dá»± Ã¡n Ä‘Æ°á»£c giá»¯ nguyÃªn.
- ÄÃ£ ghi baseline, ca lá»—i vÃ  tiÃªu chÃ­ nghiá»‡m thu trong `00-README.md` trÆ°á»›c khi sá»­a mÃ£.
- Äang thá»±c hiá»‡n focused tests cho pairing vÃ  JPEG timestamp provenance.


- Implemented `RawPairer` confirmation behavior and JPEG original-time provenance guard.
- Focused verification: `12 passed, 2 deselected` for QC-01 plus non-GUI source-root integration tests.\n- Extended source/pairing regression: `17 passed, 3 deselected` with raw pairing and EXIF tests.
- Related legacy suite: 27 passed, 2 skipped, 1 unrelated failure in `AnalysisWorker` (`_run_logged` absent on an existing test stub).
- GUI, EXE, and real-camera cross-root acceptance remain `NOT_TESTED`.

