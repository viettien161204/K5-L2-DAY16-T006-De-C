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

> Nhóm T006 · Đề C · K = 20 · kho 500 ảnh. Mọi số liệu dưới đây được sinh ra từ `scripts/` và lưu trong [evidence/metrics.json](evidence/metrics.json).

### Vấn đề và nghiên cứu

**Phạm vi.** Ngân sách gán nhãn chỉ đủ cho K = 20 ảnh trong kho 500 ảnh. Câu hỏi: chọn theo cụm embedding có cho tập đa dạng hơn chọn ngẫu nhiên không, và có giữ được mẫu khó (người nhỏ) không?

**Giả thuyết.** Chọn một ảnh đại diện cho mỗi cụm k-means (K cụm) sẽ (1) phủ không gian đặc trưng của kho tốt hơn, (2) có nhiều nhóm cảnh hơn và (3) ít cặp gần trùng hơn chọn ngẫu nhiên, trong khi tỷ lệ mẫu khó không giảm.

**Tài liệu đã đọc.**
- Sener & Savarese, *Active Learning for Convolutional Neural Networks: A Core-Set Approach*, ICLR 2018. Bài này coi việc chọn mẫu là bài toán phủ (core-set / k-center) trong không gian embedding. Chúng tôi dùng biến thể k-means-medoid làm phương pháp chính và k-center greedy của bài báo làm ablation.
- Lin et al., *Microsoft COCO: Common Objects in Context*, ECCV 2014. Định nghĩa đối tượng "small" (diện tích < 32² px), dùng cho quy tắc mẫu khó.
- He et al., *Deep Residual Learning*, CVPR 2016 (ResNet-50 dùng làm bộ trích đặc trưng).

**Lý do chọn phương pháp.** Chạy k-means trên embedding của mô hình huấn luyện sẵn thì rẻ, tất định khi cố định seed và không cần nhãn. Lấy ảnh gần tâm cụm cho ra ảnh "điển hình" của từng vùng dữ liệu, phù hợp khi ngân sách nhỏ.

### Dữ liệu và quyền sử dụng

- **Nguồn:** COCO val2017 (ảnh từ Flickr, nhãn COCO theo CC BY 4.0). Chỉ lấy ảnh có giấy phép **CC BY 2.0 (id 4)** hoặc **CC BY-SA 2.0 (id 5)**, tổng cộng 1.274 ảnh, để được phép chia sẻ lại ảnh minh chứng kèm ghi nguồn. Từ đó lấy ngẫu nhiên 500 ảnh (seed 16) làm kho, `role=pool`.
- **Đã loại:** bộ `vietnam.v1i.coco` (Roboflow) có sẵn trên máy vì giấy phép ghi `undefined`, nên theo quy định không dùng.
- **Manifest:** [data_manifest.csv](data_manifest.csv) có 500 dòng, mỗi dòng gồm URL Flickr, giấy phép, sha256, `rights_status=allowed`, `share_allowed=yes`. `group_id` là nhóm cảnh (supercategory chiếm diện tích lớn nhất).
- **Phân bố kho:** 12 nhóm cảnh (cộng 5 ảnh `unknown` không có nhãn). Nhóm lớn nhất: person 157, vehicle 82, animal 67, furniture 67. Có 93/500 ảnh (18,6%) là mẫu khó.
- **Mô hình:** trọng số torchvision ResNet-50 `IMAGENET1K_V2` (BSD-3), chỉ dùng để trích đặc trưng.
- **Giới hạn:** COCO không cung cấp tên tác giả Flickr, nên ghi nguồn qua URL ảnh. "Nhóm cảnh" là đại diện thô suy từ nhãn đối tượng, không phải nhãn cảnh thật. Kho không có người tham gia thu thập riêng.

### Cài đặt và chạy lại

