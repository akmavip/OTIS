# OTIS CULLING V7 — Spec đã chốt, Revision 1

Ngày 29/11/2026, UTC+7. Owner đã chốt yêu cầu trong chat và yêu cầu lập plan/prompt cho Codex 6.2 Sol High. Lượt lập plan chỉ ghi tài liệu và đóng băng chứng cứ; chưa sửa sản phẩm, chạy QA V7, build, commit hoặc push.

## 1. Mục tiêu và cách làm

Giảm thao tác Duyệt trong Ít duyệt; mặc định khởi động là Tự động; làm rõ trạng thái ảnh đối chiếu. Giữ Qt desktop, các phép đo và cơ chế lưu quyết định hiện có. Tái sử dụng số đo/ranker, chỉ thêm chính sách có phiên bản dành cho Ít duyệt. Phương án thay ngưỡng/model hoặc viết lại grouping đã loại khỏi phạm vi.

Repo duy nhất: %USERPROFILE%/Desktop/mcp-workspace/OTIS_CULLING.
Baseline lập plan: f5b608d95887620841801a97ecfb948c00c7fe1e trên v6/update, working tree sạch trước khi ghi plan. Candidate V6 gần nhất dùng source [private-id]; phần sau tới baseline là tài liệu. Khi bắt đầu thực thi phải đối chiếu Git thực tế.

Master: [00-README.md](superpowers/plans/2026-11-29-otis-v7-exec/00-README.md).
Manifest QA duy nhất: [06-QA-VA-BAN-GIAO.md](superpowers/plans/2026-11-29-otis-v7-exec/06-QA-VA-BAN-GIAO.md).

## 2. Yêu cầu và tiêu chí đạt

| ID | Yêu cầu đã chốt | Kết quả cần đạt |
|---|---|---|
| V7.01 | Gu cá nhân mặc định Tự động | Cài mới dùng automatic; cấu hình mặc định OTIS cũ (otis, less_review) được đổi một lần. Gu tự tạo/default khác giữ nguyên. Sau migration, lựa chọn người dùng chủ động lưu làm mặc định được tôn trọng. Bật/tắt gu lưu riêng, không reset mode mỗi lần toggle. |
| V7.02 | Khóa cấu hình Tự động và Thận trọng | Rules, params, quota và hành vi lọc của automatic/cautious giữ nguyên với cùng dữ liệu; standard khi tắt gu cũng giữ nguyên. Đổi chế độ khởi động không đổi cách automatic lọc ảnh. Gu cũ và snapshot thiếu marker V7 giữ nghĩa cũ. |
| V7.03 | Ít duyệt tự quyết nhiều hơn | Lỗi rõ đủ bằng chứng được bỏ; nghi vấn nhẹ giữ kèm cảnh báo; không tự lấy thêm ảnh vào Duyệt để đủ tỷ lệ. Chỉ tự chọn trong tập trùng/cùng khoảnh khắc đã xác nhận. Chọn đại diện tốt nhất tương đối khi đủ điều kiện; giữ cảnh báo, không giả quyết định thủ công. |
| V7.04 | Nhóm chưa có đại diện: giữ một, phần còn lại sang Bỏ | Với nhóm đã xác nhận, chưa có ảnh giữ tay, một thao tác giữ cho 1 Đạt, N-1 Bỏ, 0 Duyệt. Peers được bỏ do quan hệ đại diện, không ghi N-1 manual reject giả. Ảnh ngoài set và ảnh đã chủ động giữ không bị ghi đè. |
| V7.05 | Quyết định, số đếm và lịch sử đồng bộ | Review queue bỏ qua peers đã giải quyết, counter cập nhật một lần; Undo/Redo và mở lại phiên đúng. Save/revision conflict rollback toàn bộ. Người dùng có thể chủ động giữ thêm ảnh vì cảm xúc. |
| V7.06 | MỤC RIÊNG: trạng thái ảnh bên phải | Cạnh tên ảnh phải hiện ĐẠT / DUYỆT / BỎ và nguồn quyết định. Cập nhật khi quyết định thay đổi, Undo/Redo và đổi peer; áp dụng cả detail compare và scene compare. Chỉ có chữ “Ảnh đối chiếu” là FAIL H06. |

Bỏ là quyết định culling, không xóa hoặc chuyển tệp ảnh. Nếu mở Xem nhóm, các thành viên đã Bỏ vẫn có thể được xem để chọn lại; tab Duyệt chỉ chứa ảnh còn thực sự cần duyệt.

## 3. Chính sách Ít duyệt mới

Chi tiết thực thi, versioning và guards ở [02-GU-VA-TUONG-THICH.md](superpowers/plans/2026-11-29-otis-v7-exec/02-GU-VA-TUONG-THICH.md). Phạm vi hành vi mới chỉ khi workflow=3, policy_version=1, mode=less_review và less_review_policy_version=1.

