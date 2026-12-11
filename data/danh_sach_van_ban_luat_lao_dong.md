# Danh sách văn bản cho chatbot "Trợ lý quyền lợi người lao động"

> Ghi chú tổng hợp từ cuộc trao đổi ngày 11/12/2026. Hiệu lực văn bản thay đổi thường xuyên: luôn kiểm tra lại trên nguồn chính thức trước khi nạp vào kho dữ liệu.

## 1. Cần bao nhiêu văn bản?

- **MVP:** 6 nhóm văn bản (7–8 file, vì một số nhóm có 2 phiên bản theo thời gian) + 1 file FAQ.
- **Bản đầy đủ:** khoảng 10–12 văn bản + FAQ.

## 2. Hai điều cần biết trước

**Chỉ có một "bộ luật" là Bộ luật Lao động.** Phần còn lại là luật và nghị định. Nhiều con số người dùng hay hỏi nhất (lương tối thiểu, tuổi nghỉ hưu, cách tính trợ cấp) nằm trong **nghị định**. Chỉ nạp bộ luật thì chatbot sẽ thiếu đúng những câu hay được hỏi.

**Văn bản thay đổi liên tục, nên phải lưu ngày hiệu lực.** Ví dụ:

| Thời điểm | Văn bản áp dụng | Lương tối thiểu vùng I |
|---|---|---|
| 01/01/2026 – 31/12/2026 | Nghị định 293/2025/NĐ-CP | 5.310.000 đồng/tháng |
| Từ 01/01/2027 | Nghị định 399/2026/NĐ-CP (thay thế NĐ 293/2025) | 5.700.000 đồng/tháng |

Kho dữ liệu phải giữ **cả hai văn bản kèm ngày hiệu lực**, và code phải chọn đúng văn bản theo thời điểm người dùng hỏi.

## 3. Danh sách văn bản (mỗi văn bản một file)

### Nhóm 1 – Bắt buộc cho MVP

| # | Văn bản | Hiệu lực | Dùng để trả lời |
|---|---|---|---|
| 1 | Bộ luật Lao động số 45/2019/QH14 (nên dùng **văn bản hợp nhất** có các lần sửa đổi) | 01/01/2021 | Hợp đồng, thử việc, lương, giờ làm, làm thêm, nghỉ lễ, nghỉ phép, kỷ luật, thai sản |
| 2 | Luật sửa đổi, bổ sung một số điều của Bộ luật Lao động… (Quốc hội thông qua 21/11/2026) | 01/03/2027 | Thêm ngày lễ 27/7 và 24/11 (tổng 13 ngày lễ, tết) |
| 3 | Nghị định 145/2020/NĐ-CP hướng dẫn Bộ luật Lao động về điều kiện lao động và quan hệ lao động | 01/02/2021 (đang có dự thảo sửa đổi) | Cách tính trợ cấp thôi việc, chi tiết hợp đồng, thời giờ làm việc |
| 4a | Nghị định 293/2025/NĐ-CP về lương tối thiểu | 01/01/2026 – 31/12/2026 | Lương tối thiểu năm 2026 |
| 4b | Nghị định 399/2026/NĐ-CP về lương tối thiểu | 01/01/2027 | Lương tối thiểu từ năm 2027 |
| 5 | Luật Việc làm số 74/2025/QH15 (thay thế Luật Việc làm 2013) | 01/01/2026 | Bảo hiểm thất nghiệp, trợ cấp thất nghiệp |
| 6 | Luật Bảo hiểm xã hội 2024 | Kiểm tra trên nguồn chính thức | Ốm đau, thai sản, lương hưu |

### Nhóm 2 – Mở rộng

