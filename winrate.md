# Phương pháp có Winrate cao và Quản lý Max Drawdown

> Tài liệu so sánh các phương pháp entry theo ba trục: **Winrate (WR)**, **Risk:Reward (RR)** và **Max Drawdown (Max DD)**. Tham chiếu `entry.md`, `structure.md`, `management.md`. Không chứa code thực thi; các dải số dưới đây là xu hướng tham khảo, chỉ thành kết quả thật sau backtest.

---

## 0. Nguyên tắc nền: WR, RR, Drawdown không tách rời

### 0.1 Công thức kỳ vọng

```
Kỳ vọng mỗi lệnh (R) = WR × RR − (1 − WR) × 1
```

- WR 60%, RR 1.5 → `0.6×1.5 − 0.4 = +0.50R`
- WR 40%, RR 3.5 → `0.4×3.5 − 0.6 = +0.80R`
- WR cao không tự đồng nghĩa với lợi nhuận; RR cao không tự đồng nghĩa với an toàn.

### 0.2 Max Drawdown là gì

| Khái niệm | Định nghĩa |
|---|---|
| Đường vốn (equity curve) | Vốn tích lũy theo từng lệnh đóng: vốn đầu + tổng (lệnh thắng × R) − tổng (lệnh thua × 1R) |
| Đỉnh vốn (peak) | Giá trị vốn cao nhất tính đến thời điểm hiện tại |
| Drawdown tại một thời điểm | `(đỉnh vốn − vốn hiện tại) / đỉnh vốn` |
| **Max Drawdown (Max DD)** | Drawdown lớn nhất trong toàn bộ giai đoạn xét nghiệm: khoảng sụt giảm sâu nhất từ đỉnh đến đáy trước khi hồi phục |
| DD theo R | Tổng số R âm lớn nhất kể từ đỉnh; tiện so sánh khi đổi khối lượng |

### 0.3 Vì sao WR cao vẫn có thể bị DD lớn

| Yếu tố | Ảnh hưởng lên DD |
|---|---|
| Chuỗi thua liên tiếp (losing streak) | Dù WR 60%, vẫn có thể gặp 4–6 thua liền; mỗi thua trừ 1R |
| RR bất đối xứng | Nhóm RR cao: ít thắng nhưng thắng lớn; giữa các thắng có chuỗi thua kéo → equity dựng đứng rồi trượt sâu |
| Nhiều lệnh mở cùng lúc | Slot Crypto tối đa 2 + Forex 1; nếu tương quan giá, các lệnh có thể thua gần như cùng lúc |
| Khối lượng theo bậc vốn | Bậc cao ($1.00/lệnh) làm biên độ DD tuyệt đối lớn hơn |
| Vốn nhỏ ban đầu ($5) | Một lệnh thua với SL xa có tỷ lệ % vốn rất lớn; DD % nhạy cảm hơn tài khoản lớn |
| Chưa có TP từng phần | Toàn bộ thắng chỉ ghi nhận khi chạm TP cuối; giai đoạn chạy lệnh mở vốn chưa phản ánh, tổng kết dễ bị "khô" rồi giảm mạnh |

---

## 1. Bảng so sánh phương pháp theo WR – RR – đặc tính Max DD

Thang đánh giá DD: **Thấp / Trung bình / Cao** dựa trên độ dài chuỗi thua và biên độ lỗ giữa các thắng.

| # | Phương pháp | WR tham chiếu | RR tham chiếu | Đặc tính Max DD | Điều kiện thị trường |
|---|---|---|---|---|---|
| 1 | Pullback continuation (OB/FVG sau BOS) | 55–65% | 1.5–2.5 | **Thấp–TB:** thắng đều, SL gần; ít chuỗi thua dài | Trend rõ, có BOS HTF, giá hồi đúng discount/premium |
| 2 | Range fade EQH/EQL | 60–70% | 1.0–1.5 | **Thấp:** biên range lặp lại, chốt nhanh; DD nhỏ nhưng lãi mỗi lệnh mỏng | Sideways, hai swing gần bằng nhau, biên chưa bị đóng thủng |
| 3 | Sweep trap + CHoCH có volume | 50–62% | 2.0–3.0 | **TB:** thua khi quét giả; chuỗi thua vừa phải nếu lọc volume | Điểm xoay, quét thanh khoản rồi đảo trong ≤12 nến |
| 4 | FVG mitigation fill theo trend | 55–65% | 1.2–2.0 | **Thấp–TB:** mục tiêu gần, hit rate cao; dễ bị bỏ lỡ sóng lớn | Sau cú nến mạnh, giá quay về lấp gap thuận trend |
| 5 | BOS breakout retest | 50–60% | 2.0–3.0 | **TB:** sai số ở cú phá giả; DD tăng nếu nhiều breakout liên tiếp thất bại | Phá structure rồi hồi về chính mức phá |
| 6 | Confluence điểm cao (checklist ≥75) | 55–68% kỳ vọng | 2.5–3.5 | **TB:** tần suất thấp nhưng ít lệnh rác; DD chủ yếu do ít lệnh gây phương sai mẫu | BOS + POI chạm + sweep + CHoCH volume + FVG đủ rộng |
| 7 | Lọc phiên (London/NY, thuận 4H) | 55–65% (nền cho các phương pháp trên) | tùy chiến lược | **Thấp hơn:** bỏ nhiễu giờ thanh mỏng; giảm chuỗi thua | Chưa có trong bot; là lớp lọc bổ trợ |
| — | Breakout momentum không retest | 35–50% | 2.5–4.0 | **Cao:** dễ bị quay đầu liên tiếp; chuỗi thua dài | Thị trường bùng nổ; không nên dùng cho mục tiêu WR ≥60% |
| — | CHoCH ngược trend không xác nhận | 30–45% | 2.0–3.5 | **Cao:** vào sớm, SL dễ bị quét | Chưa đủ sweep/volume; nên loại |

