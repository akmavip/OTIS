# Phụ lục: sửa refilter mất thumbnail phân tích (owner duyệt 2026-12-25 14:29 +07)

Contract: `docs/engineering-contract/00-START-HERE.md` v1.1 + 01,02,03,06,07.
PLAN_CONTRACT_ACK=v1.1 · D001,D002,D003,D005,D006,D007,D010,D011,D012,D013,D014,D015,D016.
Build mode: DEV_CANDIDATE. Baseline: branch `v11.20/raw-speed` @ `3af2267`, tree sạch.
GUI: owner nghiệm thu 100%; lượt refilter thật trên bản sao cách ly do owner ủy quyền riêng.

## Gốc rễ đã chứng minh

Catalog mở lại đặt `thumbnail_png=b""`; `framing_match` cần thumbnail ORB cho cặp
gap 2-10s; đường bổ sung từ source loại trừ RAW. Refilter không đổi gu trôi
172/391/13 + Dự phòng 239 thành 172/390/14 + Dự phòng 282, SAME_MOMENT
146 -> 36. Nạp lại thumbnail phân tích 576/576 khôi phục đúng base tuyệt đối.
Evidence: `mcp-workspace/ui-test-v1120-2/refilter-investigate.log`, `refilter-exp2.log`.

## Impact map

| File/symbol | Action | Invariant |
|---|---|---|
| `workflows/reclassify.py` `CachedReclassifier.reclassify` | EDIT: nạp thumbnail phân tích cho record thiếu trước `apply_groups`, giải phóng sau | Không đổi ngưỡng/chính sách; source đổi thì không nạp; cache miss phải khai báo, không lặng lẽ khác |
| `media/thumbnail_service.py` `get_analysis/save_analysis` | READ_ONLY: dùng khóa verified theo fingerprint đã lưu | Không ghi đè thumbnail canonical bằng blob khác đường |
| `culling/burst.py` `framing_match` | READ_ONLY | Ngưỡng ORB/gap giữ nguyên |
| `desktop/reclassification_worker.py` | READ_ONLY nếu điểm nạp trong reclassify đủ vòng đời | Hủy giữa chừng vẫn sạch |
| `tests/integration/test_cached_reclassification.py` | EDIT: test đỏ hydration/cache-miss/source-changed | Non-Qt, targeted |

## Gates

- G3: test mới + cached reclassification + burst rule + keep-budget targeted; `git diff --check`.
- Nghiệm thu thật: bản sao `backup-after-ui-run`, refilter không đổi gu diff 0 từng ảnh
  (172/391/13, Dự phòng 239, SAME_MOMENT 146); tắt/bật mục tiêu về đúng base;
  refilter JPG 1689 không đổi gu diff 0 hoặc báo diff thật.
- G4: DEV candidate mới, shared models, không đè EXE gốc.
- G5: GUI_PENDING_OWNER; không merge `v9/update`/`main`.
