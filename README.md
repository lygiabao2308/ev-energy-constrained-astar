# Lập lộ trình tối ưu cho xe điện có giới hạn năng lượng (Đề 40 - Nâng cao)

Dự án thuộc môn **Trí tuệ nhân tạo**, triển khai thuật toán **tìm kiếm có ràng buộc tài nguyên (A* mở rộng)** để tìm lộ trình di chuyển qua các trạm sạc cho xe điện (EV) nhằm **tối ưu tổng thời gian**, đồng thời **so sánh trực tiếp với thuật toán A* thông thường** (không xét ràng buộc năng lượng) trên bản đồ và hệ thống trạm sạc tự sinh theo **MSSV**.

---

## Cấu trúc thư mục dự án

```text
ev-energy-constrained-astar/
├── README.md
├── requirements.txt
├── .gitignore
├── config/
│   ├── experiments.json
│   └── logging_config.json
├── src/
│   ├── __init__.py
│   ├── models.py
│   ├── map_generator.py
│   ├── heuristics.py
│   ├── astar_standard.py
│   ├── astar_energy.py
│   ├── simulator.py
│   ├── benchmark.py
│   └── visualizer.py
├── tests/
│   ├── __init__.py
│   ├── test_map_generator.py
│   ├── test_astar_standard.py
│   └── test_astar_energy.py
├── outputs/
│   ├── charts/
│   ├── reports/
│   └── logs/
└── docs/
    ├── bao_cao_nhom.md
    ├── phan_cong_nhiem_vu.md
    └── slide_outline.md
```

---

## Chi tiết các Kịch bản

Toàn bộ thực nghiệm được thiết kế xoay quanh **tối thiểu 3 mức giới hạn năng lượng khác nhau** kết hợp đối chứng giữa **A* thông thường** và **A* mở rộng có ràng buộc năng lượng**:

1. **Kịch bản 1 — Giới hạn năng lượng thấp (Pin yếu / Dung lượng hạn chế):**
   - Mức năng lượng khả dụng ban đầu/giới hạn pin ở mức thấp so với tổng quãng đường đến đích.
   - **A* thông thường:** Có thể chọn đường ngắn/nhanh nhất về lý thuyết nhưng bỏ qua mức tiêu hao năng lượng trên các cạnh, dẫn đến lộ trình **không khả thi trên thực tế** (hết năng lượng giữa chừng).
   - **A* mở rộng:** Chủ động định tuyến qua các **trạm sạc trung gian**, chấp nhận cộng thêm thời gian sạc để đảm bảo xe đi an toàn tới đích với tổng thời gian hợp lệ nhỏ nhất.

2. **Kịch bản 2 — Giới hạn năng lượng trung bình (Cần cân nhắc điểm sạc):**
   - Xe đủ năng lượng cho một phần lộ trình nhưng cần đánh đổi giữa việc đi vòng qua trạm sạc nhanh hay đi cung đường khác có mức tiêu thụ thấp hơn.
   - **A* thông thường vs A* mở rộng:** Minh chứng sự khác biệt trong lựa chọn nhánh đường, số lượng nút mở rộng và tổng thời gian hoàn thành hành trình.

3. **Kịch bản 3 — Giới hạn năng lượng cao (Pin dồi dào / Ít hoặc không cần sạc):**
   - Mức năng lượng đủ lớn để xe có thể đi thẳng hoặc chỉ cần sạc rất ít tới đích.
   - **A* thông thường vs A* mở rộng:** Kiểm chứng trường hợp biên khi ràng buộc năng lượng ít gây cản trở; đối chiếu mức độ tương đồng hoặc khác biệt về lộ trình và chi phí tìm kiếm.

4. **Kịch bản mở rộng (Kiểm thử biên & đối chứng):**
   - Trường hợp không tồn tại đường đi khả thi do giới hạn năng lượng quá thấp hoặc khoảng cách giữa các trạm sạc vượt quá tầm hoạt động tối đa.
   - Trường hợp thay đổi vị trí điểm xuất phát/điểm đích hoặc thay đổi `MSSV` để kiểm tra tính ổn định và khả năng tái lập của hệ thống.

---

## Hướng dẫn Chạy Mô phỏng

### 1. Chuẩn bị môi trường
```bash
git clone <URL_REPO_CUA_NHOM>
cd ev-energy-constrained-astar

# Tạo và kích hoạt môi trường ảo (khuyến nghị Python >= 3.10)
python -m venv .venv
# Trên Windows:
.venv\Scripts\activate
# Trên Linux/macOS:
source .venv/bin/activate

# Cài đặt thư viện
pip install -r requirements.txt
```

### 2. Cấu hình MSSV và tham số thí nghiệm
Mở file `config/experiments.json` và cập nhật `mssv` cùng các mức giới hạn năng lượng (tối thiểu 3 mức):
```json
{
  "mssv": "2451000001",
  "start_node": 0,
  "goal_node": 24,
  "energy_limits": [
    {"name": "low_energy", "max_energy": 35.0, "initial_energy": 30.0},
    {"name": "medium_energy", "max_energy": 60.0, "initial_energy": 55.0},
    {"name": "high_energy", "max_energy": 100.0, "initial_energy": 95.0}
  ],
  "charging_rate_per_min": 2.5
}
```

### 3. Chạy mô phỏng & đánh giá
```bash
# Chạy 1 kịch bản đơn lẻ để kiểm tra nhanh
python -m src.simulator --scenario low_energy

# Chạy toàn bộ benchmark (>= 3 mức năng lượng) và xuất báo cáo/biểu đồ
python -m src.benchmark --config config/experiments.json

# Chạy bộ kiểm thử tự động
pytest -v
```

