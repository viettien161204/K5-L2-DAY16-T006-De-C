# Day 16 · Đề C · Chọn mẫu đa dạng trong ngân sách gán nhãn

So sánh hai cách chọn cùng số ảnh. Đo mức đa dạng và xem mỗi cách còn giữ được bao nhiêu mẫu khó. Đây là bài làm theo nhóm.

## Nộp bài theo 4 bước

1. Sao chép cả thư mục mẫu của đề C. Giữ nguyên tên tệp và tiêu đề cột CSV.
2. Mở `submission.json`. Điền mã nhóm vào `group_id` và cấu hình thử nghiệm vào mục `protocol`. Giữ nguyên `schema` và `track`. Đổi `status` thành `completed` nếu đã hoàn thành, hoặc `partial` nếu nộp phần đã làm. Với bài chạy lỗi, ghi bước lỗi, log và hướng sửa trong báo cáo.
3. Điền `data_manifest.csv` và các bảng trong `evidence/` rồi lưu CSV dạng UTF-8. Hoàn thành phần **Khung báo cáo nộp bài** bên dưới.
4. Chuẩn bị một link repo hoặc notebook mà người chấm có quyền xem. Đặt README, JSON và CSV cùng bài nộp. Nếu dùng notebook, đính kèm hoặc liên kết tới các tệp minh chứng từ notebook. Xem thông báo của Lab Coach về kênh nộp, thời hạn và ai cần gửi link.

## Cách làm và ghi kết quả

- Chốt `K` trong khoảng **15–25 ảnh** và dùng cùng kho cho cả hai cách. Đối chứng có thể chọn ngẫu nhiên hoặc chỉ chọn theo điểm tin cậy thấp.
- Điền `evidence/selected.csv`. Ghi `method=baseline` hoặc `method=proposed`, đánh `rank` từ 1 đến `K` cho mỗi cách. `verified=true` khi đã xác minh ảnh là mẫu khó, `false` khi đã kiểm và ảnh không khó. Dùng `scene_id=unknown` nếu chưa xác định được cảnh.
- Trong `evidence/pairs.csv`, cả `left_id` và `right_id` phải có trong `selected.csv` với cùng `method`. Ghi mỗi cặp một lần. Cùng cách lấy và kiểm cặp cho hai phương pháp. Nếu chỉ kiểm một phần, ghi số cặp đã kiểm của mỗi cách.
- Báo số nhóm cảnh, số cặp gần trùng trên số cặp đã kiểm và tỷ lệ mẫu khó. Hiển thị các ảnh đã chọn bằng tư liệu được phép chia sẻ. Dùng nhãn hoặc nhận xét độc lập để kiểm chứng độ đa dạng.

## Các cột dễ nhầm

| Trường | Cách điền |
| --- | --- |
| `group_id` | Trong `submission.json` là mã **nhóm học viên**. Trong `data_manifest.csv` là mã **cảnh, chuyến, phiên thu hoặc người tham gia** dùng để gom mẫu liên quan. Dùng `unknown` khi chưa xác định. |
| `sample_id`, `source_item_id` | `sample_id` là mã nhóm đặt để nối manifest với các bảng minh chứng. `source_item_id` là mã mẫu tại nguồn. |
| `role` | `train` = huấn luyện, `dev` = phát triển, `pool` = kho ứng viên hoặc nguồn đang phân tích, `test` = kiểm tra độc lập, `excluded` = loại khỏi thử nghiệm. Mẫu trong danh sách đã chọn phải thuộc `pool`. Tách các nhóm mẫu liên quan khi chúng thuộc những tập cần độc lập. |
| Quyền sử dụng | Ghi nguồn, URL, giấy phép hoặc điều khoản dùng, mục đích dùng, ngày và người kiểm quyền. `rights_status` dùng `allowed`, `review` hoặc `blocked`. `share_allowed` dùng `yes`, `no` hoặc `review`. Đưa mẫu chưa rõ quyền dùng vào `excluded`. Chỉ chia sẻ tư liệu gốc khi có quyền chia sẻ. |
| `seed`, `reference` | `seed` là số nguyên để có thể lặp lại lựa chọn ngẫu nhiên. Dùng `null` cho cách chạy tất định. `reference` ghi vị trí bằng chứng đã kiểm trong báo cáo hoặc tệp được phép chia sẻ. Các cờ trong CSV dùng `true` hoặc `false`. |

## Ví dụ điền mẫu

Các ID, số liệu và nguồn dưới đây là dữ liệu giả lập. Khi nộp, thay bằng dữ liệu của nhóm.

