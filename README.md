# ⚡ Lập lộ trình tối ưu cho xe điện có giới hạn năng lượng
### Đề 40 – Nâng cao | Dự án môn Trí tuệ nhân tạo

> **Mục tiêu:** Xây dựng thuật toán tìm kiếm có ràng buộc tài nguyên (A* mở rộng) để tìm lộ trình di chuyển qua các trạm sạc cho xe điện (EV), tối ưu **tổng thời gian di chuyển và sạc**. Kết quả được so sánh trực tiếp với thuật toán **A* thông thường** trên bản đồ và hệ thống trạm sạc tự sinh theo MSSV.

---

## 📌 Giới thiệu đề tài

Dự án mô phỏng bài toán tìm đường cho xe điện khi phương tiện bị giới hạn dung lượng pin. Khác với A* thông thường chỉ tối ưu thời gian di chuyển, A* mở rộng phải quản lý lượng năng lượng còn lại, xác định thời điểm cần sạc và tính cả thời gian sạc vào chi phí của lộ trình.

Hệ thống thực hiện đối chứng trên cùng một bản đồ với tối thiểu **3 mức năng lượng**:

- **Low energy:** Pin ban đầu thấp, thường cần ghé trạm sạc trung gian.
- **Medium energy:** Cân nhắc giữa đường đi ít tiêu hao năng lượng và việc ghé trạm sạc.
- **High energy:** Pin dồi dào, có thể không cần sạc nếu tuyến đường phù hợp.
- **Kiểm thử biên:** Kiểm tra trường hợp năng lượng quá thấp hoặc thay đổi MSSV; thuật toán mở rộng phải nhận biết khi không tồn tại lộ trình khả thi.

## 🎯 Mục tiêu thực hiện

1. Tự sinh bản đồ giao thông và các trạm sạc dựa trên MSSV.
2. Cài đặt A* thông thường để tìm đường theo thời gian di chuyển.
3. Cài đặt A* mở rộng, quản lý năng lượng và hỗ trợ sạc tại trạm.
4. Tối ưu tổng thời gian, bao gồm thời gian di chuyển và thời gian sạc.
5. So sánh kết quả hai thuật toán qua các mức năng lượng khác nhau.
6. Xuất bảng kết quả, nhật ký, sơ đồ lộ trình và biểu đồ đối chứng.
7. Kiểm thử tính tái lập của bản đồ, tính khả thi năng lượng và các trường hợp không tìm được đường đi.

---

## 📁 Cấu trúc thư mục dự án

```text
ev-energy-constrained-astar/
│
├── README.md
├── requirements.txt
├── .gitignore
│
├── config/
│   ├── experiments.json          # MSSV, các mức năng lượng và thông số xe
│   └── logging_config.json       # Cấu hình ghi log
│
├── src/
│   ├── __init__.py
│   ├── models.py                 # VehicleSpec, ChargingEvent, RouteResult
│   ├── map_generator.py          # Sinh bản đồ và trạm sạc theo MSSV
│   ├── heuristics.py             # Hàm heuristic ước lượng thời gian còn lại
│   ├── astar_standard.py         # A* thông thường, không xét pin
│   ├── astar_energy.py           # A* mở rộng có ràng buộc năng lượng
│   ├── simulator.py              # Mô phỏng và đối chiếu hai thuật toán
│   ├── benchmark.py              # Benchmark nhiều mức năng lượng
│   └── visualizer.py             # Vẽ lộ trình và biểu đồ so sánh
│
├── tests/
│   ├── __init__.py
│   ├── test_map_generator.py     # Kiểm thử tính tái lập theo MSSV
│   ├── test_astar_standard.py    # Kiểm thử A* thông thường
│   └── test_astar_energy.py      # Kiểm thử A* mở rộng và trường hợp biên
│
├── outputs/
│   ├── charts/                   # Biểu đồ và sơ đồ lộ trình
│   ├── reports/                  # Kết quả CSV/JSON
│   └── logs/                     # Nhật ký chạy chương trình
│
└── docs/
    ├── bao_cao_nhom.md           # Báo cáo tổng hợp đề tài
    ├── phan_cong_nhiem_vu.md     # Phân công và tiến độ 5 thành viên
    └── slide_outline.md          # Dàn ý slide thuyết trình
```

---

## 🧠 Nguyên lý hoạt động

### 1. A* thông thường

