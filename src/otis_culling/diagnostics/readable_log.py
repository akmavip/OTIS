"""Read a single existing analysis trace on demand, outside the filtering path."""
from datetime import datetime
import json
import math
from pathlib import Path
import re
from uuid import uuid4


def _number(value):
    return type(value) in (float, int) and math.isfinite(value) and value >= 0


def _seconds(value):
    return f"{value:.2f}".replace(".", ",") + " giây"


def _rate(count, seconds):
    return f"{count / seconds:.2f}".replace(".", ",") + " ảnh/giây"


def _photo(row, names):
    key = row.get("asset_id")
    if not isinstance(key, str) or not re.fullmatch("[a-fA-F0-9]{16,64}", key):
        return "Ảnh chưa rõ mã"
    name = Path(names.get(key, "")).name.replace("\n", " ").replace("\r", " ")
    return f"{name} ({key[:10]})" if name else "Ảnh " + key[:10]


def write_report(source, output, names=None):
    """Only translate known fields. A completed worker alone does not prove a save."""
    starts = {}
    last_plan = None
    previous = None
    stamp = "Chưa rõ giờ"
    saved = stopped = failed = False
    damaged = 0
    trace = None
    names = names or {}

    def note(message, level="THÔNG TIN", file="Cả lượt"):
        output.write(f"{stamp} - {level} - {file} - {message}\n")

    for line in source:
        if not line.strip():
            continue
        try:
            row = json.loads(line)
            if not isinstance(row, dict) or not _number(row.get("t")):
                raise ValueError
            now = row["t"]
            stamp = datetime.fromtimestamp(now).strftime("%d/%m/%Y %H:%M:%S")
            event = row["event"]
            if row.get("trace_id"):
                if trace is None:
                    trace = row["trace_id"]
                if trace != row["trace_id"]:
                    raise ValueError
            if event == "ANALYSIS_START":
                starts["analysis"] = now
                mode = "RAW" if row.get("source_mode") == "RAW_ONLY" else "ảnh"
                note(f"Bắt đầu lọc {mode}." + (" Phân tích mới." if row.get("fresh") else ""))
            elif event == "PARSER_SUMMARY":
                gpu, cpu, fallback = (row[k] for k in ("gpu_calls", "cpu_calls", "fallback_calls"))
                if not all(type(v) is int and v >= 0 for v in (gpu, cpu, fallback)) or fallback > cpu:
                    raise ValueError
                adapter = " ".join(str(row.get("adapter") or "").split())[:128]
                peak = row.get("peak_vram_bytes")
                device = f" ({adapter} · DirectML)" if adapter and gpu else ""
                note(f"Phân vùng mặt · GPU {gpu} lượt{device}, CPU {cpu} lượt, "
                     f"trong đó {fallback} lượt CPU dự phòng.")
                if _number(peak):
                    note(f"VRAM cục bộ cao nhất ghi nhận của tiến trình DirectML là {peak / 2**20:.1f} MiB.")
                elif gpu:
                    note("Không có số đo VRAM cho lượt này.")
                reason = {"STARTUP": "Không khởi động được GPU.",
                          "INFERENCE": "Gặp lỗi khi xử lý bằng GPU.",
                          "POOL": "Luồng xử lý song song bị gián đoạn."}.get(row.get("failure"))
                if reason:
                    note(reason + " Đã chuyển sang CPU.", "CẢNH BÁO")
            elif event == "V11_ANALYSIS_MODE" and row.get("mode") == "SERIAL":
                note("Đang xử lý lần lượt từng ảnh.")
            elif event == "V11_ANALYSIS_PLAN":
                workers = row.get("effective_workers", row.get("workers"))
                limited = row.get("reason") == "MEMORY_PRESSURE"
                if type(workers) is int and (workers, limited) != last_plan:
                    last_plan = workers, limited
                    reason = "Ít RAM trống. " if limited else ""
                    goal = " Mục tiêu CPU khoảng 70%." if row.get("cpu_target") == 70 else ""
                    note(f"{reason}Dự kiến xử lý đồng thời {workers} ảnh.{goal}",
                         "CẢNH BÁO" if limited else "THÔNG TIN")
            elif event == "RESOURCE_SAMPLE" and row.get("phase") == "ANALYSIS":
                count, cpu, ram = row.get("processed"), row.get("cpu_percent"), row.get("available_bytes")
                if type(count) is int and _number(cpu) and _number(ram):
                    text = f"Đã phân tích {count} ảnh. CPU toàn máy {cpu:.0f}%, RAM trống {ram / 2**30:.1f} GiB."
                    if previous and count > previous[0] and now > previous[1]:
                        text += " Tốc độ đoạn vừa rồi " + _rate(count - previous[0], now - previous[1]) + "."
                    previous = count, now
                    note(text)
            elif event == "ASSET_DONE":
                ms = row.get("elapsed_ms")
                duration = " Mất " + _seconds(ms / 1000) + "." if _number(ms) else ""
                if row.get("status") != "OK":
                    problem = {
                        "UNREADABLE": "Không đọc được ảnh. Hãy thử mở tệp gốc.",
                        "RAW_UNSUPPORTED": "Không đọc được định dạng RAW này.",
                        "STALE_SOURCE": "Tệp đã thay đổi. Hãy phân tích lại.",
                    }.get(row.get("status"), "Chưa xử lý được ảnh. Kiểm tra tệp gốc và quyền đọc.")
                    note(problem + duration, "LỖI", _photo(row, names))
                elif row.get("analysis_pass") != "final_verify" and "verify" not in starts:
                    action = "Dùng lại kết quả đã lưu." if row.get("origin") == "CACHE" else "Đã phân tích."
                    note(action + duration, file=_photo(row, names))
            elif event == "FINAL_VERIFY_START":
                starts["verify"] = now
                if "analysis" in starts and now > starts["analysis"]:
                    note("Từ khi bắt đầu đến trước bước kiểm tra cuối mất " + _seconds(now - starts["analysis"]) + ".")
                note("Đang kiểm tra lại ảnh gốc trước khi chọn ảnh.")
            elif event == "FINALIZE_START":
                starts["group"] = now
                note("Đang so sánh các ảnh cùng cảnh và chọn ảnh Đạt.")
            elif event in ("FINAL_VERIFY_END", "FINALIZE_END"):
                key, title = ("verify", "Kiểm tra ảnh gốc") if event == "FINAL_VERIFY_END" else ("group", "Chọn ảnh")
                if key in starts and now >= starts[key]:
                    note(f"{title} mất {_seconds(now - starts[key])}.")
            elif event == "V11_ANALYSIS_FALLBACK":
                note("Không thể xử lý nhiều ảnh cùng lúc. Đã chuyển sang xử lý lần lượt.", "CẢNH BÁO")
            elif event in ("RAW_OBSERVATION_STORE", "RAW_OBSERVATIONS_POSTFLIGHT") and row.get("error"):
                note("Không lưu được dữ liệu để lọc lại nhanh. Kiểm tra dung lượng ổ đĩa.", "CẢNH BÁO")
            elif event == "ANALYSIS_CANCEL_REQUESTED":
                stopped = True
                note("Bạn đã yêu cầu dừng lọc.", "CẢNH BÁO")
            elif event == "ANALYSIS_END" and not stopped:
                if row.get("cancelled"):
                    stopped = True
                    note("Đã dừng phân tích.", "CẢNH BÁO")
                elif row.get("success") is False:
                    failed = True
                    message = {
                        "MODEL_HEALTH_BLOCKED": "Không tải được bộ nhận diện. Kiểm tra cài đặt ứng dụng.",
                        "MODEL_RUNTIME_FAILED": "Bộ nhận diện gặp lỗi khi lọc. Hãy giữ nhật ký gốc để kiểm tra.",
                        "MODEL_CLOSE_FAILED": "Không đóng được bộ nhận diện. Hãy khởi động lại ứng dụng.",
                        "SOURCE_CHANGED_DURING_ANALYSIS": "Ảnh gốc đã thay đổi trong lúc lọc. Hãy phân tích lại.",
                    }.get(row.get("problem"), "Quá trình phân tích bị gián đoạn. Xem bước cuối trước dòng này và giữ tệp nhật ký gốc.")
                    note(message, "LỖI")
            elif event == "MODEL_STAGE_SUMMARY":
                stages = row.get("stage_elapsed_ms", {})
                descriptions = {"ASSET_SOURCE_HASH": "kiểm tra tệp", "ASSET_DECODE": "đọc ảnh xem trước",
                                "FACE_STACK": "tìm khuôn mặt", "FACE_DETAIL": "soi chi tiết khuôn mặt",
                                "POSE_HAND_STACK": "nhận diện tư thế và tay", "ASSET_QUALITY": "đo chất lượng ảnh"}
                measured = [(stages[k], label) for k, label in descriptions.items()
                            if _number(stages.get(k)) and stages[k] > 0]
                if measured:
                    top = ", ".join(label for _, label in sorted(measured, reverse=True)[:3])
                    note(f"Các bước dùng nhiều thời gian xử lý nhất gồm {top}. Các bước có thể chạy cùng lúc.")
            elif event == "DONE_START":
                if row.get("photos") == 0:
                    failed = True
                    note("Không có ảnh để lưu. Kiểm tra định dạng ảnh và quyền đọc thư mục.", "CẢNH BÁO")
                else:
                    note("Đang lưu kết quả vào lịch sử.")
            elif event == "SESSION_SAVE_FAILED":
                failed = True
                note("Không lưu được phiên. Kiểm tra dung lượng và quyền ghi ổ đĩa.", "LỖI")
            elif event == "RUN_COMMITTED":
                counts = row["counts"]
                kept, rejected, review, errors = (counts.get(k, 0) for k in ("keep", "reject", "review", "technical"))
                if not all(type(n) is int and n >= 0 for n in (kept, rejected, review, errors)):
                    raise ValueError
                label = "lọc lại" if row.get("kind") == "refilter" else "lọc"
                run = row.get("run_id")
                code = f" Mã phiên {run}." if isinstance(run, str) and re.fullmatch("[a-fA-F0-9-]{32,36}", run) else ""
                note(f"Đã lưu kết quả {label}. Đạt {kept}, Bỏ và Dự phòng {rejected}, Cần duyệt {review}, Lỗi {errors}.{code}")
                saved = True
            elif event == "DONE_SHOWN":
                ms, count = row["since_click_ms"], row["photos"]
                if _number(ms) and ms and type(count) is int:
                    note(f"Từ lúc bấm đến khi hiện kết quả có {count} ảnh trong {_seconds(ms/1000)}, "
                         f"trung bình {_rate(count, ms/1000)}.")
            elif event in ("R3_TRACE_SUMMARY", "V10_TRACE_SUMMARY") and row.get("status") == "TRACE_NOT_VERIFIED":
                note("Một phần chi tiết không ghi được. Số liệu có thể thiếu.", "CẢNH BÁO")
        except (ValueError, TypeError, KeyError, OverflowError, AttributeError, RecursionError):
            damaged += 1
    if damaged:
        note(f"Có {damaged} dòng không đọc được hoặc thuộc lượt khác. Giữ tệp gốc để kiểm tra.", "CẢNH BÁO")
    if not saved:
        note("Chưa có xác nhận lưu kết quả." if stopped or failed else
             "Nhật ký kết thúc trước khi xác nhận lưu. Kiểm tra Lịch sử trước khi lọc lại.", "CẢNH BÁO")


def export_report(path, names):
    """Create a separate UTF-8 report. Never overwrite a trace or another report."""
    path = Path(path)
    dest = path.with_name(f"{path.stem}-{uuid4().hex[:8]}.log")
    with path.open(encoding="utf-8-sig", errors="replace") as source, dest.open("x", encoding="utf-8-sig") as output:
        write_report(source, output, names)
    return dest
