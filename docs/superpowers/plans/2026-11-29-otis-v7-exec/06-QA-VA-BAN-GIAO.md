# V7 — Manifest QA và bàn giao, R1

> **SHARED_EXECUTION_CONTRACT_v1.1 (mandatory for NEW/RESUMED work):** Before using this historical plan/prompt, read repository AGENTS.md and docs/engineering-contract/00-START-HERE.md, 01-SOURCE-SAFETY.md, 02-LEAN-QA-LOGS.md, 03-BUILD-HANDOFF.md, 06-DECISION-REGISTRY.md and 07-REVIEW-GATES.md (04 for new plans). Record PLAN_CONTRACT_ACK=v1.1 and applicable D IDs. Historical feature scope/evidence stays unchanged; current contract overrides automatic GUI/full-album QA, model copies and auto-handoff. DEV packager fixed in 6b5f7b6; recheck actual layout, block on regression.

Nguồn duy nhất cho test/lệnh/deadline. Kế thừa V6 R4 LEAN; V7 chọn 0 Qt test và owner GUI100%. Tên thư mục/runner QA_V6 là hạ tầng đang dùng, không phải yêu cầu chạy suite V6.

## 1. Manifest tối thiểu

| Profile | Exact selector / lệnh con | Khi nào chạy / giá trị chứng minh |
|---|---|---|
| U1 | Bốn nodes liệt kê bên dưới | G1: default migration + factory/custom/history/recipe |
| U2 | Ba nodes bên dưới | G1: new-less scope, fallback/guards/lifecycle; bảo vệ automatic quota |
| U3 | Một node bên dưới | G2: formatter trạng thái hiệu lực/provenance, không Qt |
| R | tools/replay_v7_review.py --section all | G1: production policy + manual transaction trên subset thực; G2 dùng lại nếu footprint data không đổi |
| S | ast.parse các Python thay đổi + git diff --check | Mỗi nhóm diff thực sự đổi; không import app |
| B | tools/package_windows.py --dist-dir dist/v7-candidate-<build_commit12> | Một candidate cuối sau source commit sạch; không launch EXE |

U1/U2/U3/R/S deadline30s/run. B600s/run. Cleanup tối đa15s ngoài deadline. Không album/inference/model download/performance, không full file/suite, không pytest không selector, không QApplication/QWidget/GUI automation.

### U1 — reuse3 nodes, thêm1 node dữ liệu

- tests/test_decision_profiles032.py::test_profile_migration_and_atomic_independent_modes
- tests/test_decision_profiles032.py::test_archived_profile_survives_rename_edit_delete
- tests/test_decision_profiles032.py::test_v7_default_migration_is_once_and_preserves_saved_gu
- tests/unit/test_profiles_two_modes.py::test_factory_actions

Giữ assertions stale-version, params riêng, history sau rename/delete. Chỉ đổi expected startup/factory Less thuộc scope. Node mới dùng bảng case cho: DB mới, factory default cũ, custom default, default sau marker, rollback; old/new recipe save/load/duplicate/mode switch; marker bool/2 hoặc recipe1+policy0 bị từ chối. Archive không tự nâng recipe. Factory assertions phải khóa params/rules automatic/cautious/standard và legacy Less, không chỉ check mode string.

### U2 — hai nodes mới + một regression automatic

- tests/unit/test_v7_less_review.py::test_v7_policy_is_scoped_and_does_not_sample_reviews
- tests/unit/test_v7_less_review.py::test_best_available_selection_preserves_guards_and_lifecycle
- tests/unit/test_review_quota.py::test_bands_follow_risk_and_capacity

Dùng fixture tests/unit/v3_records.py và consumer evaluate/apply_review_quota/resolve_set/disposition thật, không fake evaluator. Parametrize gọn theo rủi ro, không tích Descartes mọi mode×mọi lỗi:

- New-less: ít bằng chứng giữ cảnh báo, reject rõ vẫn reject, explicit custom review giữ; no quota sampling dù quota percent lưu10; mode đổi không nhận band/marker cũ.
- Automatic/cautious/standard/recipe0 có expected riêng theo baseline; không hưởng branch V7.
- Representative: ưu tiên manual keep/eligible rep hiện hữu; quality tie dùng nét/ánh sáng; representative=first được tôn trọng; kết quả ổn định sau evaluate→resolve→evaluate→quota và serialize/reload.
- Bảng guard tối thiểu: source stale/pair conflict/technical/merge-protected; hard blur/motion/dark/edge; manual reject; thiếu phép đo/chủ thể không so sánh được. Một case có thể chứng minh nhiều guard; không lặp cùng semantics.
- Marker sai set/id, đổi mode hoặc source sau chọn không cứu ảnh; không đặt override cho máy.