A* thông thường tìm lộ trình dựa trên chi phí thời gian di chuyển và hàm heuristic ước lượng thời gian còn lại đến đích. Thuật toán **không quản lý lượng pin trong quá trình tìm kiếm**.

Vì vậy, đường đi được tìm thấy có thể nhanh về mặt lý thuyết nhưng không khả thi đối với xe điện nếu tổng năng lượng tiêu thụ vượt quá năng lượng hiện có.

### 2. A* mở rộng có ràng buộc năng lượng

A* mở rộng bổ sung thông tin năng lượng còn lại vào trạng thái tìm kiếm. Khi di chuyển qua một cạnh, hệ thống cập nhật năng lượng tiêu thụ. Khi đến trạm sạc, thuật toán có thể xem xét việc sạc và cộng thời gian sạc vào tổng chi phí.

Các nội dung chính:

- Quản lý trạng thái tìm kiếm kèm lượng năng lượng còn lại.
- Kiểm tra năng lượng trước khi thực hiện một bước di chuyển.
- Cho phép sạc tại các trạm sạc được sinh trên bản đồ.
- Tính tổng chi phí gồm **thời gian di chuyển + thời gian sạc**.
- Áp dụng cắt tỉa trạng thái bị chi phối nhằm hạn chế việc mở rộng những trạng thái kém hiệu quả.
- Trả về `found = False` nếu không tìm thấy lộ trình thỏa mãn giới hạn năng lượng.

### 3. Quy trình tổng quát

```text
Đọc cấu hình MSSV và thông số xe
              │
              ▼
Sinh bản đồ, cạnh đường và trạm sạc
              │
              ▼
Chạy A* thông thường ───────┐
              │             │
              ▼             │
Chạy A* mở rộng              │
(có quản lý năng lượng)      │
              │             │
              ▼             │
Tổng hợp kết quả hai thuật toán
              │
              ▼
Đánh giá thời gian, năng lượng,
số lần sạc và số nút mở rộng
              │
              ▼
Xuất CSV/JSON, log và biểu đồ
```

---

## 🚦 Chi tiết các kịch bản mô phỏng

Hệ thống chạy đối chứng A* thông thường và A* mở rộng trên các mức năng lượng khác nhau. Các mức dưới đây được cấu hình trong `config/experiments.json`.

| Kịch bản | Mức năng lượng | Hành vi A* thông thường | Hành vi A* mở rộng |
|---|---|---|---|
| **1. Thấp (`low_energy`)** | Dung lượng pin ban đầu thấp | Có thể chọn đường nhanh về lý thuyết nhưng bỏ qua tiêu hao pin, dẫn đến hết pin giữa chừng. | Tìm lộ trình hợp lệ qua trạm sạc trung gian và tính thêm thời gian sạc. |
| **2. Trung bình (`medium_energy`)** | Đủ đi một phần tuyến | Ưu tiên thời gian di chuyển thuần túy, không xét điểm sạc. | Cân nhắc giữa ghé trạm sạc và chọn cung đường ít tiêu hao năng lượng. |
| **3. Cao (`high_energy`)** | Dung lượng pin dồi dào | Có thể đi thẳng nếu đường nhanh nhất phù hợp. | Kiểm chứng trường hợp ít hoặc không cần sạc; so sánh lộ trình và số nút mở rộng. |
| **4. Kiểm thử biên** | Pin quá thấp hoặc thay đổi MSSV | Không đánh giá giới hạn tài nguyên trong quá trình tìm kiếm. | Kiểm tra trường hợp không có đường đi khả thi (`found = False`) và tính tái lập bản đồ theo MSSV. |

> **Lưu ý:** Cần đối chiếu mức năng lượng tiêu thụ của lộ trình A* thông thường để chỉ rõ liệu tuyến đường đó có khả thi đối với xe điện hay không.

---

## ⚙️ Cài đặt và chạy chương trình

### 1. Chuẩn bị môi trường

Mở PowerShell hoặc Terminal và thực hiện:

```powershell
git clone https://github.com/lygiabao2308/ev-energy-constrained-astar.git
cd ev-energy-constrained-astar

python -m venv .venv
.venv\Scripts\activate

pip install -r requirements.txt
```

### 2. Cấu hình MSSV và mức năng lượng

Mở file `config/experiments.json`, cập nhật MSSV và danh sách `energy_limits`.

Ví dụ cấu hình:

