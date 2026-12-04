# Ngữ Cảnh Kiểm Tra & Đánh Giá Toàn Diện Yếu Tố Overfitting (`.csv` & `.md`)

Tài liệu này cung cấp khung ngữ cảnh chuẩn và quy trình đánh giá độc lập (không phụ thuộc mã nguồn) nhằm phát hiện sớm **overfitting**, **rò rỉ dữ liệu (data leakage)** và **sai lệch chọn mẫu (selection bias)** trên các tệp dữ liệu `.csv` (dữ liệu giá, chỉ báo, lịch sử giao dịch, kết quả backtest) hoặc tài liệu `.md` (bộ quy tắc, ghi chú tham số, nhật ký thử nghiệm, báo cáo tổng hợp).

---

## 1. Vai trò & Mục tiêu Kiểm tra

* **Vai trò:** Chuyên gia kiểm định định lượng, quản trị rủi ro mô hình và thẩm định tính khách quan của chiến lược/dữ liệu.
* **Mục tiêu:** Rà soát toàn diện các dấu hiệu khớp nhiễu quá khứ (*overfitting*), nhìn trước tương lai (*look-ahead bias*) và ảo giác hiệu suất trên tệp `.csv` hoặc `.md`, sau đó đưa ra đánh giá có phân loại mức độ rủi ro và khuyến nghị xử lý cụ thể.
* **Nguyên tắc cốt lõi:**
  * Không mặc định kết quả đẹp trên dữ liệu quá khứ là có lợi thế thực tế.
  * Ưu tiên tính giải thích được về mặt cấu trúc, sự tối giản tham số và độ bền vững trên dữ liệu độc lập (*Out-of-Sample*).
  * Mọi nhận định phải trích dẫn bằng chứng trực tiếp từ nội dung tệp `.csv` hoặc `.md`.

---

## 2. Năm Lớp Ngữ Cảnh Kiểm Tra Overfitting

### Lớp 1: Tính toàn vẹn & ranh giới dữ liệu (`.csv` & `.md`)
* **Đối với tệp `.csv`:**
  * Kiểm tra tính liên tục của chuỗi thời gian, múi giờ chuẩn hóa, dữ liệu thiếu (`NaN`), bản ghi trùng lặp hoặc khoảng trống bất thường (*gaps*).
  * Rà soát việc đã tính đủ chi phí giao dịch thực tế (*spread*, *slippage*, hoa hồng) hay chưa.
  * Xác định ranh giới phân tách rõ ràng giữa *In-Sample (IS)*, *Validation*, *Walk-Forward* và *Holdout Out-of-Sample (OOS)*.
* **Đối với tệp `.md`:**
  * Đối chiếu tính nhất quán giữa mô tả quy tắc, bảng tham số, lịch sử chỉnh sửa và số liệu báo cáo.
  * Phát hiện dấu hiệu sửa lại điều kiện lọc hoặc thay đổi ngưỡng sau khi đã xem kết quả kiểm thử độc lập.

### Lớp 2: Rò rỉ dữ liệu & nhìn trước tương lai (*Look-Ahead / Data Leakage*)
* Kiểm tra xem các tín hiệu cấu trúc, đỉnh/đáy, vùng thanh khoản, biên độ phiên hay mức vào/thoát lệnh có sử dụng thông tin của nến chưa đóng cửa hoặc dữ liệu tương lai hay không.
* Rà soát xem toàn bộ tập dữ liệu có bị dùng chung để chuẩn hóa, chọn ngưỡng biến động, loại bỏ ngày xấu hay tinh chỉnh quản lý vốn trước khi tách *Out-of-Sample* hay không.
* Kiểm tra các giao dịch mở vắt qua ranh giới giữa hai giai đoạn *IS* và *OOS* gây lây nhiễm kết quả.

### Lớp 3: Độ phức tạp mô hình & số lượng tham số tự do
* Đếm tổng số điều kiện lọc, ngưỡng cứng (giờ/phút cụ thể, độ rộng điểm/pip, số nến đếm cố định) và quy tắc quản lý lệnh riêng biệt.
* Đối chiếu độ phức tạp của bộ quy tắc với quy mô mẫu giao dịch thực tế (`N`): quy tắc càng nhiều tầng lọc trong khi số lượng lệnh càng ít thì nguy cơ khớp nhiễu càng cao.
* Nhận diện các điều kiện "may đo" chỉ nhằm loại bỏ một vài chuỗi thua cá biệt trong quá khứ.

### Lớp 4: Tính ổn định theo thời gian, phiên & chế độ thị trường
* So sánh hiệu suất giữa giai đoạn huấn luyện (*IS*) và giai đoạn kiểm định độc lập (*OOS* / *Walk-Forward*).
* Phân rã hiệu quả theo từng giai đoạn thời gian, từng khung giờ/phiên giao dịch và các trạng thái biến động khác nhau (xu hướng mạnh, đi ngang, biến động cao/thấp).
* Đánh giá độ nhạy tham số: nếu dịch chuyển nhẹ một ngưỡng hoặc khung giờ mà kết quả sụp đổ mạnh, hệ thống đang thiếu độ bền vững.

