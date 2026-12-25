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