Môi trường: Python 3.12.3, torch 2.15.0, torchvision 0.29.2, numpy 2.5.4, pillow 13.0.0 (CPU). Xem [requirements.txt](requirements.txt).

```bash
# 1. Tải nhãn COCO val2017 (~250 MB zip, chỉ giữ instances_val2017.json)
mkdir -p data && cd data
curl -O http://images.cocodataset.org/annotations/annotations_trainval2017.zip
unzip annotations_trainval2017.zip annotations/instances_val2017.json && cd ..
# 2. Lấy kho 500 ảnh, tải ảnh, tính sự thật GT, ghi data_manifest.csv   (~15 phút, phần lớn là tải ảnh)
python3 scripts/01_build_pool.py
# 3. Embedding ResNet-50 + dHash                                        (~1 phút CPU)
python3 scripts/02_embed.py
# 4. Chọn mẫu (baseline + proposed), ghi evidence/*, chạy 30 seed        (~30 giây)
python3 scripts/03_select_and_evaluate.py
```

**Bước demo chạy lại được:** chỉ chạy bước 4. Kết quả là tất định: cùng seed 16 thì ra cùng `selected.csv`, `pairs.csv` và `metrics.json`. Có thể đổi `K` trong [scripts/common.py](scripts/common.py) để xem số nhóm cảnh thay đổi thế nào.

### Đối chứng và kết quả

**Điều kiện so sánh:** cùng kho 500 ảnh, cùng K = 20, cùng embedding, cùng quy tắc lấy cặp và cùng quy tắc kiểm chứng. Đối chứng là chọn ngẫu nhiên (seed 16). Không cách nào được nhìn nhãn GT.

**Lần chạy nộp bài (seed 16), đơn vị là ảnh:**

| Chỉ số | Baseline (ngẫu nhiên) | Proposed (k-means medoid) |
| --- | --- | --- |
| Số nhóm cảnh (trên 12 nhóm của kho) | **9** | 7 |
| Cặp gần trùng / cặp đã kiểm | 0 / 15 | 0 / 15 |
| Mẫu khó / K | **2 / 20 (10%)** | 1 / 20 (5%) |
| Cosine trung bình giữa các cặp (thấp = đa dạng hơn) | **0,121** | 0,132 |
| Khoảng cách phủ: trung bình (1 − cos) từ mỗi ảnh trong kho tới ảnh chọn gần nhất (thấp = phủ tốt hơn) | 0,624 | **0,565** |

**Độ ổn định qua 30 seed (0–29), trung bình ± độ lệch chuẩn**, xem [evidence/robustness_30seeds.csv](evidence/robustness_30seeds.csv):

| Chỉ số | Baseline | Proposed | Ablation k-center greedy |
| --- | --- | --- | --- |
| Số nhóm cảnh | 7,27 ± 1,18 | 6,37 ± 0,91 | **8,00 ± 0,97** |
| Mẫu khó / 20 | **3,50 ± 1,20** (17,5%) | 3,30 ± 1,35 (16,5%) | 1,73 ± 0,96 (8,7%) |
| Cosine trung bình giữa cặp | 0,143 ± 0,019 | 0,135 ± 0,013 | **0,050 ± 0,002** |
| Khoảng cách phủ | 0,626 ± 0,010 | **0,563 ± 0,006** | 0,666 ± 0,014 |
| Cặp bị cờ gần trùng (tự động) | 0 | 0 | 0 |

Tỷ lệ mẫu khó của cả kho là 93/500 = 18,6%.

**Kết luận.** Giả thuyết chỉ đúng **một phần**:
- Proposed phủ kho tốt hơn rõ rệt (0,563 so với 0,626, chênh lệch lớn gấp khoảng 6 lần độ lệch chuẩn).
- Proposed lại cho **ít** nhóm cảnh hơn ngẫu nhiên (6,4 so với 7,3) và không tăng tỷ lệ mẫu khó.
- Không cách nào sinh cặp gần trùng, vì COCO gần như không có ảnh trùng, nên chỉ số này không phân biệt được hai cách trên kho này.

