# V7 — Execution checkpoint

Ngày 29/11/2026 (UTC+7) · R1 · nhánh `v7/update`.

## Trạng thái

| Cổng | Trạng thái |
|---|---|
| EXECUTION | READY_FOR_OWNER_UI_TEST |
| CODE | CODE_COMPLETE · V7.01–V7.06 |
| DATA | DATA_CHECKS_PASS · U1/U2/U3/R |
| BUILD | BUILD_PASS · PACKAGE_CONTENTS_VERIFIED |
| UI | UI_PENDING_OWNER |

Repo duy nhất `%USERPROFILE%/Desktop/mcp-workspace/OTIS_CULLING`. BASE `f5b608d95887620841801a97ecfb948c00c7fe1e` từ `v6/update`. Origin `[private-link]`. Không có branch V7 trước khi bắt đầu. Master [00-README.md](superpowers/plans/2026-11-29-otis-v7-exec/00-README.md).

Campaign `%USERPROFILE%\Desktop\mcp-workspace\OTIS_QA_V6\v7-r1-20261129-01`. Các receipt dưới đường dẫn tương đối `runs/<run>/receipt.json`. Receipts ghi BASE, diff SHA-256 và danh sách file tại thời điểm chạy. File syntax và replay report nằm cùng run.

Fixture readonly `OTIS_QA_V6/v7-plan-20261129/fixtures/norep-source-snapshot.db`, SHA-256 `[private-digest]`, run `[private-id]`. Đã đối chiếu SHA-256, kích thước và mtime 5 ảnh. Control sample_008 giữ nguyên.

- G1 code_commit `1d21698249c4abb0352041e4c4bc07c4b595f457` · normal push `origin/v7/update` thành công.

- G2 code_commit `feaa2657c5ee46c94c8133882d1895638d23c5fc` · normal push `origin/v7/update` thành công.
- Source/build commit `598fe55b5334f3081549608b478e4f459d0efd3e` · normal push thành công.
- Candidate ban đầu `dist/v7-candidate-598fe55b5334` · EXE SHA-256 `b8edc8c517655f470d2cc07b1d680485038d28ac1be5eb7af0ed7438a04ff6e6`.
- Report commit của từng candidate được ghi trong `REPORT.md` tương ứng.

## Task và receipt ledger

| Nhóm / profile | Receipt | Outcome và footprint |
|---|---|---|
| G1 U1 RED | `u1-red` | Startup Less thay vì Automatic ở hai node migration. Factory node baseline qua checks Auto/Standard/Cautious rồi dừng vì thiếu tham số recipe mới. |
| G1 U2 RED | `u2-red` | Hai assertion hành vi FAIL đúng dự kiến. Weak evidence còn Review và cả nhóm chưa có đại diện. |
| G1 U1 | `u1-green` | 4/4 exact nodes PASS. ProfileStore/settings, template và lịch sử. Sau receipt chỉ trim dòng trống cuối file test. |
| G1/G3 U2 | `u2-policy-quota-final`, `u2-hard-guard-green` | 3/3 exact nodes có receipt exit 0. `u2-green` chỉ là chứng cứ 2 node đã qua trong lượt có exit 1. Hai node đó chạy lại để đạt quy định receipt exit 0 của 06. Node guards chạy lại vì guard fallback đã đổi. |
| G1 R | `r-all-queue-fix` | PASS. Manual 5/5, chỉ override ảnh được giữ, queue/index/catalog counters, Undo/Redo/reopen, giữ thêm 2/3/0, rollback revision conflict. Policy sản phẩm chọn sample_004 (1/4/0), tất cả override=None, warning/đo lường/control/lịch sử giữ nguyên, đổi mode và nguồn stale đúng. R chạy data APIs, owner H04/H05 vẫn pending. |
| G1 S | `s-g1-eof-fix` | PASS. AST 13 Python files, git diff --check. |
| G2 U3 RED | `u3-red` | 1 exact node FAIL trước helper. |
| G2 U3 | `u3-green` | 1/1 PASS. ĐẠT/DUYỆT/BỎ, manual/machine/fallback, technical/source/pending và thay đổi trạng thái. |
| G2 S | `s-g2` | PASS. AST 5 Python files, git diff --check. |
| G2 R reuse | `r-all-queue-fix` | Caption/accessible name và nhãn hiển thị mới. Policy, manual staging, history, queue, category và count consumer giữ nguyên. |
| G3 U3 | `u3-fallback-recheck` | PASS do dependency fallback mà U3 gọi trực tiếp đã đổi. |
| G3 R.policy | `r-policy-final` | PASS sau guard mới. R.manual dùng lại từ `r-all-queue-fix`, legacy fixture không vào nhánh fallback. |
| G3 S | `s-g3-guard` | PASS cho patch cuối và whitespace các file mới. |
| G3 B | `build-final` | PASS exit 0, 134.47 giây, cleanup COMPLETE. EXE AMD64 PE32+, PACKAGE_CONTENTS_VERIFIED, native_gui_smoke=NOT_RUN. 37 dependency pins và 5 model assets khớp. |

