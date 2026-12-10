Markdown# Lập lộ trình tối ưu cho xe điện có giới hạn năng lượng (Đề 40 - Nâng cao)

Dự án môn **Trí tuệ nhân tạo**, triển khai thuật toán **tìm kiếm có ràng buộc tài nguyên (A* mở rộng)** để tìm lộ trình di chuyển qua các trạm sạc cho xe điện (EV) nhằm **tối ưu tổng thời gian**, đồng thời **so sánh trực tiếp với thuật toán A* thông thường** (không xét ràng buộc năng lượng) trên bản đồ và hệ thống trạm sạc tự sinh theo **MSSV**.

---

## Cấu trúc thư mục dự án

```text
ev-energy-constrained-astar/              # Thư mục gốc của dự án
├── README.md                             # Tài liệu tổng quan, kịch bản, cách chạy, cấu hình đầu ra & phân công
├── requirements.txt                      # Danh sách thư viện Python cần cài đặt (matplotlib, pytest,...)
├── .gitignore                            # Loại trừ file tạm, cache, môi trường ảo (.venv/) khi đẩy GitHub
├── config/                               # Thư mục chứa cấu hình thí nghiệm và ghi log
│   ├── experiments.json                  # Cấu hình MSSV seed, các mức giới hạn năng lượng (>= 3 mức) & thông số xe
│   └── logging_config.json               # Cấu hình định dạng và mức ghi log khi chạy mô phỏng
├── src/                                  # Thư mục mã nguồn chính của hệ thống
│   ├── __init__.py                       # Khai báo package Python cho thư mục src
│   ├── models.py                         # Định nghĩa cấu trúc dữ liệu (VehicleSpec, ChargingEvent, RouteResult)
│   ├── map_generator.py                  # Tự sinh đồ thị đường đi & trạm sạc cố định theo MSSV (không dùng dataset ngoài)
│   ├── heuristics.py                     # Hàm heuristic ước lượng thời gian di chuyển còn lại tới đích
│   ├── astar_standard.py                 # Thuật toán A* thông thường (tối ưu thời gian, bỏ qua ràng buộc năng lượng)
│   ├── astar_energy.py                   # Thuật toán A* mở rộng có ràng buộc năng lượng & sạc pin tại trạm
│   ├── simulator.py                      # Chạy mô phỏng 1 kịch bản và in đối chứng A* thường vs A* mở rộng
│   ├── benchmark.py                      # Chạy thực nghiệm qua >= 3 mức năng lượng, xuất bảng tổng hợp CSV/JSON
│   └── visualizer.py                     # Vẽ sơ đồ lộ trình trên bản đồ và biểu đồ so sánh kết quả
├── tests/                                # Thư mục kiểm thử tự động (unit test)
│   ├── __init__.py                       # Khai báo package Python cho thư mục tests
│   ├── test_map_generator.py             # Kiểm thử tính tái lập bản đồ và trạm sạc theo MSSV
│   ├── test_astar_standard.py            # Kiểm thử A* thông thường và phát hiện lộ trình hết pin
│   └── test_astar_energy.py              # Kiểm thử A* mở rộng (sạc tại trạm & trường hợp không khả thi)
├── outputs/                              # Thư mục lưu kết quả đầu ra sinh tự động khi chạy
│   ├── charts/                           # Lưu ảnh biểu đồ so sánh thời gian, số nút mở rộng & sơ đồ lộ trình
│   ├── reports/                          # Lưu bảng số liệu tổng hợp (summary_results.csv, summary_results.json)
│   └── logs/                             # Lưu file nhật ký quá trình chạy mô phỏng/benchmark
└── docs/                                 # Thư mục tài liệu học thuật và làm việc nhóm
    ├── bao_cao_nhom.md                   # Báo cáo tổng hợp (mô hình hóa, thuật toán, phân tích kết quả)
    ├── phan_cong_nhiem_vu.md             # Bảng phân chia công việc và theo dõi tiến độ 5 thành viên
    └── slide_outline.md                  # Dàn ý slide thuyết trình bảo vệ đề tài
Chi tiết các Kịch bảnHệ thống chạy đối chứng A thông thường* và A mở rộng có ràng buộc năng lượng* trên tối thiểu 3 mức giới hạn năng lượng khác nhau (cấu hình trong config/experiments.json):   Kịch bản 1 — Giới hạn năng lượng thấp (low_energy):Năng lượng ban đầu/giới hạn pin ở mức thấp, không đủ đi thẳng quãng đường dài nếu không nạp thêm.A thông thường:* Có thể chọn nhánh đi nhanh về thời gian di chuyển nhưng bỏ qua tiêu hao năng lượng, dẫn đến lộ trình không khả thi (is_energy_feasible = False do hết năng lượng giữa đường).   A mở rộng:* Định tuyến qua trạm sạc trung gian, tính thêm thời gian sạc để tìm lộ trình hợp lệ có tổng thời gian nhỏ nhất.   Kịch bản 2 — Giới hạn năng lượng trung bình (medium_energy):Xe đủ pin cho một đoạn đường nhưng cần cân nhắc giữa việc ghé trạm sạc hay đi qua các nút/cạnh tiêu thụ ít năng lượng hơn.Làm rõ sự khác biệt về lộ trình, số lượng nút mở rộng (expanded_nodes) và tổng thời gian giữa hai thuật toán.   Kịch bản 3 — Giới hạn năng lượng cao (high_energy):Dung lượng pin dồi dào, xe có thể đi thẳng tới đích hoặc chỉ cần sạc rất ít.Đối chứng trường hợp biên khi ràng buộc năng lượng ít cản trở hơn, đồng thời đánh giá chi phí duyệt trạng thái của A* mở rộng.   Kịch bản kiểm thử biên:Trường hợp pin quá thấp không thể rời nút xuất phát hoặc không chạm tới trạm sạc kế tiếp (found = False).Đổi giá trị mssv để kiểm chứng bản đồ và danh sách trạm sạc thay đổi nhưng luôn giữ nguyên khi chạy lại với cùng một mssv.   Hướng dẫn Chạy Mô phỏng1. Cài đặt môi trườngPowerShellgit clone [https://github.com/lygiabao2308/ev-energy-constrained-astar.git](https://github.com/lygiabao2308/ev-energy-constrained-astar.git)
cd ev-energy-constrained-astar

python -m venv .venv
.venv\Scripts\activate

pip install -r requirements.txt
2. Chỉnh cấu hình MSSV & các mức giới hạn năng lượngCập nhật mssv và danh sách energy_limits (đảm bảo tối thiểu 3 mức) trong config/experiments.json trước khi chạy.   3. Chạy mô phỏng, benchmark, biểu đồ và kiểm thửPowerShell# Kiểm tra sinh bản đồ theo MSSV
python -m src.map_generator

# Chạy 1 kịch bản cụ thể
python -m src.simulator --scenario low_energy

# Chạy toàn bộ >= 3 mức giới hạn năng lượng và xuất báo cáo CSV/JSON
python -m src.benchmark

# Vẽ biểu đồ và sơ đồ lộ trình vào outputs/charts/
python -m src.visualizer

# Chạy bộ unit test
pytest -v
Cấu hình Đầu raKhi chạy src.benchmark và src.visualizer, kết quả được xuất vào thư mục outputs/:outputs/reports/summary_results.csv & summary_results.json: Lưu chi tiết theo từng kịch bản và từng thuật toán gồm mssv, seed, scenario, max_energy, initial_energy, found, is_energy_feasible, total_time, travel_time, charging_time, energy_consumed, remaining_energy, num_charges, expanded_nodes, runtime_ms, path và failure_reason.outputs/charts/:route_<scenario>.png: Sơ đồ các nút giao thông, trạm sạc, điểm xuất phát/đích và đường đi của 2 thuật toán.compare_total_time.png: Biểu đồ cột so sánh tổng thời gian giữa A* thông thường và A* mở rộng theo từng mức năng lượng.compare_expanded_nodes.png: Biểu đồ cột so sánh số nút/trạng thái đã mở rộng.outputs/logs/: Chứa file log quá trình chạy mô phỏng/benchmark theo cấu hình tại config/logging_config.json.Bộ dữ liệuTự sinh theo MSSV — không dùng dataset ngoài: src/map_generator.py băm chuỗi mssv thành seed cố định để sinh tọa độ nút, các cạnh kèm travel_time và energy_cost, cũng như vị trí và tốc độ sạc của các trạm sạc.Tính tái lập cao: Cùng một mssv luôn cho ra cùng một bản đồ và danh sách trạm sạc trên các lần chạy khác nhau, giúp giảng viên và nhóm dễ dàng kiểm chứng kết quả.Ghi chúKhi cập nhật config/experiments.json (đặc biệt là mssv hoặc energy_limits), hãy chạy lại python -m src.benchmark và python -m src.visualizer để đồng bộ số liệu và biểu đồ trong outputs/.Không đưa thư mục môi trường ảo (.venv/), __pycache__/ hay file tạm lên GitHub.Mỗi thành viên nên làm việc trên nhánh riêng rồi tạo Pull Request (PR) gộp vào main để hạn chế xung đột mã nguồn.Nhiệm vụ của 5 thành viênThành viênPhụ trách chínhFile / Thư mụcĐầu ra bàn giaoThành viên 1Thiết kế mô hình dữ liệu, sinh bản đồ & trạm sạc theo MSSV, cấu hình kịch bảnsrc/models.py, src/map_generator.py, config/experiments.jsonBộ sinh bản đồ ổn định theo MSSV & cấu hình $\ge 3$ mức năng lượng   Thành viên 2Cài đặt hàm heuristic và thuật toán A* thông thườngsrc/heuristics.py, src/astar_standard.pyA* chuẩn tối ưu thời gian di chuyển & kiểm tra tính khả thi pinThành viên 3Cài đặt A* mở rộng có ràng buộc năng lượng, sạc trạm và điều phối mô phỏngsrc/astar_energy.py, src/simulator.pyA* mở rộng tối ưu tổng thời gian (di chuyển + sạc) & chạy đơn kịch bản   Thành viên 4Chạy benchmark đa mức năng lượng, trực quan hóa sơ đồ & biểu đồ so sánhsrc/benchmark.py, src/visualizer.py, outputs/File CSV/JSON tổng hợp & bộ biểu đồ minh chứng sự khác biệt[cite: 1]Thành viên 5Viết unit test, hoàn thiện báo cáo nhóm, slide thuyết trình và rà soát tổng thểtests/*, docs/bao_cao_nhom.md, docs/phan_cong_nhiem_vu.md, docs/slide_outline.md, README.mdUnit test pass đầy đủ, báo cáo & slide hoàn chỉnh