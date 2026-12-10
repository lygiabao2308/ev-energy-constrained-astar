# Báo cáo đồ án môn trí tuệ nhân tạo
## Đề 40 (Nâng cao): Lập lộ trình tối ưu cho xe điện có giới hạn năng lượng

---

## 1. Tổng quan bài toán
Bài toán nghiên cứu tìm lộ trình di chuyển từ nút xuất phát (`start_node`) đến nút đích (`goal_node`) cho xe điện (EV) qua mạng lưới giao thông có các **trạm sạc**[cite: 1]. Mục tiêu chính là **tối ưu tổng thời gian** hoàn thành lộ trình (bao gồm thời gian di chuyển trên các cung đường và thời gian nạp năng lượng tại trạm sạc khi cần), đồng thời đảm bảo ràng buộc năng lượng tại mọi bước di chuyển[cite: 1].

Theo yêu cầu đề bài:
- Dữ liệu bản đồ và vị trí trạm sạc được **tự sinh theo MSSV** (không sử dụng dataset ngoài) để đảm bảo tính duy nhất và dễ tái lập[cite: 1].
- Thực hiện đối chứng trực tiếp với thuật toán **A* thông thường** (không xét ràng buộc năng lượng)[cite: 1].
- Thử nghiệm trên **tối thiểu 3 mức giới hạn năng lượng khác nhau**[cite: 1].

---

## 2. Mô hình hóa & thuật toán

### 2.1. Mô hình đồ thị và phương tiện
- Đồ thị $G = (V, E)$ gồm tập nút giao thông $V$ (trong đó có tập con các nút là trạm sạc) và tập cạnh $E$[cite: 1].
- Mỗi cạnh $(u, v) \in E$ có quãng đường $d_{uv}$, thời gian di chuyển $t_{uv}$ và mức tiêu hao năng lượng $c_{uv}$[cite: 1].
- Phương tiện được đặc trưng bởi dung lượng năng lượng tối đa $E_{\max}$, năng lượng hiện tại $e$ và tốc độ sạc $r_{\text{charge}}$ tại trạm sạc[cite: 1].

### 2.2. Thuật toán A* thông thường (`src/astar_standard.py`)
- Trạng thái tìm kiếm chỉ là đỉnh hiện tại $u$.
- Chi phí tích lũy $g(u)$ là tổng thời gian di chuyển từ điểm xuất phát đến $u$; hàm heuristic $h(u)$ ước lượng thời gian di chuyển theo khoảng cách Euclid tới đích.
- Sau khi tìm ra lộ trình ngắn nhất về thời gian di chuyển, hệ thống kiểm tra ngược lại mức tiêu hao năng lượng dọc tuyến để xác định lộ trình có thực sự khả thi hay không.

### 2.3. Thuật toán A* mở rộng có ràng buộc năng lượng (`src/astar_energy.py`)
- Mở rộng trạng thái tìm kiếm thành `(node_id, remaining_energy)` để phản ánh đúng ràng buộc tài nguyên năng lượng tại từng thời điểm.
- Tại các nút là trạm sạc, thuật toán xem xét các mức năng lượng mục tiêu sau khi sạc (kết hợp sạc đủ đi tiếp, các mốc phần trăm pin và sạc đầy $E_{\max}$), cộng thêm thời gian sạc tương ứng vào tổng chi phí thời gian $g$.
- Áp dụng kiểm tra điều kiện đủ năng lượng trước khi đi qua từng cạnh và cắt tỉa các trạng thái bị chi phối (nhiều năng lượng hơn hoặc bằng nhưng tổng thời gian lớn hơn).

---

## 3. Thiết kế thực nghiệm & bộ dữ liệu theo MSSV
- **Cơ chế sinh dữ liệu:** Chuỗi `MSSV` được băm qua SHA-256 (`src/map_generator.py`) để tạo `seed` cố định, sinh tọa độ các nút, các cạnh kèm thời gian/năng lượng tiêu hao và danh sách trạm sạc. Khi chạy lại với cùng `MSSV`, bản đồ và trạm sạc giữ nguyên hoàn toàn[cite: 1].
- **Các mức giới hạn năng lượng thử nghiệm (3 mức chính trong `config/experiments.json`):**
  1. `low_energy`: Mức năng lượng thấp, buộc xe phải định tuyến qua trạm sạc.
  2. `medium_energy`: Mức năng lượng trung bình, đánh đổi giữa sạc pin và lựa chọn cung đường.
  3. `high_energy`: Mức năng lượng cao, kiểm chứng khả năng đi thẳng hoặc ít phải sạc.

---

## 4. Kết quả thực nghiệm & phân tích so sánh
*(Cập nhật bảng số liệu trực tiếp từ `outputs/reports/summary_results.csv` và chèn ảnh từ `outputs/charts/` sau khi chạy `python -m src.benchmark` và `python -m src.visualizer`)*

- **So sánh A* thông thường vs A* mở rộng:**
  - Khi năng lượng hạn chế (`low_energy`), A* thông thường có thể bỏ qua ràng buộc pin dẫn đến lộ trình không khả thi trên thực tế, trong khi A* mở rộng tìm được lộ trình hợp lệ thông qua trạm sạc[cite: 1].
  - Khi năng lượng cao (`high_energy`), sự chênh lệch về lộ trình và nhu cầu sạc giảm bớt, tuy nhiên không gian trạng thái của A* mở rộng vẫn lớn hơn do mang thêm chiều thông tin năng lượng.

---

## 5. Phân công nhiệm vụ nhóm (5 thành viên)
- **Thành viên 1:** Thiết kế cấu trúc dữ liệu (`src/models.py`), bộ sinh bản đồ & trạm sạc theo MSSV (`src/map_generator.py`), cấu hình thí nghiệm (`config/experiments.json`).
- **Thành viên 2:** Cài đặt heuristic (`src/heuristics.py`) và thuật toán A* thông thường (`src/astar_standard.py`).
- **Thành viên 3:** Cài đặt thuật toán A* mở rộng có ràng buộc năng lượng (`src/astar_energy.py`) và điều phối kịch bản (`src/simulator.py`).
- **Thành viên 4:** Xây dựng bộ benchmark $\ge 3$ mức năng lượng (`src/benchmark.py`), trực quan hóa biểu đồ (`src/visualizer.py`) và tổng hợp số liệu `outputs/`.
- **Thành viên 5:** Viết unit test (`tests/`), hoàn thiện báo cáo (`docs/bao_cao_nhom.md`), slide thuyết trình và kiểm tra tổng thể trước khi nộp.