## Issue budget / blockers

- U2 edge witness · baseline GREEN run gặp assertion EDGE_INTRUDER. Evidence fixture face hợp lệ và width ratio .60 nên guard hiện có phân loại SUSPECT. Sửa fixture thành detection-only, ratio .70, assert xác nhận trước khi test. Một lượt xử lý `u2-guards-green` PASS, 0 TIMEOUT.
- R queue witness · `r-all-green` FAIL vì kiểm đòi next cho ảnh cuối dù queue không wrap. Đối chiếu `next_unresolved_id`, sửa phép kiểm trong replay. Một lượt xử lý `r-all-queue-fix` PASS, 0 TIMEOUT. Product queue giữ nguyên.
- S · `s-g1` FAIL vì dòng trống cuối file test. Bỏ dòng trống, `s-g1-eof-fix` PASS, 0 TIMEOUT.
- Self-review G3 · `u2-hard-guard-red` xác nhận rule DARK_IMAGE tắt vẫn cho fallback cứu ảnh tối đã đủ bằng chứng. Chuyển kiểm tra hard defect ra trước lọc rule bật, giữ semantics enable của evaluator. `u2-hard-guard-green` PASS sau một lượt xử lý, 0 TIMEOUT.
- Không có blocker đang mở.

## Owner follow-up — nguồn lựa chọn Giữ

- 29/11/2026. Witness từ bản sao readonly của metadata phiên V7 Tự động 845 ảnh: 69 override Giữ, 0 thao tác Giữ của phiên, cả 69 khớp lịch sử phiên khác và verified lock. Không nạp ảnh hay chạy album. Lỗi attribution UI, giữ nguyên override và lịch sử.
- Candidate `v7-candidate-598fe55b5334` là bản trước fix. App phân biệt lựa chọn theo run hiện hành và override khôi phục. Phiên thiếu provenance xác nhận dùng nhãn trung tính “Giữ theo lựa chọn đã lưu”. Quyết định hiệu lực, lock, lịch sử và filter keys giữ nguyên. Provenance chỉ ở runtime, không ghi vào checkpoint phân tích.
- U3 RED `u3-saved-origin-red` do tag cũ gán sai phiên. `u3-origin-checkpoint-red` phát hiện field transient trong payload asdict, đã bỏ đúng field để giữ format. U3 `u3-saved-origin-final` PASS 1/1, bao gồm open readonly, Undo về lựa chọn cũ và format checkpoint.
- R.manual `r-manual-saved-origin` PASS 5/5, giữ thêm ảnh và rollback. U1/U2/R.policy receipts giữ vì các quyết định và cấu hình không đổi. S `s-saved-origin-final` PASS trên 10 Python files. Các lượt trên 0 TIMEOUT, cleanup COMPLETE.
- Build commit cập nhật `f7f0816e120e74c47d160e72a19c50e7cba2b865`. Candidate `dist/v7-candidate-f7f0816e120e` · EXE SHA-256 `f09563e203ab9d8b73a86998139ffb6715c53949c9ea7ad2e2730ae4f6510d66`.
- B `build-saved-origin` PASS exit 0, 133.91 giây, cleanup COMPLETE, AMD64 PE32+, PACKAGE_CONTENTS_VERIFIED. 37 dependency pins, 5 model files và root EXE đã đối chiếu. native_gui_smoke=NOT_RUN.

## Resume

NEXT owner nghiệm thu GUI H01–H06 trong MANUAL_REVIEW.md. H06 gồm ảnh bên phải trong hai màn so sánh và nguồn lựa chọn khôi phục. CODE/DATA/BUILD đạt. UI_PENDING_OWNER. Chỉ cập nhật PRODUCT_PASS sau khi owner xác nhận.
