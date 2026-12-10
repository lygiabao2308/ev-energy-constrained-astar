# Lập lộ trình tối ưu cho xe điện có giới hạn năng lượng (Đề 40 - Nâng cao)

Dự án thuộc môn **Trí tuệ nhân tạo**, triển khai thuật toán **tìm kiếm có ràng buộc tài nguyên (A* mở rộng)** để tìm lộ trình di chuyển qua các trạm sạc cho xe điện (EV) nhằm **tối ưu tổng thời gian**, đồng thời **so sánh trực tiếp với thuật toán A* thông thường** (không xét ràng buộc năng lượng) trên bản đồ và hệ thống trạm sạc tự sinh theo **MSSV**.

---

## Cấu trúc thư mục dự án

```text
ev-energy-constrained-astar/              # Thư mục gốc của dự án
├── README.md                             # Tài liệu tổng quan, kịch bản, cách chạy, đầu ra & phân công
├── requirements.txt                      # Danh sách thư viện Python cần cài đặt
├── .gitignore                            # Loại trừ file tạm, cache, môi trường ảo (.venv/)
├── config/                               # Cấu hình thí nghiệm và ghi log
│   ├── experiments.json                  # Cấu hình MSSV, các mức giới hạn năng lượng (>= 3 mức) & thông số xe
│   └── logging_config.json               # Cấu hình định dạng và mức log mô phỏng
├── src/                                  # Mã nguồn chính của hệ thống
│   ├── __init__.py                       # Khai báo package src
│   ├── models.py                         # Cấu trúc dữ liệu (VehicleSpec, ChargingEvent, RouteResult)
│   ├── map_generator.py                  # Tự sinh bản đồ & trạm sạc cố định theo MSSV (không dùng dataset ngoài)
│   ├── heuristics.py                     # Hàm heuristic ước lượng thời gian còn lại tới đích
│   ├── astar_standard.py                 # Thuật toán A* thông thường (không xét ràng buộc năng lượng)
│   ├── astar_energy.py                   # Thuật toán A* mở rộng có ràng buộc năng lượng & sạc tại trạm
│   ├── simulator.py                      # Chạy 1 kịch bản và in đối chứng A* thường vs A* mở rộng
│   ├── benchmark.py                      # Chạy thực nghiệm >= 3 mức năng lượng, xuất CSV/JSON
│   └── visualizer.py                     # Vẽ sơ đồ lộ trình trên bản đồ và biểu đồ so sánh
├── tests/                                # Kiểm thử tự động (unit test)
│   ├── __init__.py                       # Khai báo package tests
│   ├── test_map_generator.py             # Kiểm thử tính tái lập bản đồ & trạm sạc theo MSSV
│   ├── test_astar_standard.py            # Kiểm thử A* thông thường & phát hiện lộ trình hết pin
│   └── test_astar_energy.py              # Kiểm thử A* mở rộng (sạc tại trạm & trường hợp không khả thi)
├── outputs/                              # Kết quả đầu ra sinh tự động khi chạy
│   ├── charts/                           # Biểu đồ so sánh & sơ đồ lộ trình
│   ├── reports/                          # Bảng số liệu tổng hợp (CSV, JSON)
│   └── logs/                             # Nhật ký quá trình chạy mô phỏng/benchmark
└── docs/                                 # Tài liệu học thuật và làm việc nhóm
    ├── bao_cao_nhom.md                   # Báo cáo tổng hợp đề tài
    ├── phan_cong_nhiem_vu.md             # Bảng phân công & tiến độ 5 thành viên
    └── slide_outline.md                  # Dàn ý slide thuyết trình

Chi tiết các Kịch bản
Toàn bộ thực nghiệm được thiết kế xoay quanh tối thiểu 3 mức giới hạn năng lượng khác nhau kết hợp đối chứng giữa A thông thường* và A mở rộng có ràng buộc năng lượng*:

Kịch bản 1 — Giới hạn năng lượng thấp (Pin yếu / Dung lượng hạn chế):

Mức năng lượng khả dụng ban đầu/giới hạn pin ở mức thấp so với tổng quãng đường đến đích.

A thông thường:* Có thể chọn đường ngắn/nhanh nhất về lý thuyết nhưng bỏ qua mức tiêu hao năng lượng trên các cạnh, dẫn đến lộ trình không khả thi trên thực tế (hết năng lượng giữa chừng).

A mở rộng:* Chủ động định tuyến qua các trạm sạc trung gian, chấp nhận cộng thêm thời gian sạc để đảm bảo xe đi an toàn tới đích với tổng thời gian hợp lệ nhỏ nhất.

Kịch bản 2 — Giới hạn năng lượng trung bình (Cần cân nhắc điểm sạc):

Xe đủ năng lượng cho một phần lộ trình nhưng cần đánh đổi giữa việc đi vòng qua trạm sạc nhanh hay đi cung đường khác có mức tiêu thụ thấp hơn.

A thông thường vs A mở rộng: Minh chứng sự khác biệt trong lựa chọn nhánh đường, số lượng nút mở rộng và tổng thời gian hoàn thành hành trình.

Kịch bản 3 — Giới hạn năng lượng cao (Pin dồi dào / Ít hoặc không cần sạc):

Mức năng lượng đủ lớn để xe có thể đi thẳng hoặc chỉ cần sạc rất ít tới đích.

A thông thường vs A mở rộng: Kiểm chứng trường hợp biên khi ràng buộc năng lượng ít gây cản trở; đối chiếu mức độ tương đồng hoặc khác biệt về lộ trình và chi phí tìm kiếm.

Kịch bản mở rộng (Kiểm thử biên & đối chứng):

Trường hợp không tồn tại đường đi khả thi do giới hạn năng lượng quá thấp hoặc khoảng cách giữa các trạm sạc vượt quá tầm hoạt động tối đa.

Trường hợp thay đổi vị trí điểm xuất phát/điểm đích hoặc thay đổi MSSV để kiểm tra tính ổn định và khả năng tái lập của hệ thống.

Hướng dẫn Chạy Mô phỏng
1. Chuẩn bị môi trường
git clone [https://github.com/lygiabao2308/ev-energy-constrained-astar.git](https://github.com/lygiabao2308/ev-energy-constrained-astar.git)
cd ev-energy-constrained-astar

# Tạo và kích hoạt môi trường ảo (khuyến nghị Python >= 3.10)
python -m venv .venv
# Trên Windows:
.venv\Scripts\activate
# Trên Linux/macOS:
source .venv/bin/activate

# Cài đặt thư viện
pip install -r requirements.txt

2. Cấu hình MSSV và tham số thí nghiệm
Mở file config/experiments.json và cập nhật mssv cùng các mức giới hạn năng lượng (tối thiểu 3 mức):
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

3. Chạy mô phỏng & đánh giá
# Chạy 1 kịch bản đơn lẻ để kiểm tra nhanh
python -m src.simulator --scenario low_energy

# Chạy toàn bộ benchmark (>= 3 mức năng lượng) và xuất báo cáo/biểu đồ
python -m src.benchmark --config config/experiments.json

# Vẽ biểu đồ và sơ đồ lộ trình vào outputs/charts/
python -m src.visualizer

# Chạy bộ kiểm thử tự động
pytest -v

Cấu hình Đầu ra
Sau khi chạy src.benchmark hoặc src.simulator (và src.visualizer), kết quả được lưu tự động vào thư mục outputs/:

outputs/reports/summary_results.csv & .json:

Thông tin kịch bản (scenario, mssv, mức giới hạn năng lượng).

So sánh giữa A* thông thường và A* mở rộng:

Trạng thái lộ trình (feasible / infeasible_out_of_energy).

Tổng thời gian hành trình (di chuyển + thời gian sạc).

Tổng năng lượng tiêu thụ & số lần sạc tại trạm.

Số lượng nút/trạng thái đã mở rộng (expanded_nodes) và thời gian thực thi thuật toán (runtime_ms).

outputs/charts/:

Sơ đồ đồ thị, các nút giao thông, vị trí trạm sạc và lộ trình được chọn (route_<scenario>.png).

Biểu đồ cột so sánh tổng thời gian (compare_total_time.png) và số nút mở rộng (compare_expanded_nodes.png) giữa A* thường và A* mở rộng qua các mức năng lượng.

outputs/logs/:

Nhật ký chi tiết từng bước mở rộng trạng thái, lý do loại bỏ nhánh (cạn năng lượng hoặc bị chi phối bởi trạng thái tốt hơn) phục vụ debug và giải trình thuật toán.

Bộ dữ liệu
Không sử dụng dataset ngoài: Toàn bộ bản đồ giao thông, trọng số thời gian di chuyển, mức tiêu hao năng lượng trên từng cung đường và vị trí các trạm sạc được tự sinh tự động theo MSSV thông qua src/map_generator.py.

Cơ chế tái lập (Reproducibility): Chuỗi MSSV được chuyển đổi thành giá trị seed cho bộ sinh số giả ngẫu nhiên, đảm bảo mỗi lần chạy với cùng một MSSV sẽ tạo ra đúng một bản đồ và hệ thống trạm sạc thống nhất để dễ kiểm chứng và chấm điểm.

Thành phần dữ liệu sinh ra gồm:

Tập đỉnh (các nút giao thông, tọa độ 2D phục vụ tính heuristic và vẽ bản đồ).

Tập cạnh với thuộc tính distance, travel_time và energy_cost.

Tập nút trạm sạc (charging_stations) kèm thông số tốc độ sạc (charge_rate_per_min).

Ghi chú
Tính hợp lệ của lộ trình: A* thông thường chỉ tối ưu thời gian bỏ qua ràng buộc năng lượng nên kết quả của nó cần được kiểm tra lại xem xe có đủ năng lượng đi hết tuyến không; sự chênh lệch này chính là luận điểm cốt lõi để chứng minh sự cần thiết của A* mở rộng.

Quản lý trạng thái trong A mở rộng:* Trạng thái tìm kiếm cần bao gồm cả đỉnh hiện tại và lượng năng lượng còn lại (cùng quy tắc dominance/cắt tỉa hợp lý) để tránh bỏ sót lộ trình tối ưu khi cần ghé trạm sạc.

Tôn trọng cấu trúc repo: Không commit file môi trường ảo (.venv/), file tạm hoặc dữ liệu rác lên GitHub; cập nhật outputs/ sau mỗi lần chỉnh sửa thuật toán để số liệu báo cáo khớp với code mới nhất.
Nhiệm vụ của 5 thành viên
Thành viên 1 (Mô hình & Dữ liệu MSSV): Thiết kế cấu trúc dữ liệu (VehicleSpec, ChargingEvent, RouteResult), bộ sinh bản đồ & trạm sạc cố định theo MSSV và file cấu hình thí nghiệm (src/models.py, src/map_generator.py, config/experiments.json).

Thành viên 2 (A cơ bản & Heuristic):* Cài đặt hàm heuristic ước lượng thời gian và thuật toán A* thông thường bỏ qua ràng buộc năng lượng (src/heuristics.py, src/astar_standard.py).

Thành viên 3 (A mở rộng có ràng buộc):* Cài đặt tìm kiếm có ràng buộc tài nguyên, quản lý mức năng lượng, sạc pin tại trạm, tối ưu tổng thời gian và điều phối chạy kịch bản (src/astar_energy.py, src/simulator.py).

Thành viên 4 (Thực nghiệm & Trực quan hóa): Chạy benchmark tối thiểu 3 mức giới hạn năng lượng, tổng hợp bảng số liệu, vẽ bản đồ lộ trình và biểu đồ so sánh (src/benchmark.py, src/visualizer.py, outputs/).

Thành viên 5 (Kiểm thử & Báo cáo): Viết unit test cho các kịch bản và ca biên, hoàn thiện báo cáo nhóm, slide thuyết trình và rà soát tài liệu (tests/*, docs/bao_cao_nhom.md, docs/phan_cong_nhiem_vu.md, docs/slide_outline.md, README.md).
'@ | Set-Content -Path "README.md" -Encoding UTF8