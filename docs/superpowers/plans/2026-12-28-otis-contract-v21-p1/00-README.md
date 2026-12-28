# Contract v2.1 và các rủi ro P1

[Contract hiện hành](../../../engineering-contract/00-START-HERE.md) · PLAN_CONTRACT_ACK=v2.1 · D001–D035 · NO_BUILD. [Tác động](01-SOURCE-IMPACT-MAP.md) · [QA](QA-MANIFEST.md) · [Checkpoint](PROGRESS.md).

Chủ dự án yêu cầu kiểm hạn mức trước khi nâng lên v2.1 theo [quy chuẩn AI](../../../architecture/AI-DEVELOPMENT.md) và xử lý các mục P1 trong [sổ tổng hợp](../../../RISKS.md). G0 tại checkout chính, overnight/2026-12-27-quality-perf, HEAD 3ae7f49 khớp upstream cục bộ, 58 tệp đã thay đổi từ các đợt trước. Giữ toàn bộ. Không sửa P2/P3, thuật toán, model, Gu, chính sách hết hạn, schema hay dữ liệu thật. Không tự commit, push hoặc phát hành.

G1 xác nhận caller và ghi biên. G2 nâng quy chuẩn, sau đó từng mục độc lập. G3 kiểm từng nhóm, dừng nếu phát hiện ghi sai hoặc thiếu bằng chứng. G4–G6 không yêu cầu. Chủ dự án nghiệm thu GUI và lượt thật. Khi cần quay lui, cô lập thay đổi mới theo nhóm, giữ nguyên dữ liệu người dùng.
