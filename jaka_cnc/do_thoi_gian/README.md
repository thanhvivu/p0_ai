# Đo thời gian các khâu (kế hoạch)
Cú pháp theo manual V1.1 (App 1.7.2), không dùng V3.3.

Mục tiêu: biết thời gian thật của từng khâu để chọn phương án rút ngắn chu kỳ. Chưa sửa chương trình chính.

## Bước 0 – chọn cách in số ra log (không chuyển động, 1 phút)
Dán `test_in_so_ra_log.txt` vào chương trình `test` trên robot, chạy, chụp System Log.
- Khối A: `log_message(1,dt)` in số trực tiếp. Mong đợi: dt khoảng 150-170 ms.
- Khối C: `sprintf` dạng V1.1 (tham số ra: `n = sprintf(buf,fmt,dt)`, fmt khai báo trước).
- Khối B: `string_concat` (editor từng gạch đỏ; chỉ để xác nhận).
- Chương trình dừng ở dòng nào thì cách đó không dùng được. Báo lại kết quả.
- Nếu A, B, C đều lỗi: phương án dự phòng là ghi mốc vào mảng rồi in từng phần tử, hoặc quy đổi ra nhóm literal. Mình sẽ làm sau khi biết kết quả.

Sau đó chạy `test_chi_phi_lenh.txt` để biết `sleep(0.1)` thực tế dài bao nhiêu trên robot này.

## Bước 1 – bản đo (mình tạo sau bước 0)
Sao từ `jamaguchi_cnc36_jk.txt`, chèn mốc `get_system_clock` và in hiệu hai mốc. Không đổi logic hay chuyển động. Chỉ 1 dòng log mỗi khâu để không làm lệch số đo.

| Mốc | Đo gì | Nghi ngờ nào |
|---|---|---|
| M1 vòng quét `while(1)` | thời gian 1 vòng khi rảnh | sleep 0.1 |
| M2 DI17 bật → bắt đầu process kế | khoảng giữa các case | số vòng quét, sleep |
| M3 nhận DI process → bắt đầu chuyển động | độ trễ vào case | vòng quét, log |
| M4 mỗi đoạn MoveL/MoveJ (trước-sau lệnh) | thời gian chạy thật | tốc độ AI3, gia tốc, tol=0 |
| M5 bật DO kẹp/nhả → DI xác nhận | chờ CNC/PLC | máy, không phải robot |
| M6 tổng mỗi case 29/30/31/32, P1, P7, P8 | chu kỳ | tổng hợp |
| M7 nạp điểm JK_Teach | 14 lượt socket | chỉ khi đổi model |
| M8 khối thoát DI16 | 27 lệnh ghi DO | khi thoát |

## Cách chạy bản đo
1. Một chu trình đầy đủ P1 → P2/3/4 odd → P8 → even → P7, tốc độ AI3 ở mức sản xuất (ghi lại giá trị AI3).
2. Chạy 2-3 chu trình, gửi log.
3. Mình tổng hợp: bảng ms theo khâu, tách thời gian robot (chuyển động, vòng quét) khỏi thời gian chờ tín hiệu, rồi đề xuất phương án (bỏ sleep khi đổi trạng thái, blend, tăng gia tốc, giảm DO/log).

## Kết quả bước 0 (2026-12-25, robot thật 192.168.1.55)
- `sprintf` dạng V1.1 chạy: in `136.221`. `string_concat` cũng chạy: in `136.221000`. Cả hai dùng được để in số ra log.
- `sleep(0.1)` thực tế = 136 ms (không phải 160 ms như số đo trong skill, đo trên A12).

## Bước 1 – bản đo `jamaguchi_cnc36_jk_do.txt` (sinh bởi `tao_ban_do.py`)
Sao từ `jamaguchi_cnc36_jk.txt`, chỉ chèn mốc, không đổi logic hay chuyển động. 173 mốc, mỗi mốc 5 dòng:
`TM <nhãn> Lxxxx <ms>`, trong đó ms là thời gian từ mốc trước đến mốc này. Thời gian của chính lệnh log không tính vào mốc kế (đọc lại đồng hồ sau khi log). Số Lxxxx là số dòng trong `jamaguchi_cnc36_jk.txt`.
- `MVJ/MVL <điểm>`: sau mỗi lệnh chuyển động có tol = 0 (87 mốc). Số ms = thời gian chuyển động cộng log/IO nằm giữa hai mốc. 8 lệnh tol khác 0 không chèn mốc để không ngắt blend.
- `WAIT diNN` / `WAIT_INPUT diNN`: sau mỗi vòng chờ DI (33 mốc), đó là thời gian chờ tín hiệu xác nhận.
- `SELECT`: PLC chọn process/case; ms = thời gian từ mốc trước (thường DI17 tắt) đến lúc chương trình nhận lệnh, đó là phần chờ PLC cộng vòng quét.
- `DI17_ON`: DI17 bật, chương trình trả case. `CASE_DONE`: robot xong case và giữ DO chờ DI17.

Cách chạy: nạp file này vào robot (không cần sửa gì), chạy 2-3 chu trình đầy đủ ở tốc độ sản xuất, ghi giá trị AI3, xuất System Log (Export) gửi mình. Log nhiều dòng hơn bình thường nên nhớ xuất đủ trang.
Việc cần biết: bản đo thêm khoảng 5 lệnh mỗi mốc, nhưng chi phí chỉ nằm ở lệnh log và `string_concat`, đã loại khỏi số đo kế tiếp. Tổng chu kỳ bản đo chậm hơn bản thường một chút.
