# v11.17 Source Impact Map

| File | Thay đổi | Rủi ro regression | Kiểm |
|---|---|---|---|
| `src/otis_culling/domain/settings.py` | `KEEP_BUDGET_DEFAULTS_V7`; validator nhận 7 + `decor_layout` bool | Gu v2–v6 bị từ chối nhầm | test decor + fence gu |
| `src/otis_culling/otis_profiles.py` | `factory_keep_budget_v7` seed từ v6→v1; save yêu cầu v7 | Mất lựa chọn v6 của chủ; ghi đè bảng cũ | test seed v6, test factory cũ (CONDITIONAL v6→v7) |
| `src/otis_culling/desktop/profile_editor.py` | checkbox decor, lines, fill/draft, tooltip, version tuples | Ô gu ẩn/hiện sai; diff sai | test `keep_budget_lines`; GUI chủ |
| `src/otis_culling/culling/keep_series.py` | `DECOR_LAYOUT`, `SubjectEncoder.layout`, nhánh decor trong `pose_groups(…, decor_layout=False)` | Đổi nhóm ảnh có người | N2, test pose v11.16 |
| `src/otis_culling/culling/keep_budget.py` | dispatch 7 → `_apply_v6`; marker/summary ghi version thực; thêm summary keys; cảnh báo trần v7 | v6 đổi hành vi | N1, test pose v11.16 |

Không đụng: `core.py`, `detail_decision.py`, `timing.py`, `build_series`, MOMENT, V10, catalog/cache schema, models.

## 07 Review-gate matrix

| Gate | Áp dụng |
|---|---|
| Source safety (01) | Ảnh gốc chỉ đọc; AppData chỉ đọc qua bản sao |
| Lean QA (02) | Chỉ node trong QA-MANIFEST |
| Build (03) | DEV_CANDIDATE, models chung |
| Decision registry (06) | PD-01..06 ở README |
