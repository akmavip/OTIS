# Kiểm thử chung Thiết lập Gu và Lọc lại

[Hợp đồng QA](../../../engineering-contract/02-LEAN-QA-LOGS.md) · [Kế hoạch](00-README.md) · [Checkpoint](PROGRESS.md) · D004–D007, D011–D014

## G3 · Khi mã tương ứng đã được triển khai

Chạy bằng `.venv-build\Scripts\python.exe -B -m pytest -q -p no:cacheprovider` với `PYTHONPATH=src`, `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1`. Chỉ ghép các node có liên quan trong bảng. Thư mục tạm riêng, không Qt, không suite. Mỗi nhóm tối đa 120 giây qua supervisor có hạn chót. Với lỗi mới, ghi nhận ca sai trước sửa, tối đa hai lần xử lý có giả thuyết theo D014. Không chạy lại do sửa tài liệu.

T1–T5 là node mới trong `tests/unit/test_refilter_parity.py`, T6 trong `tests/integration/test_refilter_commit_parity.py`. Kết quả kiểm tra G3 ở [checkpoint](PROGRESS.md). T1–T6 dùng fixture tạm. Phần GUI, dữ liệu thật và hiệu năng thuộc G5.

| Nhóm và node mới | Chứng cứ tối thiểu cần đạt |
|---|---|
| T1 · `test_snapshot_detects_decision_drift` | Giữ nguyên tổng nhưng tráo hai nhãn, đổi lý do, đổi người thắng hoặc thay liên kết, mất ID, lặp ID đều báo sai. Chỉ đổi số thứ tự loạt mà thành viên và quan hệ vẫn đúng thì ghi riêng. |
| T2 · `test_whole_session_and_subset` | Thêm JPG độc lập, bớt ảnh, thay ảnh cùng số lượng, đổi XMP/RAW, lỗi quét, đổi byte giữ size/mtime, hủy đều không được ghi theo mốc cũ. Tập con ghép tay hợp lệ vẫn qua. |
| T3 · `test_required_evidence_or_explicit_stop` | Giả lập mất preview V10, vector SFace hoặc bằng chứng so nhóm cần thiết, thiếu thumbnail, phiên mất cờ đo, DB phụ sai, model đổi. Phân biệt ca vốn không có mặt. Chỉ dùng đủ dữ liệu có thể kiểm chứng hoặc dừng, không tự tạo cờ v4. |
| T4 · `test_target_profile_matches_fresh_pipeline` | Cùng fixture số đo, đối chiếu `finalize_groups` với `CachedReclassifier` và nhánh nhanh. Dùng Gu gốc, NEW, bản sao, Ít duyệt, Thận trọng, đổi Fit, cap, luật mờ. So đúng Gu đích, khôi phục A → B → A, cả hai kiểu nguồn. Ghi số lần gọi hàm để xác nhận chỉ đổi Fit không chạy lại gom nhóm và DINO khi hit. |
| T5 · `test_cache_binding_and_expiry` | Sai run, generation, revision, nguồn, thứ tự, ảnh đầu vào, vùng cắt, model, Gu, khóa tay hay proof hết hạn không được tái dùng phần bị ảnh hưởng. Thiếu RAM hoặc cache trống vẫn đúng. Không ghi ngược lên mốc khi nhánh sau thay đổi. |
| T6 · `test_commit_reopen_and_cancel` | SQLite tạm. Hai luồng lưu qua Lọc lại và Thử/Áp dụng phải giữ đúng khóa, cặp ghép, lý do, quyết định, lịch sử, mã Gu và bộ đếm sau mở lại. Tranh chấp revision, hủy hay lỗi ghi phải rollback toàn bộ. Không phát biên nhận thành công khi ghi thất bại. |

Ca hồi quy có sẵn, chọn theo nhóm bị tác động, ghép đường dẫn và tên bằng `::`.

- T2 · `tests/unit/test_verified_apply.py` — `test_content_not_size_or_mtime`, `test_companions_and_expiry`.
- T3 · `tests/unit/test_v10_refilter_previews.py` — `test_cached_without_store_stays_fresh_required`, `test_selector_v10_same_drops_fresh_vs_refilter`. `tests/integration/test_refilter_thumbnail_hydration.py` — `test_reclassify_hydrated_matches_thumbnail_present`.
- T4 · `tests/unit/test_gu_copy.py` — `test_inheritance_old_custom_v4_only_repairs_context_on_explicit_refilter`, `test_inheritance_switch_preserves_measured_revision_and_target_choices`. `tests/unit/test_budget_preview.py` — `test_warm_fit_matches_full_by_id`. `tests/unit/test_cap_preview.py` — `test_cached_v10_reselects_and_resigns`.
- T5 · `tests/unit/test_quantity_preview.py` — `test_memory_bound_refill_and_detached_publication`, `test_published_refill_rejects_stale_source`.
- T6 · `tests/integration/test_reclassification_snapshot_persistence.py` — `test_revision_conflict_rolls_back_earlier_evidence_and_run_settings`.