---

## Cấu hình Đầu ra

Sau khi chạy `src.benchmark` hoặc `src.simulator`, kết quả được lưu tự động vào thư mục `outputs/`:

- **`outputs/reports/summary_results.csv` & `.json`:**
  - Thông tin kịch bản (`scenario`, `mssv`, mức giới hạn năng lượng).
  - So sánh giữa `A* thông thường` và `A* mở rộng`:
    - Trạng thái lộ trình (`feasible` / `infeasible_out_of_energy`).
    - Tổng thời gian hành trình (di chuyển + thời gian sạc).
    - Tổng năng lượng tiêu thụ & số lần sạc tại trạm.
    - Số lượng nút/trạng thái đã mở rộng (`expanded_nodes`) và thời gian thực thi thuật toán (`runtime_ms`).
- **`outputs/charts/`:**
  - Sơ đồ đồ thị, các nút giao thông, vị trí trạm sạc và lộ trình được chọn.
  - Biểu đồ cột so sánh tổng thời gian và số nút mở rộng giữa A* thường và A* mở rộng qua các mức năng lượng.
  - Biểu đồ diễn biến mức năng lượng theo từng chặng đường và điểm sạc.
- **`outputs/logs/`:**
  - Nhật ký chi tiết từng bước mở rộng trạng thái, lý do loại bỏ nhánh (cạn năng lượng hoặc bị chi phối bởi trạng thái tốt hơn) phục vụ debug và giải trình thuật toán.

---

## Bộ dữ liệu

- **Không sử dụng dataset ngoài:** Toàn bộ bản đồ giao thông, trọng số thời gian di chuyển, mức tiêu hao năng lượng trên từng cung đường và vị trí các trạm sạc được **tự sinh tự động theo MSSV** thông qua `src/map_generator.py`.
- **Cơ chế tái lập (Reproducibility):** Chuỗi `MSSV` được chuyển đổi thành giá trị `seed` cho bộ sinh số giả ngẫu nhiên (`random` / `numpy.random`), đảm bảo mỗi lần chạy với cùng một `MSSV` sẽ tạo ra đúng một bản đồ và hệ thống trạm sạc thống nhất để dễ kiểm chứng và chấm điểm.
- **Thành phần dữ liệu sinh ra gồm:**
  - Tập đỉnh (các nút giao thông, tọa độ 2D phục vụ tính heuristic và vẽ bản đồ).
  - Tập cạnh có hướng/vô hướng với thuộc tính `travel_time` và `energy_cost`.
  - Tập nút trạm sạc (`charging_stations`) kèm thông số tốc độ sạc (`charge_rate`).

---

## Ghi chú

- **Tính hợp lệ của lộ trình:** A* thông thường chỉ tối ưu thời gian bỏ qua ràng buộc năng lượng nên kết quả của nó cần được kiểm tra lại xem xe có đủ năng lượng đi hết tuyến không; sự chênh lệch này chính là luận điểm cốt lõi để chứng minh sự cần thiết của A* mở rộng.
- **Quản lý trạng thái trong A* mở rộng:** Trạng thái tìm kiếm cần bao gồm cả đỉnh hiện tại và lượng năng lượng còn lại (cùng quy tắc dominance/cắt tỉa hợp lý) để tránh bỏ sót lộ trình tối ưu khi cần ghé trạm sạc.
- **Tôn trọng cấu trúc repo:** Không commit file môi trường ảo (`.venv/`), file tạm hoặc dữ liệu rác lên GitHub; cập nhật `outputs/` sau mỗi lần chỉnh sửa thuật toán để số liệu báo cáo khớp với code mới nhất.

---

## Nhiệm vụ của 5 thành viên

| Thành viên | Vai trò chính | Công việc phụ trách | Sản phẩm bàn giao |
| :--- | :--- | :--- | :--- |
| **Thành viên 1** | Thiết kế mô hình & Sinh dữ liệu theo MSSV | Xây dựng cấu trúc dữ liệu (`Node`, `Edge`, `State`, `RouteResult`), bộ sinh bản đồ & trạm sạc cố định theo `MSSV`, cấu hình `config/experiments.json`. | `src/models.py`, `src/map_generator.py`, `config/experiments.json` |
| **Thành viên 2** | Thuật toán A* cơ bản & Heuristic | Cài đặt A* thông thường (không xét ràng buộc năng lượng), xây dựng và kiểm chứng các hàm heuristic ước lượng thời gian. | `src/astar_standard.py`, `src/heuristics.py` |
| **Thành viên 3** | Thuật toán A* mở rộng có ràng buộc | Cài đặt tìm kiếm có ràng buộc tài nguyên: quản lý mức năng lượng, logic sạc pin tại trạm, tối ưu tổng thời gian và xử lý trạng thái. | `src/astar_energy.py`, `src/simulator.py` |
| **Thành viên 4** | Thực nghiệm & Trực quan hóa kết quả | Chạy benchmark qua tối thiểu 3 mức giới hạn năng lượng, tổng hợp bảng số liệu so sánh, vẽ bản đồ lộ trình và biểu đồ đánh giá. | `src/benchmark.py`, `src/visualizer.py`, `outputs/` |
| **Thành viên 5** | Kiểm thử, Báo cáo & Thuyết trình | Viết unit test cho các kịch bản và trường hợp biên, hoàn thiện báo cáo nhóm, slide thuyết trình, kiểm tra tính đồng bộ tài liệu và code. | `tests/*`, `docs/bao_cao_nhom.md`, `docs/slide_outline.md`, `README.md` |