```json
{
  "mssv": "2451000001",
  "start_node": 0,
  "goal_node": 24,
  "energy_limits": [
    {
      "name": "low_energy",
      "max_energy": 35.0,
      "initial_energy": 30.0
    },
    {
      "name": "medium_energy",
      "max_energy": 60.0,
      "initial_energy": 55.0
    },
    {
      "name": "high_energy",
      "max_energy": 100.0,
      "initial_energy": 95.0
    }
  ],
  "charging_rate_per_min": 2.5
}
```

**Ý nghĩa các tham số:**

| Tham số | Ý nghĩa |
|---|---|
| `mssv` | MSSV dùng làm seed để sinh bản đồ và trạm sạc cố định. |
| `start_node` | Nút xuất phát. |
| `goal_node` | Nút đích. |
| `energy_limits` | Danh sách các kịch bản giới hạn năng lượng. |
| `name` | Tên kịch bản năng lượng. |
| `max_energy` | Dung lượng năng lượng tối đa của xe. |
| `initial_energy` | Năng lượng ban đầu của xe. |
| `charging_rate_per_min` | Lượng năng lượng được nạp trong mỗi phút. |

> Nên giữ tối thiểu 3 mức năng lượng để đáp ứng yêu cầu thực nghiệm và so sánh.

### 3. Chạy mô phỏng một kịch bản

```powershell
python -m src.simulator --scenario low_energy
```

Có thể thay `low_energy` bằng `medium_energy` hoặc `high_energy` để chạy kịch bản tương ứng.

### 4. Chạy benchmark toàn bộ mức năng lượng

```powershell
python -m src.benchmark --config config/experiments.json
```

### 5. Vẽ biểu đồ và sơ đồ lộ trình

```powershell
python -m src.visualizer
```

### 6. Chạy kiểm thử

```powershell
pytest -v
```

---

## 📊 Kết quả đầu ra

Sau khi chạy mô phỏng, benchmark và visualizer, dữ liệu được lưu trong thư mục `outputs/`.

| Loại kết quả | Đường dẫn | Nội dung |
|---|---|---|
| **Bảng tổng hợp** | `outputs/reports/summary_results.csv` | Kết quả thực nghiệm dạng CSV. |
| **Bảng tổng hợp** | `outputs/reports/summary_results.json` | Kết quả thực nghiệm dạng JSON. |
| **Sơ đồ lộ trình** | `outputs/charts/route_<scenario>.png` | Bản đồ nút giao, trạm sạc, điểm đầu/cuối và lộ trình của hai thuật toán. |
| **Biểu đồ thời gian** | `outputs/charts/compare_total_time.png` | So sánh tổng thời gian qua các mức năng lượng. |
| **Biểu đồ nút mở rộng** | `outputs/charts/compare_expanded_nodes.png` | So sánh số nút mở rộng của hai thuật toán. |
| **Nhật ký** | `outputs/logs/` | Log chi tiết quá trình mô phỏng và đánh giá. |

### Các chỉ số được thống kê

| Chỉ số | Ý nghĩa |
|---|---|
| `scenario` | Tên kịch bản thử nghiệm. |
| `mssv` | MSSV dùng để sinh bản đồ. |
| `found` | Có tìm thấy lộ trình hay không. |
| `is_energy_feasible` | Lộ trình có đáp ứng điều kiện năng lượng hay không. |
| `total_time` | Tổng thời gian của lộ trình. |
| `travel_time` | Thời gian di chuyển. |
| `charging_time` | Thời gian sạc. |
| `energy_consumed` | Tổng năng lượng tiêu thụ. |
| `remaining_energy` | Năng lượng còn lại. |
| `num_charges` | Số lần sạc. |
| `expanded_nodes` | Số nút được mở rộng. |
| `runtime_ms` | Thời gian thực thi thuật toán (ms). |
| `path` | Danh sách nút trên lộ trình. |

---

## 🗺️ Bộ dữ liệu và tính tái lập

Dự án **không sử dụng dataset bên ngoài**. Bản đồ và trạm sạc được tự sinh bởi `src/map_generator.py`, sử dụng MSSV làm seed cố định.

Dữ liệu được sinh gồm:

- Tọa độ các nút trên bản đồ.
- Các cạnh kết nối giữa những nút, kèm thông tin `distance`, `travel_time` và `energy_cost`.
- Các trạm sạc cùng thông số `charge_rate_per_min`.