**Bằng chứng:**
- [evidence/selected.csv](evidence/selected.csv): `verified` = có/không phải mẫu khó theo GT, chi tiết trong [evidence/gt_check.csv](evidence/gt_check.csv)
- [evidence/pairs.csv](evidence/pairs.csv) và điểm số từng cặp trong [evidence/pair_scores.csv](evidence/pair_scores.csv)
- Ảnh đã chọn: [evidence/selected_baseline.jpg](evidence/selected_baseline.jpg), [evidence/selected_proposed.jpg](evidence/selected_proposed.jpg)
- Ảnh các cặp đã kiểm: [evidence/pairs_baseline.jpg](evidence/pairs_baseline.jpg), [evidence/pairs_proposed.jpg](evidence/pairs_proposed.jpg)
- Kết quả xem cặp bằng mắt: [evidence/pair_review.json](evidence/pair_review.json). Cả 30 cặp đều không gần trùng; cosine cao nhất là 0,45.

### Phân tích lỗi và bước tiếp theo

1. **Ảnh gần tâm cụm là ảnh "điển hình", còn mẫu khó là ảnh không điển hình.** Kho có 157/500 ảnh thuộc nhóm person, nên k-means dành nhiều cụm cho vùng dày này. Trong lần chạy seed 16, 7/20 ảnh proposed có scene `person`, chủ yếu là chân dung hoặc thể thao với người lớn ở giữa khung (ví dụ 451084, 190007, 522889). Ảnh có người nhỏ, đông đúc, nằm ở rìa cụm nên không bao giờ được chọn làm medoid. Ablation k-center xác nhận chiều ngược lại: chọn điểm xa nhất cho nhiều nhóm cảnh nhất (8,0) nhưng lại gom nhiều ảnh ngoại lai (ảnh đen trắng, ảnh cận cảnh lạ) và chỉ có 8,7% mẫu khó.
2. **Nhãn cảnh đại diện có thể sai.** Ảnh 066817 (đĩa thức ăn nhìn từ trên xuống) bị gán `furniture` vì mask *dining table* lớn hơn tổng diện tích các món ăn. Vì vậy số nhóm cảnh chỉ là chỉ số gần đúng; nên dùng thêm nhãn cảnh độc lập (người gán tay hoặc Places365) để kiểm chứng.
3. **Bước tiếp theo:**
   - Lai giữa đa dạng và độ khó: phân tầng theo cụm, nhưng trong mỗi cụm chọn ảnh có điểm tin cậy detector thấp nhất (thay vì gần tâm nhất). Sau đó đo lại bằng cùng giao thức.
   - Dùng embedding nhạy với ngữ cảnh hơn (CLIP) và thử trên kho có video/khung hình liên tiếp (ví dụ KITTI, BDD100K), nơi ảnh gần trùng thật sự xuất hiện. Khi đó chỉ số cặp gần trùng mới phân biệt được hai cách.

### Demo và đóng góp

| Thành viên | Công việc |
| --- | --- |
| _(điền tên)_ | Chọn nguồn dữ liệu, kiểm giấy phép, `01_build_pool.py`, manifest |
| _(điền tên)_ | Embedding + phương pháp chọn (`02_embed.py`, `03_select_and_evaluate.py`) |
| _(điền tên)_ | Kiểm cặp và ảnh bằng mắt, viết báo cáo, demo |

**Demo:** chạy `python3 scripts/03_select_and_evaluate.py`, mở `evidence/selected_proposed.jpg` và giải thích ca sai số 1 (medoid bỏ sót người nhỏ) cùng ca sai số 2 (ảnh 066817 bị gán nhầm `furniture`).

**Thử thách bổ sung:** ablation k-center greedy chạy trên 30 seed (cột thứ ba của bảng độ ổn định).
