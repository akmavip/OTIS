# Bước 2 · Component Map

Mốc tại [checkpoint](README.md). Đường dẫn tương đối từ src/otis_culling/desktop, trừ app và photo_grid ở thư mục cha. Bản đồ trách nhiệm trình bày, chưa cấp quyền sửa. Cột chung là ứng viên tái sử dụng, không gộp logic sự kiện.

|ID|Thành phần và nơi quản lý|Dùng chung và biến thể|Ranh giới|
|---|---|---|---|
|C01|Header · otis_shell.make_header, brand|Nút, tooltip, icon chức năng, thông báo|Giữ logo và lệnh cửa sổ|
|C02|Sidebar · otis_shell.make_sidebar, make_sourcebar|Đường dẫn, nút, hàng lịch sử|Không đổi nguồn, RAW hoặc phiên|
|C03|Toolbar · otis_shell.make_toolbar, otis_actions|Nút, menu, phím, tooltip|Giữ enable và phạm vi lệnh|
|C04|Filter · GalleryFilterControls, review_filters|Chip, popup, icon với C05|Xem khác bỏ tích và COPY|
|C05|Gallery · photo_grid.PhotoGrid, PhotoCardDelegate|Card, list, caption, nút, focus|Hitbox, ID, lựa chọn, thumbnail|
|C06|Footer · otis_shell.make_gallery, live_lanes, progress_page|Thanh, số nguyên, nhãn|Phân biệt tiến độ ảnh và thư mục|
|C07|Queue · folder_queue_panel, folder_queue_controller|Thanh C06, hàng, danh sách, picker|Không đổi điều phối hoặc hủy|
|C08|Icon · otis_shell.icon, photo_grid, assets/icons|4 SVG kết quả, Lucide chức năng, logo riêng|Không đổi nghĩa theo màu|
|C09|Dialog · general_settings, storage_dialog, profile_editor, evidence_validation_dialog|Khung, field, switch_control, footer|Khóa, nháp, lưu và áp dụng riêng|
|C10|Toast · table_toast_dialog, background_tasks|Nhãn, hành động, trạng thái|Không lấy focus hoặc nuốt thông báo|
|C11|Overlay · detail_dialog, detail_overlay, large_review|Điều hướng, đóng, vùng ảnh|Giữ đích và trả focus|
|C12|Nhóm, so sánh, ghép · group_review, scene_review, merge_review|Workspace, thumbnail, nút|Không tự đổi đại diện hoặc giao dịch|
|C13|History · history_dialog, otis_actions|Hàng và menu với C02|Giữ phiên và dữ liệu đã lưu|
|C14|Lỗi, giao file · errors_page, transfer_dialog|Dialog, thông báo, progress|Giữ xác nhận và phục hồi|

Nền dùng chung dự kiến gồm font, màu, spacing, viền, focus, icon, tooltip, toast và dialog shell. Chỉ quyết định tái sử dụng sau khi rà caller ở bước 5. Không mang quyền EDIT từ kế hoạch cũ sang đây.
