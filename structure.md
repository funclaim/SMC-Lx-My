# Cấu trúc thị trường SMC / ICT — Cách xác định các phần quan trọng

> Tài liệu thuần nhận diện cấu trúc. Đọc theo thứ tự: **khung thời gian → swing → trend → phá cấu trúc → thanh khoản → vùng giá → điểm quan tâm (POI)**. Mỗi phần đều nêu cách xác định định lượng và vai trò trong quyết định entry (tham chiếu `entry.md`).

---

## 1. Phân cấp khung thời gian (Hierarchy)

| Khung | Vai trò | Câu hỏi cần trả lời |
|---|---|---|
| **HTF — 4H** | Định hướng: xu hướng, BOS, vùng POI, premium/discount | Đang tăng, giảm hay đi ngang? Giá đã chạm vùng quan trọng chưa? |
| **LTF — 15M** | Thực thi: sweep, CHoCH, OB/FVG, entry/SL/TP | Tại đâu vào lệnh, SL ở đâu, TP ở đâu? |

**Nguyên tắc:** Lệnh LTF chỉ được phép thuận xu hướng HTF. HTF NEUTRAL hoặc chưa có BOS → không xét entry.

---

## 2. Swing High / Swing Low — khối xây dựng cấu trúc

| Thành phần | Định nghĩa | Cách xác định |
|---|---|---|
| **Swing High (đỉnh)** | Nến có giá cao nhất trong một khoảng đối xứng quanh nó | Lấy cửa sổ `2×size+1` nến; đỉnh = nến có high bằng max của cửa sổ đó. HTF dùng size 10 (cửa sổ 21 nến); LTF dùng size 2 (cửa sổ 5 nến) |
| **Swing Low (đáy)** | Nến có giá thấp nhất trong cửa sổ đối xứng | Tương tự với low = min cửa sổ |
| **Swing đã xác nhận** | Đỉnh/đáy đủ nến hai bên để khẳng định | Loại bỏ `size` nến cuối cùng chưa đóng đủ hai bên khi đánh giá trend |

**Lưu ý bẫy:** một nến cao nhất trong vài nến không phải swing; phải có nến trái và phải thấp hơn. Swing chưa xác nhận ở cuối chuỗi dễ tạo tín hiệu giả.

---

## 3. Xu hướng và các đỉnh/đáy nối tiếp

### 3.1 Ba trạng thái cấu trúc

| Trạng thái | Quan hệ đỉnh–đáy | Dấu hiệu giá đóng cửa |
|---|---|---|
| **BULLISH (tăng)** | Higher High + Higher Low (đỉnh cao hơn, đáy cao hơn) | Đóng qua swing high gần nhất = BOS tăng |
| **BEARISH (giảm)** | Lower High + Lower Low (đỉnh thấp hơn, đáy thấp hơn) | Đóng qua swing low gần nhất = BOS giảm |
| **NEUTRAL (ngang)** | Đỉnh/đáy không nâng cũng không hạ; EQH/EQL | Giá dao động trong range, không đóng qua swing tham chiếu |

### 3.2 Protect High / Protect Low (mức được bảo vệ)

| Khái niệm | Định nghĩa | Vai trò |
|---|---|---|
| **Protect High** | Đỉnh swing gần nhất của xu hướng tăng, chưa bị đóng thủng | Ranh giới trên: giữ trên = cấu trúc tăng còn sống; đóng thủng = cảnh báo đảo |
| **Protect Low** | Đáy swing gần nhất của xu hướng giảm, chưa bị đóng vượt | Ranh giới dưới: giữ dưới = cấu trúc giảm còn sống; đóng vượt = cảnh báo đảo |
| **Invalidation (phá vỡ kịch bản)** | Giá đóng ngược qua protect level theo hướng trái ý tưởng | Đặt SL và hủy giả thuyết giao dịch tại đây |

**Cách xác định:** lấy swing high/low **gần nhất** còn nguyên sau khi đã loại các swing bị phá; không lấy đỉnh/đáy quá xa trong quá khứ.