`submission.json`

```json
{
  "schema": "day16-codex-v1",
  "group_id": "NHOM-DEMO",
  "track": "C",
  "status": "completed",
  "protocol": {
    "pool": "kho-demo-v1",
    "evaluation_unit": "image",
    "baseline": {
      "name": "Chọn ngẫu nhiên",
      "seed": 16
    },
    "proposed": {
      "name": "Chọn từ nhiều cụm ảnh",
      "seed": 16
    },
    "split_rule": "Cả hai cách chọn từ cùng kho ứng viên.",
    "verification_rule": "Dùng nhãn xem lại bằng mắt để xác nhận cảnh và các mẫu khó.",
    "k": 15,
    "pair_review_rule": "Lấy cùng số cặp theo một quy tắc cho mỗi cách rồi kiểm bằng mắt.",
    "hard_sample_rule": "Mẫu khó có đối tượng mục tiêu bị che khuất một phần."
  }
}
```

`data_manifest.csv` minh họa một dòng. Thêm một dòng cho mỗi mẫu dùng trong các bảng minh chứng.

```csv
sample_id,source_name,source_url,source_version,source_item_id,access_date,license_ref,rights_status,approved_use,rights_checked_on,rights_checked_by,share_allowed,transformations,checksum,role,group_id
img-01,DuLieuDemo,https://example.org/day16-demo,v1,goc-01,2026-11-29,Giay-phep-demo,allowed,lab,2026-11-29,Nguoi-kiem-demo,no,none,,pool,scene-01
```

Bảng `selected.csv` trích hai dòng đầu của mỗi cách. Với `K=15`, tiếp tục điền hạng 3 đến 15 cho mỗi cách, rồi thêm các cặp thực sự đã kiểm.

`evidence/selected.csv`

```csv
method,rank,sample_id,verified,reference,scene_id
baseline,1,img-01,true,README.md,scene-01
baseline,2,img-02,false,README.md,scene-01
proposed,1,img-16,true,README.md,scene-08
proposed,2,img-17,false,README.md,scene-09
```

`evidence/pairs.csv`

```csv
method,left_id,right_id,near_duplicate,reference
baseline,img-01,img-02,true,README.md
proposed,img-16,img-17,false,README.md
```

Trong các dòng minh họa, cặp đối chứng gần trùng còn cặp đề xuất không gần trùng. Tính tỷ lệ mẫu khó và số nhóm cảnh sau khi điền đủ danh sách của hai cách.

## Khung báo cáo nộp bài

### Vấn đề và nghiên cứu

- **Phạm vi bài toán:** Trong bài toán thu thập và gán nhãn dữ liệu thị giác máy tính cho bối cảnh giao thông/đường phố đô thị, ngân sách gán nhãn thường rất hạn chế (`K = 20` ảnh trên một kho ứng viên `pool` gồm 140 ảnh chưa gán nhãn). Nhóm so sánh hai chiến lược chọn tập con `K = 20` ảnh từ cùng một kho `pool` để trả lời câu hỏi: *Phương pháp chọn có cân nhắc đa dạng có giảm được ảnh gần trùng và tăng độ phủ nhóm cảnh hay không, đồng thời còn giữ lại được bao nhiêu tỷ lệ mẫu khó?*
- **Giả thuyết:** Chọn thuần theo độ bất định (*low-confidence uncertainty sampling*) sẽ tập trung vào mẫu khó nhưng dễ chọn lặp các ảnh gần trùng thuộc cùng một cảnh khó (ví dụ nhiều ảnh chụp cùng góc phố hoặc cùng sự cố giao thông). Ngược lại, phân cụm trong không gian biểu diễn ảnh (*embedding space*) rồi chọn đại diện bất định nhất mỗi cụm sẽ tăng mạnh độ đa dạng cảnh và triệt tiêu cặp gần trùng, với một sự đánh đổi nhỏ về tỷ lệ mẫu khó.
- **Tài liệu kỹ thuật tham khảo:**
  1. Sener, O., & Savarese, S. (2018). *Active Learning for Convolutional Neural Networks: A Core-Set Approach*. ICLR 2018 (arXiv:1708.00489) — chỉ ra rằng trong học chủ động theo lô (*batch active learning*), chọn mẫu thuần theo độ bất định dễ gây dư thừa thông tin và cần tối ưu độ phủ hình học trong không gian đặc trưng.
  2. Ash, J. T., Zhang, C., Krishnamurthy, A., Langford, J., & Agarwal, A. (2020). *Deep Batch Active Learning by Diverse, Uncertain Gradient Lower Bounds (BADGE)*. ICLR 2020 (arXiv:1906.03671) — chứng minh việc kết hợp cả hai yếu tố **độ bất định (uncertainty)** và **độ đa dạng (diversity)** trong không gian biểu diễn giúp cân bằng giữa giữ mẫu khó và tránh chọn trùng.