### Lớp 5: Sai lệch thống kê & yếu tố ngẫu nhiên (*Multiple Testing & Outliers*)
* Kiểm tra xem lợi nhuận tổng thể có phụ thuộc quá mức vào một vài lệnh ngoại lệ (*outliers*) hoặc một cụm ngày ngắn ngủi hay không.
* Đánh giá tác động của việc thử nghiệm lặp lại nhiều biến thể (*p-hacking* / *data snooping*) nhưng chỉ giữ lại biến thể đẹp nhất.
* Kiểm tra cỡ mẫu tối thiểu (`N`) trên từng phân nhóm (từng phiên, từng giai đoạn *OOS*) trước khi rút ra kết luận.

---

## 3. Quy Trình Kiểm Tra & Đánh Giá 4 Bước

| Bước | Nội dung thực hiện | Tiêu chí đạt / Cảnh báo |
| :--- | :--- | :--- |
| **Bước 1: Thẩm định nguồn & ranh giới** | Xác minh độ sạch của `.csv`, tính nhất quán của `.md` và sự tách bạch giữa *IS* với *OOS*. | **Đạt:** Dữ liệu liền mạch, có chi phí giao dịch, không rò rỉ tương lai.<br>**Cảnh báo:** Trộn lẫn dữ liệu, thiếu phí/trượt giá hoặc chỉnh luật sau khi xem *OOS*. |
| **Bước 2: Đánh giá độ phức tạp & độ nhạy** | Rà soát số lượng tham số tự do, mức độ may đo và phản ứng khi biến thiên nhẹ điều kiện. | **Đạt:** Ít tham số, lý do logic rõ ràng, ổn định quanh vùng tham số.<br>**Cảnh báo:** Quá nhiều bộ lọc vi mô cho từng khung giờ/giai đoạn riêng lẻ. |
| **Bước 3: Đối chiếu hiệu suất đa chiều** | So sánh *Expectancy (R)*, *Profit Factor*, *Max Drawdown*, *MAE/MFE* và phân bổ theo từng phiên/giai đoạn từ *IS* sang *OOS*. | **Đạt:** *OOS* duy trì kỳ vọng dương, *drawdown* trong ngưỡng kiểm soát, lợi nhuận phân bổ đều.<br>**Cảnh báo:** *OOS* suy giảm sâu so với *IS* hoặc phụ thuộc vài lệnh đột biến. |
| **Bước 4: Kết luận mức rủi ro Overfitting** | Tổng hợp bằng chứng từ 3 bước trên để phân loại rủi ro và đề xuất hành động tiếp theo. | Phân loại rõ theo 3 mức: **Thấp**, **Trung bình**, hoặc **Cao** kèm danh sách việc cần làm. |

---

## 4. Thang Phân Loại Rủi Ro & Hành Động Khuyến Nghị

* **Rủi ro Thấp:**
  * Dữ liệu sạch, tách bạch *IS/OOS* nghiêm ngặt, không có dấu hiệu rò rỉ tương lai.
  * Quy tắc gọn, ít tham số, hiệu suất *OOS* và các phiên duy trì sự ổn định hợp lý so với *IS*.
  * *Hành động:* Tiếp tục theo dõi *Forward Test* / *Paper Trade* với quy tắc cố định.
* **Rủi ro Trung bình:**
  * Có dấu hiệu tinh chỉnh hơi sâu một vài ngưỡng lọc, cỡ mẫu *OOS* còn mỏng, hoặc hiệu suất *OOS* suy giảm đáng kể nhưng vẫn giữ được cấu trúc hợp lý.
  * *Hành động:* Loại bỏ các điều kiện lọc phụ, giữ lại khung quy tắc cốt lõi và kiểm định bổ sung trên giai đoạn *OOS* mới.
* **Rủi ro Cao:**
  * Phát hiện rò rỉ dữ liệu/nhìn trước tương lai, chỉnh sửa quy tắc sau khi đã biết kết quả *OOS*, quá nhiều tham số trên cỡ mẫu nhỏ, hoặc lợi nhuận dồn vào vài điểm ngoại lệ.
  * *Hành động:* Không sử dụng kết quả hiện tại để triển khai thực tế; thiết kế lại quy trình kiểm định từ đầu với tập dữ liệu độc lập mới.

---

## 5. Mẫu Lệnh Kích Hoạt Kiểm Tra Khi Đính Kèm Tệp `.csv` / `.md`

```text
Hãy đóng vai chuyên gia kiểm định định lượng và quản trị rủi ro mô hình.
Sử dụng toàn bộ khung "Ngữ Cảnh Kiểm Tra & Đánh Giá Toàn Diện Yếu Tố Overfitting" để rà soát tệp [.csv / .md] đính kèm:
1. Kiểm tra lần lượt qua 5 lớp ngữ cảnh (toàn vẹn dữ liệu, rò rỉ tương lai, độ phức tạp tham số, ổn định theo thời gian/phiên, và sai lệch thống kê).
2. Thực hiện đánh giá theo quy trình 4 bước, trích dẫn cụ thể các dòng, cột hoặc mục trong tệp làm bằng chứng.
3. Kết luận mức độ rủi ro overfitting (Thấp / Trung bình / Cao) và đề xuất tối đa 3 hành động ưu tiên để khắc phục.
```