---

## 4. Phá cấu trúc — BOS và CHoCH

### 4.1 BOS (Break of Structure) — phá theo hướng trend

| Tiêu chí | Nội dung |
|---|---|
| Ý nghĩa | Xác nhận xu hướng tiếp diễn; phe chính quyền đang kiểm soát |
| Điều kiện | Giá **đóng nến** vượt protect high (tăng) hoặc protect low (giảm) |
| Phân loại | BOS tăng trong uptrend; BOS giảm trong downtrend |
| Vai trò | Cổng bắt buộc: HTF có BOS mới được xét entry thuận trend |
| Sau BOS | Protect level cũ chuyển thành thanh khoản/hỗ trợ–kháng cự; chờ hồi về POI để vào |

### 4.2 CHoCH (Change of Character) — đảo tính chất sớm

| Tiêu chí | Nội dung |
|---|---|
| Ý nghĩa | Dấu hiệu đầu tiên xu hướng cũ suy yếu; thường là tín hiệu vào ngược hoặc cảnh báo thoát lệnh |
| Điều kiện | Uptrend: đóng thủng protect low gần nhất; Downtrend: đóng vượt protect high gần nhất |
| Kèm xác nhận | Nến phá có volume ≥ 1.5 × trung bình 20 nến trước; CHoCH xảy ra trong ≤ 12 nến sau cú quét thanh khoản |
| Vai trò | Cơ sở cho entry ngược chiều (B1, B2 trong `entry.md`) |
| Phân biệt với BOS | BOS đi **thuận** cấu trúc đang có; CHoCH đi **ngược** cấu trúc đang có |

### 4.3 Bảng đối chiếu nhanh

| Dấu hiệu | BOS | CHoCH |
|---|---|---|
| Hướng so với trend | Thuận | Ngược |
| Thông báo | Trend tiếp diễn | Trend có thể đảo |
| Hành động | Chờ hồi POI vào thuận trend | Chuẩn bị entry ngược sau sweep |
| SL tham chiếu | Protect level bên trái | Cực trị sweep gần nhất |

---

## 5. Thanh khoản (Liquidity) và quét thanh khoản (Sweep)

### 5.1 Phân loại thanh khoản

| Loại | Nằm ở đâu | Chứa lệnh gì |
|---|---|---|
| **Buy-side liquidity** | Phía trên các swing high / EQH | Lệnh dừng lệnh của lệnh bán và lệnh mua chờ phá đỉnh |
| **Sell-side liquidity** | Phía dưới các swing low / EQL | Lệnh dừng lệnh của lệnh mua và lệnh bán chờ phá đáy |
| **Thanh khoản chưa bị quét** | Swing chưa bị giá đóng thủng kể từ lúc hình thành | Mục tiêu TP tự nhiên của lệnh thuận |
| **Thanh khoản đã bị quét** | Swing đã bị vượt qua | Không còn là mục tiêu; thường trở thành OB/breaker |

### 5.2 Sweep (quét) — điều kiện nhận diện

| Yếu tố | Cách xác định |
|---|---|
| Mức tham chiếu | Hai swing gần nhất cùng phía; SHORT lấy max(h1,h2), LONG lấy min(l1,l2) |
| Cú quét | SHORT: nến gần nhất cao hơn mức tham chiếu; LONG: thấp hơn mức tham chiếu |
| Không mở rộng sau quét | Sau nến quét, giá không tiếp tục vượt cực trị; SHORT giữ cao nhất sau quét ≤ đỉnh quét; LONG giữ thấp nhất ≥ đáy quét |
| Kèm CHoCH | Trong ≤ 12 nến, giá đóng qua swing đối diện |
| Xác nhận lực | Nến CHoCH volume ≥ 1.5 × TB20 |
| EQH/EQL | Hai swing lệch nhau ≤ 0.16 × ATR → vùng tích lũy, thanh khoản dày, khả năng quét cao |