- **Lý do chọn phương pháp:** Nhóm dùng `MobileNetV3-Small` pretrained trên ImageNet-1K làm bộ trích xuất chung cho cả hai phương pháp:
  - **`baseline` (Low-Confidence Uncertainty Sampling):** chọn top-`K` ảnh có điểm bất định $u(x) = 1 - \max_c p(y=c \mid x)$ cao nhất (tất định, `seed = null`).
  - **`proposed` (Uncertainty-Guided K-Means Diversity Sampling):** chuẩn hóa L2 vector đặc trưng 576 chiều từ tầng trước bộ phân loại của `MobileNetV3-Small`, phân cụm thành `K = 20` cụm bằng K-Means (`seed = 16`, `n_init = 20`), rồi chọn ảnh có $u(x)$ cao nhất trong từng cụm.

### Dữ liệu và quyền sử dụng

- **Nguồn và lý do chọn dữ liệu:** Kho ứng viên `wikimedia-urban-traffic-pool-v1` gồm **140 ảnh** thu thập từ **15 chuyên mục giao thông và đường phố đô thị** trên [Wikimedia Commons](https://commons.wikimedia.org/) (Hà Nội, TP.HCM, Tokyo, Paris, New York, London, Amsterdam, Seoul, Singapore, Bangkok, xe buýt, taxi, xe máy, vạch sang đường, ùn tắc giao thông). Dữ liệu ảnh thực tế cộng đồng tự nhiên chứa cả các cảnh chụp lặp/gần trùng lẫn nhiều tình huống khó (che khuất, ban đêm, trời mưa, ảnh tư liệu cổ).
- **Cách chia tập và vai trò:** Toàn bộ 140 ảnh được gán `role = pool` trong [`data_manifest.csv`](data_manifest.csv). Cả hai phương pháp chọn `K = 20` ảnh từ cùng kho này (`split_rule`). Không có tập `train`/`test` riêng vì đánh giá thực hiện bằng kiểm chứng độc lập bằng mắt trên tập ảnh được chọn.
- **Quyền sử dụng dữ liệu và mô hình:**
  - Mọi ảnh trong `data_manifest.csv` đều được lọc tự động theo metadata API và kiểm tra quyền (`rights_checked_by = Pham Lam Anh (03029)`): chỉ giữ giấy phép mở cho phép dùng học thuật và chia sẻ (`CC0`, `Public Domain`, `CC BY`, `CC BY-SA`; loại bỏ hoàn toàn giấy phép `NC`/`ND`). Toàn bộ 140 ảnh có `rights_status = allowed`, `share_allowed = yes`, lưu kèm `source_url`, `source_item_id` (`pageid`), `license_ref` và `checksum` SHA-256.
  - Trọng số pretrained `MobileNetV3-Small` thuộc thư viện `torchvision` (giấy phép BSD-3-Clause), dùng đúng mục đích học thuật.
- **Giới hạn dữ liệu:** Vì thu từ kho ảnh cộng đồng, một số chuyên mục đường phố có lẫn ảnh ngoài miền (ví dụ cận cảnh hoa, tem cảnh báo trong taxi, biển hiệu cửa hàng) và ảnh lịch sử đen trắng.

### Cài đặt và chạy lại

- **Môi trường & phiên bản thư viện:**
  - `Python 3.14.6`
  - `torch 2.15.0+cpu`, `torchvision 0.29.2+cpu`
  - `scikit-learn 1.9.1`, `Pillow 13.0.0`, `matplotlib 3.11.2`, `requests 2.34.2`
- **Cấu trúc mã nguồn và thứ tự chạy:**
  1. `python scripts/01_fetch_pool.py` — Tải 140 ảnh mở từ Wikimedia Commons API vào `data/pool/` và lưu metadata `data/pool_metadata.json`.
  2. `python scripts/02_run_selection.py` — Trích xuất embedding & điểm bất định `MobileNetV3-Small`, chạy `baseline` (`seed=null`) và `proposed` (`seed=16`), xuất `data/selection_results.json` và lưới ảnh 4×5 (`figures/selected_baseline_grid.jpg`, `figures/selected_proposed_grid.jpg`).
  3. `python scripts/03_build_evidence.py` — Ghi `data_manifest.csv`, `evidence/selected.csv`, `evidence/pairs.csv` (UTF-8) và biểu đồ `figures/comparison_chart.png`.
  4. `python scripts/04_verify_submission.py` — Kiểm tra tự động schema JSON, tiêu đề cột CSV, tính khớp ID, quyền sử dụng và quy tắc cặp.
- **Một bước chạy lại nhanh khi demo (không cần tải lại ảnh):**
  ```bash
  python scripts/02_run_selection.py && python scripts/03_build_evidence.py && python scripts/04_verify_submission.py
  ```

### Đối chứng và kết quả

- **Điều kiện so sánh:** Cùng kho `pool` (140 ảnh), cùng ngân sách `K = 20` ảnh/phương pháp, cùng backbone `MobileNetV3-Small`, cùng quy tắc kiểm cặp (`pair_review_rule`: tính cosine similarity cho toàn bộ $\binom{20}{2} = 190$ cặp mỗi phương pháp, chọn đúng **top-15 cặp** có cosine similarity cao nhất để kiểm bằng mắt) và cùng quy tắc xác nhận mẫu khó (`hard_sample_rule` ghi trong [`submission.json`](submission.json)).
- **Bảng tổng hợp kết quả (kèm tử số và mẫu số):**

| Phương pháp | Đơn vị đếm | Số nhóm cảnh duy nhất | Cặp gần trùng / cặp đã kiểm | Tỷ lệ mẫu khó đã xác minh | Độ bất định trung bình | Đường dẫn minh chứng |
| --- | --- | --- | --- | --- | --- | --- |
| **`baseline`** (Low-Confidence) | ảnh / cặp ảnh | **17 / 20** (85.0%) | **2 / 15** (13.3%) | **17 / 20** (85.0%) | 0.8701 | [`evidence/selected.csv`](evidence/selected.csv), [`evidence/pairs.csv`](evidence/pairs.csv), [`figures/selected_baseline_grid.jpg`](figures/selected_baseline_grid.jpg) |
| **`proposed`** (K-Means + Uncertainty) | ảnh / cặp ảnh | **20 / 20** (100.0%) | **0 / 15** (0.0%) | **13 / 20** (65.0%) | 0.7975 | [`evidence/selected.csv`](evidence/selected.csv), [`evidence/pairs.csv`](evidence/pairs.csv), [`figures/selected_proposed_grid.jpg`](figures/selected_proposed_grid.jpg) |

- **Biểu đồ so sánh 3 chỉ số:**

![So sánh Baseline vs Proposed](figures/comparison_chart.png)

- **Minh họa trực quan 20 ảnh đã chọn (toàn bộ ảnh đều có `share_allowed = yes`):**

*Baseline — Top-20 Low-Confidence (xuất hiện 2 cặp gần trùng rõ rệt: `#3 img-066` & `#4 img-065`; `#7 img-037` & `#17 img-036`, và 1 cặp cùng cảnh `#1 img-088` & `#20 img-089`):*

![Baseline Selected Grid](figures/selected_baseline_grid.jpg)

*Proposed — Uncertainty-Guided K-Means Diversity (20/20 cảnh khác nhau, 0/15 cặp gần trùng):*

![Proposed Selected Grid](figures/selected_proposed_grid.jpg)

- **Nhận xét chính:** Phương pháp `proposed` đạt **100% độ phủ cảnh (20/20 cảnh duy nhất)** so với **17/20** ở `baseline` và giảm cặp gần trùng từ **2/15 (13.3%)** xuống **0/15 (0.0%)** (cosine similarity cao nhất trong `proposed` chỉ còn `0.7283` so với `0.9204` và `0.9027` ở `baseline`), trong khi vẫn giữ lại được **13/20 (65.0%)** mẫu khó đã xác minh.

### Phân tích lỗi và bước tiếp theo

- **Ca sai 1 — Dư thừa cảnh ở `baseline`:**
  - `baseline` chọn cả `img-036` và `img-037` (`cosine_sim = 0.9204`, thực chất là cùng một ảnh đường phố New York ngập đống đổ nát chỉ khác viền trắng) và cả `img-065` lẫn `img-066` (`cosine_sim = 0.9027`, hai khung hình chụp liên tiếp tại cùng một góc phố cổ Hà Nội), cùng cặp `img-088` & `img-089` thuộc cùng cảnh tai nạn/ùn tắc cao tốc. Nguyên nhân: chọn thuần theo độ bất định không phạt độ tương đồng giữa các mẫu đã chọn.
- **Ca sai 2 — Cụm ngoại lai ngoài miền (*outlier singleton clusters*) ở `proposed`:**
  - Tỷ lệ mẫu khó của `proposed` giảm từ **17/20 (85.0%)** xuống **13/20 (65.0%)**. Khi kiểm tra lưới ảnh `figures/selected_proposed_grid.jpg`, có 4 ảnh bị đánh `verified = false` do nằm ngoài miền giao thông/đường phố: `#16 img-078` (cận cảnh bông hoa vàng), `#18 img-101` (tem cảnh báo trong taxi), `#19 img-051` (biển hiệu nhà hàng không có xe) và `#11 img-071` (chụp ngước lên tòa nhà).
  - **Nguyên nhân kỹ thuật:** K-Means ép chia đúng `K = 20` cụm trên kho ảnh web chưa lọc nhiễu đã tách các ảnh ngoài miền (có embedding rất xa phân bố đường phố chính) thành các cụm riêng biệt kích thước rất nhỏ; bước chọn *"1 mẫu mỗi cụm"* sau đó bắt buộc phải lấy các ảnh nhiễu này.
- **Hướng xử lý và kiểm chứng tiếp theo:**
  1. Thêm bước **lọc độ phù hợp miền (domain filtering)** trước khi phân cụm (ví dụ dùng CLIP zero-shot lọc các ảnh có điểm tương đồng thấp với truy vấn *"urban street traffic scene"*).
  2. Áp dụng **ngưỡng kích thước cụm tối thiểu (`min_cluster_size`)** hoặc trọng số mật độ (*density-weighted uncertainty*) để tránh chọn các điểm ngoại lai đơn lẻ.
  3. Mở rộng thử nghiệm lên ngân sách lớn hơn (`K = 25..50`) và đánh giá trực tiếp độ cải thiện mAP/Accuracy trên một tập kiểm tra độc lập sau khi gán nhãn.

### Demo và đóng góp

- **Mã nhóm:** `2A202603140`
- **Phân công thành viên và đầu mục phụ trách:**

| Thành viên | MSSV | Vai trò & Tệp phụ trách | Bước demo & phần giải thích |
| --- | --- | --- | --- |
| **Nguyễn Viết Tiến** *(Trưởng nhóm)* | `03140` | Thiết kế quy trình tổng thể, hoàn thiện `submission.json` và báo cáo `README.md`, tích hợp kết quả cuối. | Trình bày tổng quan bài toán, chạy lệnh demo tái lập kết quả (`02` → `03` → `04`) và chốt kết luận đánh đổi đa dạng vs. mẫu khó. |
| **Phạm Lâm Anh** | `03029` | Phụ trách dữ liệu và bản quyền: `scripts/01_fetch_pool.py` và `data_manifest.csv` (140 ảnh mở, kiểm giấy phép `CC0`/`CC BY`/`CC BY-SA`, checksum). | Trình bày nguồn dữ liệu Wikimedia Commons, cách kiểm quyền sử dụng và giới hạn của kho ảnh cộng đồng. |
| **Phạm Thanh Tùng** | `03159` | Phụ trách mô hình và thuật toán chọn mẫu: `scripts/02_run_selection.py` (`baseline` Low-Confidence và `proposed` K-Means + Uncertainty trên `MobileNetV3-Small`). | Giải thích kiến trúc trích xuất embedding/độ bất định, cơ sở lý thuyết (Core-Set, BADGE) và cách cố định `seed=16`. |
| **Nguyễn Minh Đức** | `03059` | Phụ trách xác minh mẫu khó/cảnh và tổng hợp biểu đồ: `evidence/selected.csv`, `scripts/03_build_evidence.py`, các hình trong `figures/`. | Trình bày quy tắc `hard_sample_rule`, chỉ ra các ca sai ngoài miền (`img-078`, `img-101`, `img-051`) trên lưới ảnh `proposed`. |
| **Lâm Trung Hiếu** | `03048` | Phụ trách kiểm tra cặp gần trùng và QA bài nộp: `evidence/pairs.csv` và `scripts/04_verify_submission.py`. | Trình bày quy tắc `pair_review_rule` (top-15 cosine similarity), phân tích 2 cặp gần trùng ở `baseline` (`img-036`/`img-037`, `img-065`/`img-066`) và chạy script QA. |