RED phải thất bại ở assertion hành vi có nghĩa, không chỉ import/collection error. Đã có baseline PASS thì giữ receipt; không sửa product ngược để dựng RED.

### U3 — một node thuần dữ liệu

tests/unit/test_v7_comparison_status.py::test_peer_status_follows_effective_decision_and_provenance

Bảng literal ở03: keep/review/reject, manual vs machine, fallback warning và technical/source/pending ưu tiên. Đổi record quyết định rồi gọi lại helper phải phản ánh trạng thái mới. Không mock disposition thành kết quả mong muốn; không khởi tạo dialog. Callback/cache UI chỉ diff/syntax và H06 owner.

## 2. R — một replay có giá trị, không chạy lại spike

NEW tools/replay_v7_review.py; tái dùng cấu trúc script spike, gọi API sản phẩm. CLI bắt buộc --input-db, --run-id, --section all|manual|policy. Output report JSON dưới OTIS_QA_RUN, failure exit khác0; input mở SQLite mode=ro và thao tác trên bản sao/temp. Không sửa QA framework.

Input:
%USERPROFILE%\Desktop\mcp-workspace\OTIS_QA_V6\v7-plan-20261129\fixtures\norep-source-snapshot.db
SHA256 [private-digest]
Run [private-id].

Fixture gồm5 target và control sample_008.JPG; payload/settings nguồn nguyên bản, catalog counts đã điều chỉnh6 ảnh. Đọc manifest cùng folder, verify DB hash và fingerprint/size/mtime của5 nguồn. Nếu tệp thực đổi/mất: báo FIXTURE_DRIFT, tiếp tục unit/UI độc lập; không tìm lại bằng tên rồi gắn nhầm identity hoặc dùng live DB thay thế ngầm.

### R.manual

Từ trạng thái trước mỗi case, lần lượt keep từng target qua ReviewHistory.record_many, stage_related_choices, atomic_write và catalog.update_decisions thực:

- 5/5: một keep, bốn reject,0 review; đúng một override=True, không tạo false override cho peers.
- ReviewFilterIndex counts và next_unresolved_id cùng kết quả; control ngoài set nguyên.
- Undo → 0/0/5; Redo →1/4/0; readonly reopen từ copy →1/4/0.
- Một case giữ thêm ảnh: hai manual keep đều còn, peers khác reject.
- Một failure/revision-conflict có chủ ý tại transaction boundary sản phẩm để chứng minh rollback ledger+snapshot; không viết transaction giả ở replay rồi gọi đó là kiểm chứng app.
- Ghi rõ không gọi MainWindow._commit_review/GUI. Nếu API non-Qt không expose cùng orchestration, dùng helper thực sự sẵn có và nêu giới hạn, không thêm extraction/refactor chỉ để test UI.

### R.policy

Từ bản sao clean, tạo factory Less recipe1 và gọi evaluate, resolve/quota bằng API sản phẩm; lưu/reopen qua serializer thực. Expected: sample_004 keep, bốn peers reject,0 review; override của cả năm None, warning còn; raw measurements và control không đổi. Gọi lại chuỗi consumer không làm mất/đổi winner. Đổi mode/history dùng semantics cũ, marker không rò.

Cấm gán policy_result.action=keep, representative_eligible=True hoặc mock disposition để tạo expected; overlay prototype chỉ là evidence thiết kế. Nếu selector ra ảnh khác, điều tra tiers/guard thật trong ngân sách; không đổi expected chỉ cho xanh.

G1 chạy --section all một lần GREEN. G2 chỉ UI/caption thì reuse. Chỉ khi manual/data footprint bị sửa mới chạy --section manual; nếu policy thay đổi chỉ chạy --section policy. Không chạy cả3 lượt mặc định.

## 3. Runtime đã xác minh và bootstrap tối thiểu

Repo: %USERPROFILE%/Desktop/mcp-workspace/OTIS_CULLING
Python: build\eta-python\cpython-3.12.10-windows-x86_64-none\python.exe
Packages: .venv-build\Lib\site-packages
.venv-build\Scripts\python.exe hiện hỏng đường Python312; không cài lại venv. Python314 chỉ dùng stdlib đọc/ghi, không chạy package/native/build.

Receipt build đã thành công để tham chiếu invocation:
%USERPROFILE%\Desktop\mcp-workspace\OTIS_QA_V6\pair-recovery-final-handoff\runs\build-dd434b017c75\receipt.json