**Bẫy cần tránh:** quét mà giá mở rộng tiếp theo thì là BOS thật, không phải sweep đảo chiều.

---

## 6. Vùng giá: Premium, Discount, Equilibrium

| Vùng | Xác định | Dùng cho |
|---|---|---|
| **Equilibrium (EQ / mid-range)** | Trung bình swing high và swing low gần nhất của khung lớn | Đường phân chia range |
| **Discount** | Phần dưới equilibrium | Chỉ ưu tiên LONG tại đây |
| **Premium** | Phần trên equilibrium | Chỉ ưu tiên SHORT tại đây |
| **Range cân bằng** | Giá dao động giữa hai swing chưa phá; EQH phía trên, EQL phía dưới | Tìm sweep + CHoCH ngược; không bắt trend |

**Quy tắc entry:** LONG dưới mid-range, SHORT trên mid-range; entry ngược vùng bị trừ điểm trong checklist và không khuyến nghị.

---

## 7. Điểm quan tâm (POI) — nơi giá có thể phản ứng

### 7.1 Order Block (OB)

| Tiêu chí | Nội dung |
|---|---|
| Định nghĩa | Nến đối chiều cuối cùng trước một cú phá cấu trúc (BOS/CHoCH) |
| Cách xác định | SHORT: nến tăng trước cú giảm phá; LONG: nến giảm trước cú tăng phá |
| Kèm theo | Thường đi kèm FVG; kích thước FVG ≥ 0.15 × ATR mới đủ điều kiện ứng viên |
| Vai trò | Vùng đặt lệnh chờ (entry limit); SL nằm ngoài cực trị quét |

### 7.2 Fair Value Gap (FVG)

| Tiêu chí | Nội dung |
|---|---|
| Định nghĩa | Khoảng trống giữa 3 nến: nến 1 và nến 3 không chạm nhau, giá đi quá nhanh |
| Cách xác định | SHORT: đáy nến 1 cao hơn đỉnh nến 3; LONG: đáy nến 3 cao hơn đỉnh nến 1 |
| Ngưỡng chất lượng | ≥ 0.15 × ATR là ứng viên; ≥ 0.4 × ATR là FVG mạnh (điểm tối đa) |
| Phản ứng | Râu chạm ≥ 50% FVG và đóng đúng mép → tín hiệu vào; đóng xuyên mép đối diện → từ chối, không vào |

### 7.3 POI 4H còn nguyên (untouched) — điều kiện chạm giá

| Bước xác định | Nội dung |
|---|---|
| Tìm FVG trên HTF | Đúng quy tắc 3 nến ở mục 7.2 |
| Kiểm tra chưa phá | Không có giá đóng cửa vượt qua biên vùng kể từ hình thành (dùng tích lũy min/max các close sau đó) |
| Kiểm tra giá đã chạm | Phạm vi giá của các nến LTF gần nhất (13 nến 15M) phủ lên vùng POI: thấp nhất dưới biên trên và cao nhất trên biên dưới |
| Kết luận | `touched_poi = True` mới cho phép xuống LTF tìm entry |

### 7.4 Các POI nâng cao (tham khảo, chưa tích hợp)

- **Breaker Block:** OB cũ bị phá ngược, hồi lại là cơ hội tiếp diễn.
- **Mitigation Block:** vùng cũ giá thiếu cân bằng, được quay lại lấp.
- **Multi-timeframe POI:** OB 4H trùng FVG 15M là vùng chất lượng cao nhất.

---

## 8. Quy trình đọc cấu trúc tuần tự (checklist quan sát)

