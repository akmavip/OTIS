# V7 — Execution checkpoint

Ngày 29/11/2026 (UTC+7) · R1 · nhánh `v7/update`.

## Trạng thái

| Cổng | Trạng thái |
|---|---|
| EXECUTION | G2_CODE_COMPLETE · G3 kế tiếp |
| CODE | G1/G2 đạt · V7.06 đã nối cả hai màn |
| DATA | U1/U2/U3/R PASS |
| BUILD | NOT_BUILT_V7 |
| UI | UI_PENDING_OWNER |

Repo duy nhất `%USERPROFILE%/Desktop/mcp-workspace/OTIS_CULLING`. BASE `f5b608d95887620841801a97ecfb948c00c7fe1e` từ `v6/update`. Origin `[private-link]`. Không có branch V7 trước khi bắt đầu. Master [00-README.md](superpowers/plans/2026-11-29-otis-v7-exec/00-README.md).

Campaign `%USERPROFILE%\Desktop\mcp-workspace\OTIS_QA_V6\v7-r1-20261129-01`. Các receipt dưới đường dẫn tương đối `runs/<run>/receipt.json`. Receipts ghi BASE, diff SHA-256 và danh sách file tại thời điểm chạy. File syntax và replay report nằm cùng run.

Fixture readonly `OTIS_QA_V6/v7-plan-20261129/fixtures/norep-source-snapshot.db`, SHA-256 `[private-digest]`, run `[private-id]`. Đã đối chiếu SHA-256, kích thước và mtime 5 ảnh. Control sample_008 giữ nguyên.

- G1 code_commit `1d21698249c4abb0352041e4c4bc07c4b595f457` · normal push `origin/v7/update` thành công.

## Task và receipt ledger

| Nhóm / profile | Receipt | Outcome và footprint |
|---|---|---|
| G1 U1 RED | `u1-red` | Startup Less thay vì Automatic ở hai node migration. Factory node baseline qua checks Auto/Standard/Cautious rồi dừng vì thiếu tham số recipe mới. |
| G1 U2 RED | `u2-red` | Hai assertion hành vi FAIL đúng dự kiến. Weak evidence còn Review và cả nhóm chưa có đại diện. |
| G1 U1 | `u1-green` | 4/4 exact nodes PASS. ProfileStore/settings, template và lịch sử. Sau receipt chỉ trim dòng trống cuối file test. |
| G1 U2 | `u2-green`, `u2-guards-green` | Lượt đầu 2/3 nodes PASS, giữ receipt policy scope và quota Tự động. Chạy lại đúng node guards đã đổi fixture, PASS 1/1. |
| G1 R | `r-all-queue-fix` | PASS. Manual 5/5, chỉ override ảnh được giữ, queue/index/catalog counters, Undo/Redo/reopen, giữ thêm 2/3/0, rollback revision conflict. Policy sản phẩm chọn sample_004 (1/4/0), tất cả override=None, warning/đo lường/control/lịch sử giữ nguyên, đổi mode và nguồn stale đúng. R chạy data APIs, owner H04/H05 vẫn pending. |
| G1 S | `s-g1-eof-fix` | PASS. AST 13 Python files, git diff --check. |
| G2 U3 RED | `u3-red` | 1 exact node FAIL trước helper. |
| G2 U3 | `u3-green` | 1/1 PASS. ĐẠT/DUYỆT/BỎ, manual/machine/fallback, technical/source/pending và thay đổi trạng thái. |
| G2 S | `s-g2` | PASS. AST 5 Python files, git diff --check. |
| G2 R reuse | `r-all-queue-fix` | Caption/accessible name và nhãn hiển thị mới. Policy, manual staging, history, queue, category và count consumer giữ nguyên. |
| G3 B | — | Chưa build. |

## Issue budget / blockers

- U2 edge witness · baseline GREEN run gặp assertion EDGE_INTRUDER. Evidence fixture face hợp lệ và width ratio .60 nên guard hiện có phân loại SUSPECT. Sửa fixture thành detection-only, ratio .70, assert xác nhận trước khi test. Một lượt xử lý `u2-guards-green` PASS, 0 TIMEOUT.
- R queue witness · `r-all-green` FAIL vì kiểm đòi next cho ảnh cuối dù queue không wrap. Đối chiếu `next_unresolved_id`, sửa phép kiểm trong replay. Một lượt xử lý `r-all-queue-fix` PASS, 0 TIMEOUT. Product queue giữ nguyên.
- S · `s-g1` FAIL vì dòng trống cuối file test. Bỏ dòng trống, `s-g1-eof-fix` PASS, 0 TIMEOUT.
- Không có blocker đang mở.

## Resume

NEXT G3. Self-review một lượt theo Review Focus. Chốt source/docs, commit/push và build một candidate theo 06. Chỉ kết thúc READY_FOR_OWNER_UI_TEST khi CODE/DATA/BUILD đạt. Owner H01–H06 vẫn UI_PENDING_OWNER cho đến nghiệm thu GUI.