Tạo campaign mới là con trực tiếp của OTIS_QA_V6, ví dụ v7-r1-20261129-01; chọn suffix chưa tồn tại. Bootstrap sau lưu ngoài repo trong campaign. Đây là shim import/path dùng runner cũ, không framework mới. Không sửa qa_v5/qa_v6 hoặc nới dependency pins.

    # bootstrap.py — packages, repo, mode, then child arguments
    import os
    import runpy
    import sys
    from pathlib import Path

    packages, repo_text, mode, *args = sys.argv[1:]
    repo = Path(repo_text)
    paths = [str(repo / "src"), packages, str(repo), str(repo / "tools")]
    sys.path[:0] = paths
    os.environ["PYTHONPATH"] = os.pathsep.join(paths)
    os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
    os.environ["PYTHONUTF8"] = "1"
    if mode in {"pytest", "replay"}:
        run = Path(os.environ["OTIS_QA_RUN"])
        models = run / "empty-models"
        models.mkdir(exist_ok=True)
        os.environ["OTIS_CULLING_MODELS"] = str(models)
    if mode == "pytest":
        os.environ["PYTEST_DISABLE_PLUGIN_AUTOLOAD"] = "1"
        from qa_v6 import validate_selectors
        from qa_v5 import pytest_child
        validate_selectors(args)
        raise SystemExit(pytest_child(run, 30, args))
    if mode == "build":
        native = Path(os.environ["SystemRoot"]) / "System32" / "WindowsPowerShell" / "v1.0"
        os.environ["PATH"] = str(native) + os.pathsep + os.environ.get("PATH", "")
        os.environ.pop("PSModulePath", None)
    if mode not in {"script", "replay", "build"} or not args:
        raise SystemExit("Invalid bootstrap mode or missing script")
    sys.argv = args
    runpy.run_path(args[0], run_name="__main__")

Outer shim chạy qa_v6 run; runner cô lập AppData/TEMP rồi child shim chèn lại packages. Không dùng qa_v6 pytest trực tiếp với portable interpreter vì child PYTHONPATH thiếu packages. Disable plugin autoload tránh vô tình nạp pytest-qt.

PowerShell mẫu; sửa campaign sang tên thực duy nhất, dùng array arguments, không dùng Invoke-Expression:

    $OtisRepo = '%USERPROFILE%/Desktop/mcp-workspace/OTIS_CULLING'
    $OtisPy = "$OtisRepo\build\eta-python\cpython-3.12.10-windows-x86_64-none\python.exe"
    $OtisPackages = "$OtisRepo\.venv-build\Lib\site-packages"
    $OtisQa = '%USERPROFILE%\Desktop\mcp-workspace\OTIS_QA_V6\v7-r1-20261129-01'
    $OtisBoot = "$OtisQa\bootstrap.py"
    Set-Location -LiteralPath $OtisRepo

Invocation U1 GREEN; RED dùng đúng node mới/expected mới cần chứng minh, không cần rerun nodes baseline không liên quan:

    $OtisNodes = @(
        'tests/test_decision_profiles032.py::test_profile_migration_and_atomic_independent_modes',
        'tests/test_decision_profiles032.py::test_archived_profile_survives_rename_edit_delete',
        'tests/test_decision_profiles032.py::test_v7_default_migration_is_once_and_preserves_saved_gu',
        'tests/unit/test_profiles_two_modes.py::test_factory_actions'
    )
    & $OtisPy -B $OtisBoot $OtisPackages $OtisRepo script "$OtisRepo\tools\qa_v6.py" run --campaign $OtisQa --name u1-green --timeout 30 -- $OtisPy -B $OtisBoot $OtisPackages $OtisRepo pytest @OtisNodes

U2/U3 thay array bằng exact selectors tương ứng, name duy nhất u2-green/u3-green. Không dùng một file hay thư mục thay node. Mỗi run folder chỉ được tạo một lần; tên retry khác không reset issue budget.

Invocation replay:

    $OtisFixture = '%USERPROFILE%\Desktop\mcp-workspace\OTIS_QA_V6\v7-plan-20261129\fixtures\norep-source-snapshot.db'
    & $OtisPy -B $OtisBoot $OtisPackages $OtisRepo script "$OtisRepo\tools\qa_v6.py" run --campaign $OtisQa --name r-all-green --timeout 30 -- $OtisPy -B $OtisBoot $OtisPackages $OtisRepo replay "$OtisRepo\tools\replay_v7_review.py" --input-db $OtisFixture --run-id [private-id] --section all

S: script ngắn ngoài repo lấy union Python đã sửa/stage/untracked thuộc nhóm (git diff HEAD --name-only và git ls-files --others --exclude-standard), ast.parse(read_text utf-8-sig), sau đó git -c core.whitespace=cr-at-eol diff --check HEAD. Không bỏ qua file test/helper mới chưa tracked; không compile/import toàn repo. Chạy script dưới qa_v6 run --timeout30 và bootstrap mode script như trên. Receipt ghi danh sách path/hash; không tạo tests cho shim/S.