| Bước | Câu hỏi kiểm tra | Kết quả mong muốn |
|---|---|---|
| 1 | Dữ liệu đủ chưa? HTF ≥ ~25 nến, LTF ≥ 60 nến | Bỏ qua nếu thiếu |
| 2 | Xu hướng HTF là gì: BULLISH / BEARISH / NEUTRAL? | NEUTRAL → dừng |
| 3 | Có BOS đóng qua protect level chưa? | Không có → dừng |
| 4 | POI 4H còn nguyên và giá 13 nến LTF gần nhất đã chạm chưa? | Chưa chạm → dừng |
| 5 | LTF có sweep swing tham chiếu không? Quét có mở rộng không? | Có quét giả (mở rộng tiếp) → không trap |
| 6 | CHoCH trong ≤ 12 nến sau quét, volume đủ lớn? | Không đủ → dừng |
| 7 | OB/FVG đủ rộng (≥ 0.15 × ATR), entry đúng discount/premium? | Sai vùng → giảm điểm, dễ rớt dưới ngưỡng |
| 8 | Tính Entry / SL / TP; RR ≥ 3.5; điểm ≥ 75? | Không đạt → không đặt lệnh |
| 9 | Slot còn trống theo nhóm Crypto/Forex, chưa trùng coin? | Đủ slot → bỏ qua |

---

## 9. Bảng tổng hợp thành phần — định lượng — vai trò

| Thành phần | Cách xác định chính | Thông số định lượng | Vai trò chính |
|---|---|---|---|
| Swing High/Low | Cực trị trong cửa sổ `2×size+1`, loại bỏ nến cuối chưa xác nhận | HTF size 10; LTF size 2 | Khung tham chiếu trend và thanh khoản |
| Protect High/Low | Swing gần nhất còn nguyên sau các cú phá | Không bị đóng qua kể từ hình thành | Invalidation, tham chiếu SL |
| BOS | Đóng qua protect level thuận trend | Đóng nến (close), không dùng râu | Xác nhận trend; mở cổng entry |
| CHoCH | Đóng qua protect level ngược trend | Volume ≥ 1.5×TB20; ≤ 12 nến sau sweep | Tín hiệu đảo; entry ngược |
| Sweep | Quét qua swing tham chiếu rồi không mở rộng | SHORT `max(i,i+1) > max(h1,h2)`; LONG đối xứng | Điều kiện trap entry |
| EQH/EQL | Hai swing gần nhau lệch nhỏ | ≤ 0.16 × ATR | Vùng tích lũy, thanh khoản dày |
| Buy/Sell-side liquidity | Swing trên/dưới chưa bị quét | Kiểm tra suffix min/max các close sau nến | Mục tiêu TP |
| Premium/Discount | So entry với mid-range 4H | `mid = (hs[-1]+ls[-1])/2` | Bộ lọc chất lượng entry |
| OB | Nến đối chiều cuối trước phá | Kèm FVG ≥ 0.15 × ATR | Vùng entry limit |
| FVG | Khoảng trống 3 nến | ≥ 0.15 × ATR; mạnh ≥ 0.4 × ATR | Vùng entry, điểm số LTF |
| POI 4H untouched | FVG chưa phá + giá gần chạm | Chạm trong 13 nến LTF gần nhất | Điều kiện cần để xuống LTF |
| RR | Tỷ lệ lời/rủi ro thực tế | ≥ 3.5 mới giữ lệnh | Lọc chất lượng cuối |
| Checklist điểm | Tổng hợp 3 nhóm HTF/LTF/Setup | ≥ 75 / 100 | Ngưỡng chấp nhận lệnh |

---

## 10. Mối liên hệ cấu trúc → entry

| Cấu trúc quan sát được | Entry tương ứng (xem `entry.md`) |
|---|---|
| BULLISH BOS + hồi OB/FVG trong discount | B3 BOS continuation; A1 OB Sweep; A2 FVG fill |
| BEARISH BOS + quét EQH + CHoCH giảm | A3 EQH Sweep; B1 CHoCH + FVG reaction; B2 Liquidity trap |
| Range EQH/EQL, quét hai phía | A3; B2 sau CHoCH xác nhận |
| Giá chưa chạm POI / HTF NEUTRAL / chưa BOS | Không entry |
| Entry đúng premium–discount nhưng RR thấp | Không đặt lệnh dù cấu trúc đẹp |