| # | Văn bản | Hiệu lực | Dùng để trả lời |
|---|---|---|---|
| 7 | Nghị định 135/2020/NĐ-CP về tuổi nghỉ hưu | 01/01/2021 | Tuổi nghỉ hưu |
| 8 | Luật Thuế thu nhập cá nhân số 109/2025/QH15 | 01/07/2026 (phần tiền lương, tiền công áp dụng từ kỳ tính thuế 2026) | Thuế trên tiền lương; giảm trừ gia cảnh 15,5 triệu/tháng cho bản thân, 6,2 triệu cho mỗi người phụ thuộc |
| 9 | Luật An toàn, vệ sinh lao động | Kiểm tra trên nguồn chính thức | Tai nạn lao động, bệnh nghề nghiệp |
| 10 | Nghị định xử phạt vi phạm hành chính về lao động | Kiểm tra bản đang có hiệu lực | "Công ty làm vậy có bị phạt không?" |
| 11 | Luật Công đoàn 2024 | Kiểm tra trên nguồn chính thức | Quyền của công đoàn, nơi nhờ hỗ trợ |
| 12 | **Bộ câu hỏi thường gặp (FAQ)** viết bằng lời dễ hiểu, có HR hoặc pháp chế duyệt | Theo ngày duyệt | Câu hỏi đời thường, dễ tìm hơn văn bản luật |

**Vì sao cần file FAQ:** văn bản luật đúng nhưng khó tìm bằng câu hỏi đời thường. Một đoạn FAQ như "Bị công ty nợ lương thì làm gì?" khớp câu hỏi của người dùng tốt hơn nhiều, và vẫn dẫn về điều luật gốc.

## 4. Lấy văn bản chính thức ở đâu

| Nguồn | Ghi chú |
|---|---|
| Cơ sở dữ liệu quốc gia về văn bản pháp luật (vbpl.vn) | Nguồn chính thức, có văn bản hợp nhất và tình trạng hiệu lực |
| Hệ thống văn bản của Chính phủ (vanban.chinhphu.vn, datafiles.chinhphu.vn) | Có bản PDF đã ký của nghị định |
| Công báo | Bản gốc khi ban hành |
| Thư viện Pháp luật, LuatVietnam | Tiện tra cứu và xem lịch sử sửa đổi, nhưng nên đối chiếu lại với nguồn chính thức |

Khi tải, ghi lại **URL nguồn và ngày tải** cho từng file. Đây là thông tin cần đưa vào metadata.

## 5. Chuẩn bị dữ liệu khi nạp vào Qdrant

**Đặt tên file:** không dấu, có số hiệu và năm, ví dụ `bo_luat_lao_dong_2019_hop_nhat.pdf`, `nd_293_2025_luong_toi_thieu.pdf`, `nd_399_2026_luong_toi_thieu.pdf`.

**Cắt theo Điều**, mỗi chunk lưu metadata:

```json
{
  "source": "nd_399_2026_luong_toi_thieu.pdf",
  "van_ban": "Nghị định 399/2026/NĐ-CP",
  "dieu": "Điều 3",
  "hieu_luc_tu": "2027-01-01",
  "hieu_luc_den": null,
  "nguon_url": "…",
  "ngay_tai": "2026-12-11"
}
```

**Lọc theo ngày khi tìm kiếm:** chỉ lấy chunk có `hieu_luc_tu <= ngày hỏi` và (`hieu_luc_den` rỗng hoặc `>= ngày hỏi`). Không bao giờ trả lời bằng văn bản đã hết hiệu lực.

**Luật bị sửa nhiều lần thì dùng văn bản hợp nhất**, tránh đọc luật gốc mà bỏ sót điều đã sửa.

**Khi có văn bản mới:** thêm file mới → đặt `hieu_luc_den` cho file cũ → nạp lại → chạy lại eval → mới deploy.

**Ước lượng kích thước:** các văn bản nhóm 1 có từ vài chục đến hơn 200 điều mỗi văn bản, tổng cộng có thể lên tới vài nghìn chunk. Đây là lúc hybrid search, rerank và lọc theo metadata thật sự cần thiết.

## 6. Thứ tự làm đề xuất

1. Tải 6 nhóm văn bản của nhóm 1 từ nguồn chính thức, cùng file FAQ.
2. Viết bộ eval khoảng 50 câu hỏi đời thường, mỗi câu ghi văn bản và Điều chứa câu trả lời.
3. Nạp, đo hit@5, sửa đến khi đạt mục tiêu.
4. Chỉ sau đó mới thêm nhóm 2. Thêm quá sớm làm kết quả tìm kiếm nhiễu, mà khó biết lỗi đến từ đâu.