Invocation build sau commit/push và xác nhận tracked inputs sạch:

    $OtisBuildCommit = (git rev-parse HEAD).Trim()
    $OtisCandidate = "$OtisRepo\dist\v7-candidate-$($OtisBuildCommit.Substring(0,12))"
    & $OtisPy -B $OtisBoot $OtisPackages $OtisRepo script "$OtisRepo\tools\qa_v6.py" run --campaign $OtisQa --name build-final --timeout 600 -- $OtisPy -B $OtisBoot $OtisPackages $OtisRepo build "$OtisRepo\tools\package_windows.py" --dist-dir $OtisCandidate

Native PowerShell PATH/PSModulePath ở shim lặp đúng build workaround đã PASS; không nới lock. Poll công cụ từng lần tối đa60s, báo tiến độ; watchdog600s là deadline tổng, không phải sleep/tool call600s.

## 4. Budget, receipt reuse và BLOCKED

Một issue có một lượt tái hiện và tối đa hai lượt tiếp theo với giả thuyết/patch cụ thể. Hai TIMEOUT hoặc hai lượt sau chưa giải quyết → BLOCKED. Tổng budget giữ nguyên xuyên task, final và resume. Planned RED assertion là chứng cứ yêu cầu; lỗi/hang của runtime vẫn tính budget, không biến collection error thành RED hợp lệ.

Không lặp test chỉ vì commit/task/phiên mới. Receipt GREEN còn dùng được nếu các symbols, dependency, params/fixture liên quan không đổi. Ghi path receipt, source/diff identity, selectors, outcome, footprint và lý do reuse trong checkpoint; docs-only không làm data receipt hết hạn. Receipt không được giả ghi status PASS.

Kết quả valid cần exit0, assertions đúng, actual collection đúng nodes, timeout không xảy ra, remaining_owned_pids rỗng, cleanup COMPLETE. Các lượt EXPECTED_RED ghi riêng; không tính PASS. Runner thuộc campaign nào chỉ được cleanup PID+create_time thuộc campaign ấy; không kill theo tên hoặc chạm app owner.

Environment/build/push blocker: ghi đúng nguyên nhân. Không force push, sửa pins/runner, tăng timeout hoặc chạy full suite để né. Hoàn tất phần độc lập rồi báo blocker cụ thể. Không hứa “luôn thành công” khi thiếu điều kiện thực.

Candidate folder phải mới. Nếu một build fail để lại partial folder, chỉ xử lý folder do run ấy tạo, xác minh provenance và không có process sở hữu còn chạy; giữ report lỗi trong campaign trước cleanup/retry. Không xóa candidate cũ hoặc root EXE để thử lại.

## 5. Bàn giao và cổng hoàn thành

Một candidate dưới dist/v7-candidate-<build_commit12>:

- OTIS_CULLING.exe và build-report.json do packager tạo; SHA256 thực, commit và PACKAGE_CONTENTS_VERIFIED.
- README.md: cách dùng candidate với layout/model lookup đang có; không clone repo/copy source thứ hai.
- REPORT.md: CODE_COMPLETE, DATA_CHECKS_PASS, BUILD_PASS hoặc blocker; source/build/report commit, receipts còn áp dụng, known limitations. Không sửa build-report do packager để giả trạng thái.
- MANUAL_REVIEW.md: H01–H06 từ03 với cột NOT_RUN/PASS/FAIL do owner cập nhật; H06 trạng thái bên phải là mục độc lập.

Giữ version package/runtime đồng bộ hiện có; “V7” là tên update/candidate, không tự nâng semver/toolchain. Build inputs cần sạch: commit chỉ scope của mình, không stage/reset owner changes. Sau build có thể commit docs/checkpoint; không rebuild khi chỉ thay báo cáo. Build commit phải luôn trỏ source thật của EXE.

READY_FOR_OWNER_UI_TEST = code/data/build đạt + UI_PENDING_OWNER. PRODUCT_PASS chỉ khi owner xác nhận GUI. Nếu B bị chặn, vẫn giao source/data/report và gọi BUILD_BLOCKED, không gọi candidate đã chạy.

Bảy FAIL tồn đọng V5 và sáu Qt đã có receipt PASS ở V6 (Q1,Q2,Q3,U4); không copy chúng thành nợ V7 hay chạy lại. V7 chỉ mở regression mới khi có evidence trong scope và ghi exact non-Qt selector trước chạy.
