# Next Train

Game kinh dị góc nhìn thứ nhất ở ga tàu điện ngầm, chạy trên trình duyệt (three.js). 20 chuyến tàu, chơi một mình hoặc 2 đến 5 người.

- `index.html`, `js/`: game. Không cần build.
- `js/cauhinh.js`: URL và khóa publishable của Supabase (khóa công khai). Không đặt khóa secret vào đây.
- `js/supa.js`: chơi chung qua Supabase Realtime (broadcast), không dùng bảng dữ liệu.
- `hinh*.bin`, `nv/`, `canh/`, `am/`: mô hình, ảnh bề mặt, ánh sáng, âm thanh.
- `nguon/`: mã Python dựng nhân vật, ga, tàu bằng Blender (bpy). Không đưa lên web.

Chạy thử trên máy: `python3 -m http.server` rồi mở http://localhost:8000

Nguồn mở đã dùng: three.js (MIT), supabase-js (MIT), lưới cơ thể MakeHuman (CC0), font Google (OFL).