### Đọc bảng theo hai mục tiêu

- **Ưu tiên WR ≥60% và DD thấp:** phương pháp **2, 1, 4**; chấp nhận RR 1.0–2.5.
- **Ưu tiên kỳ vọng R lớn (RR 3.5 hiện tại của bot):** phương pháp **3, 5, 6**; chấp nhận WR thấp hơn và DD trung bình–cao hơn; cần quản lý DD nghiêm ngặt.

---

## 2. Đo lường Max Drawdown — các chỉ số bắt buộc

| Chỉ số | Công thức / cách tính | Ý nghĩa |
|---|---|---|
| **Max DD %** | `(đỉnh vốn lớn nhất − đáy sâu nhất sau đỉnh đó) / đỉnh vốn` | Mức sụt giảm lớn nhất tính trên vốn thực |
| **Max DD theo R** | Tổng R âm lớn nhất giữa hai thời điểm đỉnh vốn | So sánh phương pháp khi thay đổi khối lượng |
| **Chuỗi thua dài nhất** | Số lệnh LOSS liên tiếp lớn nhất | Nguy cơ tâm lý và tuyệt vốn; dùng đặt cooldown |
| **DD trung bình** | Trung bình drawdown các giai đoạn rút ngắn | Phân biệt thỉnh thoảng sâu vs tụt đều |
| **Recovery factor** | Tổng lãi (R) / tổng DD tuyệt đối (R) | Hiệu quả tạo vốn so với rủi ro chịu; càng cao càng tốt |
| **Profit factor** | Tổng tiền thắng / tổng tiền thua | Xác nhận kỳ vọng dương độc lập với WR |
| **Winrate** | Số WIN / (WIN + LOSS) | Tần suất thắng; phải đọc cùng DD và expectancy |
| **Expectancy** | `WR × TB RR − (1−WR) × TB loss` (R/lệnh) | Giá trị kỳ vọng thực sự mỗi lệnh |

**Quy tắc báo cáo một phương pháp:** không chỉ nêu WR; luôn kèm WR, TB RR, Max DD%, chuỗi thua dài nhất, profit factor, số lượng lệnh mẫu.

---

## 3. Mối quan hệ WR – DD trong các kịch bản điển hình

| Kịch bản | Vì sao DD xảy ra | Cách giảm |
|---|---|---|
| WR cao, RR nhỏ (fade range) | Thua ít nhưng khi range phá biên, liên tiếp vài lệnh ngược | Dừng fade ngay khi biên bị đóng thủng; không đặt lệnh mới ở vùng sắp phá |
| WR thấp, RR lớn (momentum/CHoCH) | Nhiều lệnh thua nhỏ chờ một thắng lớn; equity có các đoạn trượt dài | Giới hạn số lệnh thua liên tiếp; TP1 sớm ở 1R để tạo dòng vốn dương; giảm bậc rủi ro khi DD vượt ngưỡng |
| Nhiều slot mở tương quan | Các coin cùng chiều rủi ro cùng lúc (toàn thị trường giảm) | Đếm rủi ro tổng theo nhóm; giới hạn tổng risk USD mở cùng lúc; không xếp chồng lệnh cùng hướng trên các coin correlated |
| Vốn nhỏ ($5), risk $0.50/lệnh | Mỗi thua tương đương 10% vốn ban đầu về mặt rủi ro; DD % trông rất lớn | Ưu tiên giữ bậc rủi ro thấp; tăng dần bậc theo vốn thực; không dùng đòn bẩy trần ngay từ đầu |
| Chưa có TP từng phần | Lệnh thắng chưa chốt vẫn biến động; thống kê đóng lệnh nhảy bậc | Tách TP1 (1R–1.5R) và TP2 (3.5R); phần TP1 nâng WR thống kê, phần TP2 giữ RR lớn |

---

## 4. Ngưỡng kiểm soát Max DD đề xuất (khung thiết kế, chờ duyệt)