- Giữ nguyên PARAMS và các ngưỡng đo toàn cục, gồm burst_gap_s=2.0, duplicate_sensitivity=50, eye/blur_sensitivity=67; variant_policy_version mặc định vẫn 0.
- Dùng quota_strategy=none cho Ít duyệt mới. “Lấy mẫu Duyệt 0%” là hành vi hiệu lực, không ghi review_quota_percent=0: range 5..15 hiện có được bảo toàn để gu chuyển mode không sai nghĩa.
- Factory Ít duyệt mới: reject EYES_CLOSED, BLUR, MOTION_BLUR, DARK_IMAGE, EDGE_INTRUDER và ảnh dư CONFIRMED_DUPLICATE/SAME_MOMENT; FACE_CHECK_UNAVAILABLE là technical; quy tắc còn lại đang có trong factory là keep, fallback keep. Evidence/source guards hiện có vẫn bắt buộc.
- Review phát sinh chỉ vì thiếu corroboration cho một rule reject BLUR/EYES_CLOSED được giữ có cảnh báo trong chế độ mới. Rule do người dùng chủ động đặt review vẫn được tôn trọng.
- Nếu có đại diện đủ chuẩn thì dùng đường chọn hiện tại. Fallback mới chỉ cứu một ảnh nhắm mắt trong confirmed set khi mặt chủ thể vẫn đo hợp lệ và đủ nét; không cứu hard blur/motion/dark/intruder, technical/source conflict, nguồn stale hoặc merge-protected.
- Ưu tiên quality gồm mắt/chủ thể, nét, biểu cảm có ý nghĩa, ánh sáng và framing. Dùng lại dung sai đã có; không phát minh score/threshold mới. Các chênh lệch biểu cảm nhỏ được coi đồng hạng.
- Nếu tất cả đều lỗi cứng hoặc thiếu chứng cứ cho fallback, giữ kết luận policy; không bắt buộc cứu một ảnh. Không ép mọi album có 0 Duyệt.
- Không gom những ảnh mới chỉ tương tự hoặc khác biến thể. Không mở rộng burst, discovery hay pair verification.

## 4. Tương thích và quyết định tay

Gu/profile cũ thiếu marker mới được hiểu là version 0; đọc/lưu lại/đổi mode không tự nâng cấp. Profile mới từ factory V7 lưu marker 1, nhưng chỉ kích hoạt hành vi mới ở less_review. Snapshot lịch sử là bản độc lập; không rewrite hàng loạt DB/checkpoint/cache.

Một migration cho default startup chỉ sửa default slot đủ điều kiện và marker trong cùng transaction; không sửa payload gu, personal_filter_switch, ảnh hay history. Không đổi default mỗi lần mở app.

Manual override luôn giữ ưu tiên hiện có sau các guard kỹ thuật/nguồn. Fallback của máy không đặt override=True. Giữ thêm ảnh vẫn là hành động chủ động của người dùng; không có auto reject ghi đè một manual keep khác.

## 5. Chứng cứ đã có, giới hạn rõ ràng

Nhóm thực: sample_003, sample_004, sample_005, sample_006, sample_007 tại:
[private-album]

Run nguồn: [private-id]; set M-[private-id].
Đã đối chiếu fingerprint/size/mtime của năm tệp với snapshot.

- Replay source V6: giữ lần lượt từng ảnh đều cho 1 keep, 4 reject, 0 review; Undo 0/0/5; Redo và mở lại 1/4/0; queue không còn ảnh nhóm; đối chứng ngoài nhóm không đổi.
- Spike chính sách dự kiến: cùng chủ thể đo HIGH, mắt CLOSED, mặt đủ nét; biểu cảm đồng hạng, face-detail tier chọn sample_004. Spike có overlay quyết định trên bản sao, không phải production V7.
- Vì baseline nhóm đã PASS, không tự tuyên bố tìm được bug core; không sửa core cho V7.04 nếu không có witness mới.
- Chưa có GUI acceptance trên EXE và chưa có production V7 PASS. Không coi replay số đo đã lưu là fresh inference hoặc benchmark.

Fixture bất biến đã xuất riêng, payload/settings nguyên bản; chỉ số đếm catalog điều chỉnh cho subset 6 ảnh (5 review + control sample_008 keep):
%USERPROFILE%\Desktop\mcp-workspace\OTIS_QA_V6\v7-plan-20261129\fixtures\norep-source-snapshot.db
SHA-256: [private-digest]
Manifest và các script/receipt spike nằm cùng thư mục. Không commit ảnh, face crops, embedding hoặc DB này lên Git.

## 6. Ngoài V7 và bàn giao

Hiệu năng/GPU/đa luồng/giải mã, deep logging và benchmark chuyển plan sau; chưa có căn cứ để tối ưu trong V7. Không nâng model/dependency, đổi default 3 giây, bật variant-v1 hoặc sửa thuật toán grouping chung.

V7 kế thừa hợp đồng LEAN V6 R4: một agent, một repo, một checkpoint, không full suite, không Qt/GUI automation trong manifest V7. Owner test GUI 100%; AI kiểm data quan trọng và build. Cổng bàn giao là CODE_COMPLETE + DATA_CHECKS_PASS + BUILD_PASS + UI_PENDING_OWNER. V7 không được gọi PRODUCT_PASS trước owner xác nhận.

Một folder bàn giao dưới dist/v7-candidate-<build_commit12>, dùng layout/model lookup hiện có. Không tạo repo/handoff source thứ hai; không ghi đè EXE đang chạy. Nếu chỉ sửa docs sau build, giữ build_commit riêng, không rebuild.
