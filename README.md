# CalcTree (v1.0) — Máy tính biểu thức & Đạo hàm ký hiệu

> **Bài tập lớn học phần Toán rời rạc (CSE3003_2) — Đề tài 33**  
> Trường Đại học Việt Nhật, Đại học Quốc gia Hà Nội | Giảng viên hướng dẫn: **TS. Phạm Văn Khánh**  
> **Phiên bản nộp:** `v1.0` | **Seed tái lập:** `20261226`

## 1. Giới thiệu & Phạm vi v1.0

CalcTree mô hình hóa biểu thức toán học dưới dạng **cây có gốc có thứ tự (AST)**, cho phép phân tích cú pháp, duyệt cây, tính giá trị và đạo hàm ký hiệu bậc tùy ý trực tiếp trên trình duyệt web.

* **Đã tích hợp ở `v1.0`:**
  * Bộ tách từ vựng (Lexer) nhận diện dấu trừ một ngôi và báo lỗi kèm vị trí.
  * Phân tích cú pháp AST, duyệt cây (`preorder`, `inorder`, `postorder`).
  * Đánh giá giá trị theo biến, xử lý ngoại lệ miền xác định (ví dụ: chia cho 0).
  * Đạo hàm ký hiệu bậc $k$, xuất báo cáo JSON và giao diện web **Streamlit**.
* **Ngoài phạm vi `v1.0` (lộ trình mở rộng):**
  * Mô-đun rút gọn đại số tự động (`simplifier.py`).
  * Chứng minh hình thức Lean 4 đầy đủ cho toàn bộ tập hàm sơ cấp.
  * Đối chiếu đầy đủ thư viện ngoài và đo phân nhóm IQR / 3 mức độ dài trên thiết bị di động thật.

## 2. Chạy nhanh (Quick Start)

```bash
# 1. Cài đặt thư viện phụ thuộc
pip install -r requirements.txt

# 2. Khởi chạy giao diện web Streamlit
streamlit run web/app.py