**Tính tái lập:** Khi sử dụng cùng một MSSV và cùng cấu hình, chương trình tạo ra cùng một bản đồ và hệ thống trạm sạc. Điều này giúp việc chạy lại, kiểm tra và đối chiếu kết quả được nhất quán.

---

## 🧪 Kiểm thử và đánh giá

Các bài kiểm thử được tổ chức trong thư mục `tests/`:

| Tệp kiểm thử | Nội dung |
|---|---|
| `test_map_generator.py` | Kiểm tra tính tái lập của bản đồ và trạm sạc theo MSSV. |
| `test_astar_standard.py` | Kiểm tra A* thông thường và khả năng phát hiện lộ trình không đáp ứng năng lượng. |
| `test_astar_energy.py` | Kiểm tra A* mở rộng, việc sạc tại trạm và trường hợp không có lộ trình khả thi. |

Khi đánh giá kết quả, cần chú ý:

1. Hai thuật toán phải được so sánh trên cùng bản đồ và cùng điểm đầu/cuối.
2. A* thông thường chỉ tối ưu thời gian di chuyển, không tự bảo đảm xe còn đủ năng lượng.
3. A* mở rộng phải tính cả thời gian sạc vào tổng thời gian.
4. Cần xem xét `found`, `is_energy_feasible`, `energy_consumed` và `remaining_energy` để đánh giá tính khả thi.
5. So sánh `total_time`, `expanded_nodes` và `runtime_ms` giữa các mức năng lượng.

---

## 👥 Phân công nhiệm vụ nhóm

| Thành viên | Phụ trách chính | File / Thư mục | Đầu ra bàn giao |
|---|---|---|---|
| **Thành viên 1** | Mô hình dữ liệu, sinh bản đồ và trạm sạc theo MSSV, cấu hình thí nghiệm. | `src/models.py`, `src/map_generator.py`, `config/experiments.json` | Bộ sinh bản đồ ổn định theo MSSV và cấu hình tối thiểu 3 mức năng lượng. |
| **Thành viên 2** | Hàm heuristic và thuật toán A* thông thường. | `src/heuristics.py`, `src/astar_standard.py` | A* chuẩn tối ưu thời gian di chuyển và kiểm tra tính khả thi pin. |
| **Thành viên 3** | A* mở rộng có ràng buộc năng lượng, sạc tại trạm và điều phối mô phỏng. | `src/astar_energy.py`, `src/simulator.py` | A* mở rộng tối ưu tổng thời gian di chuyển + sạc và chạy được kịch bản đơn. |
| **Thành viên 4** | Benchmark đa mức năng lượng và trực quan hóa biểu đồ. | `src/benchmark.py`, `src/visualizer.py`, `outputs/` | File CSV/JSON tổng hợp và bộ biểu đồ minh chứng sự khác biệt. |
| **Thành viên 5** | Unit test, báo cáo nhóm, slide thuyết trình và rà soát tổng thể. | `tests/`, `docs/`, `README.md` | Unit test, báo cáo, slide và tài liệu hướng dẫn hoàn chỉnh. |

---

## 📌 Quy ước và lưu ý

- Không đưa thư mục `.venv/`, `__pycache__/` hoặc các file tạm lên GitHub.
- Cập nhật lại dữ liệu trong `outputs/` sau khi thay đổi cấu hình hoặc thuật toán.
- Dùng cùng MSSV và cấu hình khi cần tái hiện một kết quả thực nghiệm.
- Khi báo cáo kết quả A* thông thường, cần nêu rõ thuật toán không xét giới hạn năng lượng trong quá trình tìm kiếm.
- Không kết luận một lộ trình khả thi chỉ dựa trên việc thuật toán tìm thấy đường đi; cần kiểm tra thêm năng lượng tiêu thụ.
- Đối với A* mở rộng, cần kiểm tra cả thời gian di chuyển, thời gian sạc và năng lượng còn lại.

---

## 📚 Tài liệu trong dự án

| Tài liệu | Nội dung |
|---|---|
| `docs/bao_cao_nhom.md` | Báo cáo tổng hợp đề tài. |
| `docs/phan_cong_nhiem_vu.md` | Bảng phân công và tiến độ của 5 thành viên. |
| `docs/slide_outline.md` | Dàn ý slide thuyết trình. |

---

<div align="center">

**DỰ ÁN TRÍ TUỆ NHÂN TẠO – ĐỀ 40**

*Lập lộ trình tối ưu cho xe điện có giới hạn năng lượng*

</div>