| Mức kiểm soát | Đề xuất tham khảo | Hành động khi chạm |
|---|---|---|
| Rủi ro mỗi lệnh | Theo bậc vốn: $0.50 / $0.75 / $1.00 | Không tăng ngoài bậc |
| Tổng risk mở đồng thời | Theo dõi tổng `risk_usd` của PENDING + ACTIVE | Vượt trần nhóm thì bỏ setup mới |
| Max DD tài kiện | Tham khảo 15–20% vốn đỉnh (vốn nhỏ có thể nới theo thiết kế) | Tạm dừng quét; không hạ kích thước tùy tiện để "gỡ" |
| Chuỗi thua liên tiếp | Ví dụ 3–4 LOSS liền | Cooldown: ngừng mở lệnh mới cho tới cửa sổ sau / đánh giá lại điều kiện thị trường |
| Thua trong phiên ngày | Ví dụ 2R ròng trong ngày | Dừng phiên đó, không bù lệnh bằng size lớn hơn |
| Hạn chế bậc vốn | Chỉ nâng bậc khi số dư thực tế vượt ngưỡng và không trong giai đoạn DD | Trái ngược: hạ bậc khi vốn tụt xuống |
| TP từng phần | TP1 ≈ 1R–1.5R; TP2 ≈ RR mục tiêu 3.5 | Nâng tỷ lệ lệnh đóng thắng; giảm độ sâu DD |

> Các con số trên là khung tham khảo để thiết kế, không phải cấu hình cuối; phải hiệu chỉnh bằng dữ liệu backtest trước khi áp dụng.

---

## 5. Ảnh hưởng thiết kế hiện tại của bot lên WR và DD

| Thành phần hiện tại | Tác động WR | Tác động DD |
|---|---|---|
| Cổng BOS + POI chạm (HTF) | Loại tín hiệu nhiễu → WR tốt hơn | Giảm số lệnh giả, hạn chuỗi thua |
| Bắt buộc RR ≥3.5 | Hạ WR (thắng ít hơn nhưng lớn) | Tăng thời gian chờ thắng; dễ tạo đoạn DD giữa các TP |
| Volume CHoCH ≥1.5×TB20 | Lọc phá giả → WR cao hơn | Giảm thua sai; DD mịn hơn |
| Checklist ≥75 | Số lệnh giảm, chất lượng tăng | Giả định: giảm tần suất thua; cần đo xác nhận |
| Giới hạn slot 2 crypto / 1 forex | Không trực tiếp đổi WR | Chặn tổng rủi ro mở; giảm đỉnh DD tương quan |
| Hết hạn PENDING 20h | Tránh giữ lệnh lạc hậu | Giảm thua bất ngờ từ lệnh cũ |
| Chưa có TP từng phần | WR thống kê phụ thuộc TP cuối | DD lớn hơn do chưa chốt dòng vốn sớm |
| Chưa theo dõi equity/DD | Không đo được | Không có ngưỡng tạm dừng tự động |
| Chưa lọc phiên giao dịch | Nhiễu ngoài giờ chất lượng | Thêm chuỗi thua ngoài ý muốn |

---

## 6. Quy trình kiểm chứng đo WR và Max DD (theo nguyên tắc test)

1. **Thu thập mẫu:** dữ liệu lịch sử đủ lớn (khuyến nghị ≥100 lệnh đóng, trải cả tháng trending lẫn range).
2. **Gắn nhãn lệnh theo phương pháp** (A1, A2, A3, B1, B2, B3…).
3. **Tính theo từng nhóm:** số lệnh, WR, RR trung bình, expectancy, Max DD%, chuỗi thua dài nhất, profit factor, recovery factor.
4. **Chia đoạn thị trường:** BOS trend / NEUTRAL range / giai đoạn biến động mạnh; đánh giá WR–DD riêng từng đoạn.
5. **Kiểm tra tương quan slot:** mô phỏng tổng risk mở đồng thời; xác định Max DD khi các lệnh cùng hướng.
6. **Quyết định:** giữ phương pháp chỉ khi có mẫu đủ lớn, kỳ vọng dương và Max DD trong ngưỡng thiết kế; ghi rõ điều kiện thị trường phù hợp.
7. **Kiểm tra lại trên mẫu ngoài tập huấn luyện** trước khi dùng thật; không tối ưu quá khứ rồi kỳ vọng lặp lại y nguyên.

---

## 7. Kết luận ưu tiên

- Muốn **WR ≥60% với DD thấp:** tập trung phương pháp 1, 2, 4 (pullback OB/FVG, fade range, FVG fill), dùng RR 1.5–2.5, thêm TP từng phần.
- Muốn giữ **RR 3.5 như hiện tại:** chấp nhận WR thấp hơn, bắt buộc có kiểm soát DD bằng giới hạn slot, cooldown chuỗi thua, TP1 sớm và theo dõi equity.
- **Chỉ số chấp nhận được khi báo cáo:** `WR + RR trung bình + Expectancy R + Max DD% + chuỗi thua dài nhất + số lệnh mẫu`. Thiếu Max DD và chuỗi thua là chưa đủ để kết luận một phương pháp tốt.