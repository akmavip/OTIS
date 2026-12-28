# ADR-002 · Dùng chung model cho DEV

[Danh mục ADR](README.md) · Ghi nhận 28/12/2026 · Đang áp dụng tại mốc source `55a8469` · Chưa có bản thay thế.

## Bối cảnh

Nhiều bản thử có thể nhân bản trọng số hoặc chọn sai phiên bản.

## Lựa chọn và lý do

Resolver tìm model tại checkout khi EXE nằm dưới dist hợp lệ. Đối chiếu hash và chặn bản sao cạnh candidate theo D002.

## Phương án so sánh

Chép model cạnh mọi EXE tiện di chuyển nhưng làm tăng dung lượng và nguy cơ lệch bộ model.

## Hệ quả và cách kiểm chứng

Candidate phụ thuộc layout checkout. Kiểm tra resolver, packager và report trước khi nghiệm thu. Đối chiếu [model_directory](../../src/otis_culling/models/installed.py) và [sổ rủi ro](../RISKS.md).