AST các tệp Python đổi và `git diff --check` tối đa 30 giây. Lưu lệnh, HEAD và hash tệp chưa commit, fixture, timeout, exit, log và XML riêng trong `build/refilter-parity/<receipt>/`. Không thêm dữ liệu QA vào Git. Không chạy Qt qua test có import giao diện.

## G4 · Bản chạy chung

DEV_CANDIDATE theo yêu cầu triển khai. Khi chuyển sang build đã được chủ cho phép, cần mã đã commit và cây đầu vào sạch. Dùng `.\build.cmd --check` rồi `.\build.cmd` dưới giám sát tối đa 900 giây. Kiểm PE, SHA-256, commit, dependency lock, model, license, resolver nhúng trỏ về repo/models và không có models kế EXE. Ghi đường dẫn báo cáo mới, không ghi đè bản trước.

## G5 · Một đợt 576 RAW sau khi cả hai thay đổi đã sẵn sàng

**Chuẩn bị** — Chủ thao tác GUI trên bản chung. Chọn đúng bộ RAW_ONLY 576 ảnh qua manifest và dấu vân tay, giữ nguyên nguồn. Ghi commit, SHA EXE, phiên bản model, provider, nguồn, Gu và thông số thực áp dụng. Dùng phiên thử mới, không lọc đè phiên cũ `[private-id]`. Không xóa cache. AI chỉ đối chiếu chứng cứ liên kết được với từng thao tác. Không mượn quyền chạy Qt từ các đợt cũ.

| Bước trong cùng đợt | Thao tác và tiêu chí |
|---|---|
| A · Chuẩn độc lập | Kiểm cấu hình NEW Ít duyệt V10, tạo bản nhân bản cùng cấu hình để dùng ở C. Chọn **Phân tích mới** với NEW một lần. Xác nhận fresh, force_cold, namespace riêng, nguồn phép đo, không lấy lại quyết định cũ. Ghi bản chuẩn sau khi lưu xong, trước khi lọc lại. Nếu thiếu bằng chứng cách ly, đánh dấu FRESH_ISOLATION_NOT_VERIFIED. |
| B · Lọc lại | Giữ nguyên Gu và nguồn. Lần B1 tính đầy đủ trên số đo lưu, làm mốc thời gian. B2 bấm lại khi mốc đã sẵn sàng. Log phải cho biết nhánh thực chạy. So A–B1, A–B2 và B1–B2. Nếu quay sang phân tích khác hoặc không hit, không tính là thành công của tối ưu. |
| C · Đổi Gu | Chọn bản nhân bản nguyên cấu hình, Thử và Áp dụng, sau đó Lọc lại. So với A và xác nhận Gu hiển thị, ID, tên, luật và hạn mức đúng sau lưu. Kiểm tra sample_344, sample_346, sample_345, lý do mờ/mắt và ảnh rung A030 nếu khớp định danh. Không ép nhãn theo kết quả mô phỏng cũ. |
| D · Đổi hạn mức | Trên bản sao đổi một mục tiêu giữ, Thử → Áp dụng → Lọc lại, kiểm tra lực tác động và đường chạy. Khôi phục NEW ban đầu rồi so lại A. Với cấu hình đã đổi, so nhánh nhanh và đường đầy đủ từ cùng số đo bằng T4. Chỉ tuyên bố tương đương phân tích mới trên album cho cấu hình đã có chuẩn độc lập. |
| E · Bảo vệ | Sau các phép so tự động, thử giữ/bỏ tay và cặp ghép hợp lệ nếu có trên phiên thử, xem Thận trọng, kiểm tra kết quả sau lọc lại và mở lại. Đối chiếu bộ đếm, lý do, ảnh đại diện và danh sách dự kiến chuyển. Không chuyển ảnh. Ghi NOT_TESTED cho ca không có dữ liệu. |

**Chốt từng ảnh** — Dùng khóa ổn định của ảnh logic và dấu vân tay cả họ tệp. Phải có 576 khóa duy nhất và hai tập trùng nhau. Lưu riêng biên nhận QA cục bộ giới hạn cho từng trace sau commit, không thay thế biên nhận trước. So đúng các trường sau.

- Trạng thái kỹ thuật và nguồn, Đạt/Dự phòng/Duyệt/Bỏ, quyết định máy, mã lỗi và lý do cuối, trạng thái override, merge và khóa.
- Tập thành viên cảnh, nhóm, loạt, dáng, hạng, đại diện, liên kết thay thế trực tiếp, nguyên nhân dự phòng, bảo vệ bàn, mời bàn, lựa chọn cuối và danh sách chuyển. Chuẩn hóa ID nhóm phát sinh theo tập thành viên, giữ nguyên ID ảnh đích. Kiểm chữ ký hợp lệ theo Gu riêng.
- Tách thời gian, trace, revision giao dịch và tên hiển thị khỏi so sánh kết quả. Ghi chúng riêng để phát hiện nhầm phiên. Nếu snapshot thiếu dữ liệu thì NOT_VERIFIED. Nếu khác dù một ảnh thì FAIL, ghi khóa ảnh, trường khác và bước sai đầu tiên. Không chỉnh ngưỡng để làm khớp.

**Chốt hiệu năng** — Ghi vào `diagnostics/` dưới gốc dữ liệu của phiên thử. Liên kết `RUN_COMMITTED`, `v9-refilter-*.jsonl`, `fit-preview-*.jsonl` và biên nhận QA bằng run ID, generation, trace riêng, phiên bản Gu và revision. Ghi thời gian thực từ bấm đến lưu và thông báo, thời gian quét, hash, đọc thumbnail, phân loại, so cặp, DINO, hạn mức và ghi DB, số file/byte, hit/miss, giải mã, suy luận và lý do chạy lại. Không cộng thời gian CPU song song thành thời gian chờ.

Báo B1, B2, chênh giây và phần trăm khi B1 > 0. Đạt tốc độ quan sát nếu B2 nhanh hơn B1, có bằng chứng giảm việc và sai khác quyết định **0/576**. Một cặp chỉ đại diện cho đợt này. Nếu chênh lệch không rõ, báo chưa kết luận. Không lấy số đo cũ làm đối chứng. Tách CODE, TARGETED_CHECKS, BUILD, GUI_OWNER, REAL_RUN_EFFECTIVENESS và PERFORMANCE_EVIDENCE.

### T3S · SFace sau G5

Cùng môi trường, hạn 120 giây và biên nhận G3. Đỏ rồi xanh cho tests/unit/test_refilter_parity.py::test_sface_replay_distinguishes_no_match_from_missing và ::test_sface_replay_rejects_unverified_attempt. Hồi quy cụ thể gồm ::test_required_evidence_or_explicit_stop, tests/test_sface_overlap.py (bốn ca), tests/unit/test_tail_parallel.py::test_sface_prefetch_workers_and_resolve_cancel và tests/unit/test_v10_refilter_previews.py::test_selector_v10_same_drops_fresh_vs_refilter. Chỉ chạy các ca này. G4 theo quy trình trên, G5 ngoại lệ D004, D005, D011 theo yêu cầu mới của chủ máy. Kiểm GUI EXE thật, dữ liệu biệt lập, tối đa 3600 giây. A, B1, B2 và C, đối chiếu khi mở lại. Kiểm tra số mặt, vector và nhãn từng ảnh. Không chạy chuyển ảnh.

### T2H · Kiểm tra lịch đọc SHA-256

Dùng cùng môi trường G3, timeout 120 giây, chỉ kiểm thử không Qt. tests/unit/test_refilter_hashing.py kiểm giới hạn 2/4 luồng, thứ tự hoàn thành khác nhau, hủy trong lúc đọc, lỗi tệp, đổi byte giữ nguyên size/mtime, tệp phụ, counter, đường proof, nguồn hỗn hợp và đối chiếu quyết định từng ảnh. Hồi quy tests/unit/test_refilter_parity.py::test_whole_session_and_subset, ::test_target_profile_matches_fresh_pipeline, tests/unit/test_verified_apply.py::test_content_not_size_or_mtime, ::test_companions_and_expiry, ::test_cancel_pending. Dùng ảnh tạm, không lấy thời gian ca giả làm hiệu năng thực. Chủ đã yêu cầu GUI trên EXE mới. Dùng môi trường độc lập với cùng thông số NEW, đối chiếu A/B1/B2 theo G5 và so với chuẩn 809e79a, mở lại lịch sử, đo hash_files, hash_bytes, hash_workers, source_sha_ms, to_notify_ms của đúng trace.

### T2I · Lịch đọc thích ứng cho Lọc lại

G3 dùng môi trường và hạn 120 giây của T2H. Đỏ chỉ ca mới trong tests/unit/test_refilter_hashing.py, xanh toàn nhóm T2H gồm T4 như trên. Dùng đồng hồ giả để kiểm các nhánh và dữ liệu tạm để kiểm SHA, hủy, số lần đọc, thứ tự, quyết định. Không suy tốc độ từ fixture. AST và diff 30 giây. G4 quy trình DEV ở trên, G5 theo chủ duyệt, GUI Windows 3600 giây cùng thông số NEW từ gui-a297608, phiên riêng. A mới, B1 đầy đủ, B2 có cache, mở lại. So quyết định từng ảnh và số byte với a297608, ghi số luồng, tốc độ mẫu, kiểm nguồn và đến thông báo. Giữ nguyên ảnh, lịch sử và EXE cũ. Hiệu năng chỉ cho lượt đo.
