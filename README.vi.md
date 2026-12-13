# AirPrint Linux (Armbian / Raspberry Pi / Debian / Ubuntu)

**Ngôn ngữ:** [English](README.md) | **Tiếng Việt**

Biến mọi bo mạch **Armbian** (TV Box Amlogic S905W/S905X/S905X3, Rockchip RK3318/RK3566, Allwinner H3/H6, Orange Pi, NanoPi, Banana Pi...), **Raspberry Pi**, hoặc máy tính **Debian / Ubuntu** (`arm64`, `armhf`, `amd64`) thành **Trạm in không dây đa máy in AirPrint / IPP** hoàn chỉnh.

Tích hợp trọn bộ **CUPS + Avahi AirPrint/mDNS**, **tự động nhận máy in USB Plug-and-Play (`udev`)**, **Quét tài liệu SANE + AirScan (`eSCL`) + Photocopy 1 chạm**, **kho driver mã nguồn mở đa hãng** (Canon CAPT, HP `foo2zjs`/`hpijs`, Brother `brlaser`, Samsung/Xerox `SpliX`, Epson `ESC/P-R`, `Gutenprint`, Brother `P-Touch`/`QL`, `DYMO`, `IPP Everywhere`, `Raw Queue`), **giao diện Web `Obsidian Cyber Glass` song ngữ Anh / Việt (mặc định tiếng Anh)** siêu nhẹ trên cổng `:8088` và tùy chọn **cầu nối USB Printer Gadget (`g_printer`)** cho phép **vừa in không dây Wi-Fi/AirPrint vừa cắm cáp USB in trực tiếp từ PC**.

- **Phát triển & tùy biến:** [Vũ Tuyển](https://www.facebook.com/TWFyaW9uMDAx)
- **Phiên bản:** `13/12/2026-2`
- **Giấy phép:** GNU GPL-3.0-or-later ([LICENSE](LICENSE))
- **Phiên bản vi điều khiển siêu gọn trên ESP32-S3 N16R8 (không cần Linux):** https://github.com/marion001/ESP32s3_N16R8-AirPrint

```text
  iOS / macOS / Windows / Android / Trình duyệt / POS    Cáp USB trực tiếp từ PC (Tùy chọn)
                 │  Wi-Fi / LAN (mDNS + IPP :631 + RAW :9100+ + Web :8088)    │
                 ▼                                                            ▼
      ┌────────────────────────────────────────────────────────────────────────────┐
      │               Bo mạch Armbian / Raspberry Pi / Linux                       │
      │  • Web UI Obsidian Cyber Glass (:8088, Python 3 chuẩn, ~15 MB RAM)         │
      │  • CUPS 2.4+ Hàng đợi in (:631) + RAW TCP 9100+ Bridge + Avahi AirPrint    │
      │  • Driver mã nguồn mở: captdriver, foo2zjs, brlaser, splix, ...            │
      │  • Tùy chọn USB OTG Gadget (/dev/g_printer0 → hàng đợi CUPS lp)            │
      └────────────────────────────────────────────────────────────────────────────┘
                 │  Cổng USB Host (cắm 1–4+ máy in hoặc qua USB Hub)
                 ▼
      Canon LBP2900 / HP P1102 / Brother HL / Epson / Máy in tem nhiệt
```

---

## Tính năng nổi bật

- **Đa nền tảng & siêu nhẹ (`Architecture: all`):** Backend viết hoàn toàn bằng **Python 3 thư viện chuẩn** (~15 MB RAM, không cần Node.js hay cài gói `pip`; tương thích hoàn toàn Python 3.10–3.13 kể cả Debian Trixie).
- **Quản lý nhiều máy in USB cùng lúc:** Cắm đồng thời 2–4 máy in (hoặc mở rộng qua USB Hub có nguồn) vào chung một cục Armbian và chia sẻ đồng thời qua AirPrint, IPP (`:631`) và **RAW TCP `9100+`**.
- **Tích hợp cầu nối RAW TCP `9100+` đa máy in (JetDirect / AppSocket) ghim cổng cố định:** Tự động gán và **ghim cố định** cổng **`9100`, `9101`, `9102`...** theo từng máy in vào `/var/lib/airprint-linux/raw9100_ports.json` (đảm bảo Windows / KiotViet / Sapo **không bao giờ bị nhảy số cổng** khi khởi động lại, đổi tên hay đổi máy mặc định), tự quảng bá Avahi `_pdl-datastream._tcp` kèm nút **`Chép 9100`** ngay trên từng thẻ máy in. Mọi lệnh in đều đi qua hàng đợi CUPS (`-o raw` cho luồng gốc hãng/nhiệt/PCL/PS, tự dựng hình cho luồng `%PDF-`) nên **không bao giờ tranh chấp cổng USB với AirPrint** và hiển thị trực tiếp trong lịch sử Web UI (bật/tắt 1 chạm ở tab Hệ thống hoặc `AIRPRINT_RAW9100=1/0`).
- **Tự động nhận máy in USB Plug-and-Play (`udev`):** Cắm cáp USB bất kỳ máy in nào vào board, luật `99-airprint-usb-autopnp.rules` + `auto-add-usb-printer.py` sẽ tự quét `lpinfo`, chấm điểm chọn đúng driver PPD chuẩn nhất (`captdriver`, `foo2zjs`, `brlaser`, `splix`, `gutenprint`, `ptouch`, `dymo`, `everywhere`, `raw`) rồi tự tạo hàng đợi CUPS + phát AirPrint ngay mà không cần thao tác tay (có thể bật/tắt bằng nút trên Web UI hoặc `AIRPRINT_AUTO_ADD=1/0`).
- **Quét tài liệu không dây & Photocopy 1 chạm (SANE + AirScan eSCL):**
  - Quét trực tiếp từ mọi máy scan / máy in đa năng USB & mạng được **SANE** hỗ trợ (`sane-utils` + `sane-airscan`) sang **JPEG, PNG hoặc PDF** ở `75 / 150 / 300 / 600 DPI` (Màu / Thang xám / Đen trắng, mặt kính hoặc khay ADF).
  - **Photocopy 1 chạm:** quét xong tự động gửi thẳng ra máy in đích theo số bản chọn sẵn.
  - **Tích hợp máy chủ AirScan (eSCL)** tại `http://<IP-Armbian>:8088/eSCL` và phát quảng bá Avahi `_uscan._tcp` để **macOS Image Capture, Windows Scan, Mopria/iOS** tự thấy và quét không dây.
- **Giao diện Web `Obsidian Cyber Glass` song ngữ (`EN | VI`, mặc định Tiếng Anh) trên cổng riêng `:8088`** *(đẩy trạng thái thời gian thực qua **SSE `/events`** + bộ đệm `<5 ms`; không đụng `apache2:80`, `nginx:80` hay dịch vụ `:5000`)*:
  - Kéo thả tệp **PDF, JPG, PNG, WebP, TXT** để in trực tiếp với **29 khổ giấy chuẩn thị trường kèm kích thước `mm`** (`A4`, `A5`, `A6`, `A3`, `B5 JIS/ISO`, `B4`, `B6`, `US Letter`, `Legal`, `Folio/F4`, `Executive`, `Statement`, Ảnh `10×15` / `13×18 cm`, Bưu thiếp, Phong bì `DL/C5/C6/#10/Monarch`, Tem vận đơn `100×150 / 100×100 / 75×100 / 50×30 mm`, Bill nhiệt `K80 / K58`) — đồng thời cấu hình sẵn CUPS `ReadyPaperSizes` để điện thoại iOS/Android hiển thị đầy đủ các khổ giấy khi in AirPrint.
  - Tùy chỉnh đầy đủ: chọn máy in, số bản in, **in 2 mặt tự động hoặc thủ công (Tất cả / Trang lẻ / Trang chẵn / Đảo ngược)**, **ghép nhiều trang (N-up 1 / 2 / 4 / 6 / 9 trang/tờ)**, hướng giấy, màu/đen trắng.
  - **Cảnh báo lỗi phần cứng máy in trực tiếp:** Tự động phát hiện **Tắt nguồn / Rút cáp USB** qua `/sys/bus/usb/devices` cho **mọi hãng máy in USB**, phân loại chuẩn CUPS IPP `Alerts:` (Kẹt giấy, Hết giấy, Nắp máy đang mở, Thiếu hộp mực, Sắp hết mực, Lỗi lệnh in), và đọc trực tiếp cảm biến phần cứng `GetExtendedStatus` qua `libusb` lúc rảnh cho dòng **Canon CAPT** (`LBP2900/3000/3010/6000`).
  - **Hàng đợi & Lịch sử lệnh in chi tiết:** Hiển thị rõ **tên tài liệu in** (`PDF`, `JPEG`, `Trang thử`…), dung lượng gọn (`KB`/`MB`), xếp lệnh mới nhất lên đầu và phân biệt rõ **Đang xử lý / Hoàn tất / Đã hủy / Lỗi in**.
  - **Ghép 2 mặt thẻ CCCD/CMND (`85.6 × 54 mm` chuẩn ID-1):** tải ảnh mặt trước & mặt sau, tự dàn đúng kích thước thật trên tờ A4 ngay trên trình duyệt rồi in 1 chạm.
  - **Tab `Nhật ký (Logs)` chuyên biệt:** Xem trực tiếp `CUPS error_log`, nhật ký dịch vụ `systemd`, sự kiện USB nhân Linux (`dmesg`), bật/tắt `CUPS Debug`, tải báo cáo `.txt` và bấm **Reset USB máy in** 1 chạm.
  - **Tab `Mật khẩu` & khôi phục dòng lệnh (`airprint-passwd`):** Bật/tắt bảo vệ Web UI chỉ cần nhập mật khẩu (có ô tích ẩn/hiện mật khẩu, băm `PBKDF2-HMAC-SHA256`, cookie `HttpOnly`, Mã khôi phục 12 ký tự và lệnh `sudo airprint-passwd show / set / disable`) — in AirPrint (`:631`) và quét AirScan (`/eSCL`) vẫn hoạt động bình thường.
  - **Tab `Cập nhật` trực tuyến từ GitHub (`version.json`):** Tự kiểm tra `marion001/AirPrint-Linux-Server` mỗi 12 giờ (hoặc bấm kiểm tra/cập nhật ngay) để tải mã máy in mới, script và Web UI mà vẫn giữ nguyên toàn bộ máy in CUPS & cấu hình mật khẩu (`AIRPRINT_AUTO_UPDATE=1/0`).
- **Tùy chọn vừa in Wi-Fi vừa in USB trực tiếp (`g_printer`):** Trên các bo mạch có cổng USB OTG hỗ trợ Device Mode (`/sys/class/udc/*` như TV Box Amlogic S905W, Orange Pi Zero 2W/3/PC, Raspberry Pi Zero/4), bật `airprint-usb-gadget` sẽ biến cổng OTG thành **máy in USB ảo cắm thẳng sang PC**, gom lệnh in từ USB PC và từ Wi-Fi AirPrint vào chung một hàng đợi CUPS an toàn, không tranh chấp cáp.

---

## Phần cứng & hệ điều hành được hỗ trợ

| Hạng mục | Hỗ trợ |
|---|---|
| **Kiến trúc CPU** | `arm64` (aarch64), `armhf` (armv7l), `amd64` (x86_64) |
| **Bo mạch nhúng (SBC)** | Armbian TV Box (Amlogic S905W/S905X/S905X3, Rockchip RK3318/RK3328/RK3566, Allwinner H3/H6/H616), Orange Pi, NanoPi, Banana Pi, Raspberry Pi (Zero 2W / 3 / 4 / 5) |
| **Hệ điều hành Linux** | Armbian (Bookworm / Trixie / Noble), Raspberry Pi OS, Debian 11/12/13, Ubuntu 20.04/22.04/24.04+ |
| **Container** | Docker & Docker Compose (CasaOS, Portainer, Proxmox LXC/VM, OpenMediaVault, NAS) |

---

## Toàn bộ danh sách thiết bị máy in được hỗ trợ hiện tại

Nhờ chạy đầy đủ hệ sinh thái bộ lọc CUPS gốc trên Linux, một bản cài đặt chuẩn của **AirPrint-Linux-Server** nạp sẵn **5.413+ hồ sơ driver máy in PPD** (`lpinfo -m | wc -l`) ngay sau khi cài (gồm 3.590 Gutenprint, 1.049 HPIJS/brlaser/SpliX/c2esp, 586 Epson ESC/P-R, 98 foo2zjs, 36 Brother P-Touch/QL, 25 DYMO, 14 Canon CARPS, 2 Canon CAPT + IPP Everywhere + Raw Queue + trợ lý Canon UFR II):

| Bộ Driver | Gói / Nguồn | Giao thức | Hãng & Các dòng máy in hỗ trợ tiêu biểu |
|---|---|---|---|
| **Canon CAPT (`captdriver`)** | Tự biên dịch chuẩn CPU từ `ValdikSS/captdriver` (nhánh `val` — hỗ trợ streaming ảnh lớn + báo lỗi kẹt giấy) + tự động vá lỗi race condition CUPS USB backend (`cups#1461` trên CUPS < 2.4.17) | CAPT / Hi-SCoA | **Canon Laser Shot / i-SENSYS:** `LBP2900`, `LBP2900B`, `LBP3000`, `LBP3010`, `LBP3018`, `LBP3050`, `LBP6000` |
| **Canon CARPS (`carps-cups`)** | Tự biên dịch chuẩn CPU từ `ondrej-zary/carps-cups` (`rastertocarps` + PPD) | CARPS v1 (GPL-2.0) | **Canon imageCLASS / LaserBase:** `MF3110`, `MF3220`, `MF3240`, `MF5630`, `MF5650`, `MF5730`, `MF5750`, `MF5770`, `D320`, `D340`, `D383`, `PC-D320/D340` |
| **Canon UFR II / UFRII LT (`cnrdrvcups-ufr2`)** | Gói `.deb` chính hãng Canon Linux (`arm64` / `amd64`) qua [`install-canon-ufrii.sh`](scripts/install-canon-ufrii.sh) + SANE `sane-pixma` | UFR II / UFRII LT / CARPS2 | **Canon imageCLASS / i-SENSYS:** **`MF4122` (`04a9:26a3`, quét chạy sẵn ngay qua SANE `pixma`)**, `MF4120/4140/4150`, `MF3010`, `MF4410/4450`, `MF4720`, `MF244dw`, `LBP6030`, `LBP6230dn`, `LBP151dw` |
| **HP ZjStream / XQX / QPDL / LAVA (`foo2zjs`)** | `printer-driver-foo2zjs` | ZjStream, XQX, QPDL, LAVA, HBPL, HiPERC | **HP LaserJet:** `1000`, `1005`, `1018`, `1020`, `P1005`, `P1006`, `P1007`, `P1008`, `P1505`, `M1005`, `M1120`, **`P1102`**, **`P1102w`**, `P1566`, `P1606dn`, `M1132`, `M1212nf`, `CP1025`, `CP1025nw`, `M12a` · **Konica Minolta** `magicolor 2300/2430/2530` · **Oki** `C301/C310/C510` · **Ricoh** `SP 100/112/200` · **Lexmark** `C500` · **Xerox** `Phaser 6110/6115` |
| **Brother Laser GDI (`brlaser`)** | `printer-driver-brlaser` | Brother PJL / RLE | **Brother Laser đơn sắc:** `HL-1110/1111/1112`, `HL-1200/1201/1210W`, `HL-2030/2140/2240D/2270DW`, `HL-L2300D/L2320D/L2321D/L2340DW/L2360D`, `DCP-1510/1600/1601/1610W/7030/7055/7065DN/L2500D/L2520D/L2540DW`, `MFC-7360N/7860DW/L2700DW` |
| **Samsung / Xerox / Dell / Toshiba (`SpliX`)** | `printer-driver-splix` | SPL2 / SPLc / QPDL | **Samsung:** `ML-1510/1520/1610/1630/1640/1660/1665/1670/1710/1740/1860/1865/2010/2150/2160/2165/2250/2510/2525/2580/2850/3050`, `SL-M2020/M2070`, `SCX-3200/3400/4200/4300/4500/4600`, `CLP-300/310/315/320/325/360/600` · **Xerox Phaser:** `3117/3122/3124/3140/3150/3160/6110` · **Dell** `1100/1110` · **Toshiba** `e-STUDIO 180S` |
| **HP phun & văn phòng (`HPIJS` / HPLIP)** | `printer-driver-hpijs` | PCL 3 GUI / PCL 5 / Lidil | **HP** `DeskJet`, `OfficeJet`, `Photosmart`, `ENVY`, `Ink Tank`, `Smart Tank`, `LaserJet` (hàng trăm mã máy văn phòng & gia đình) |
| **Gutenprint (`gutenprint`)** | `printer-driver-gutenprint` | BJL/BJRaster, ESC/P, PCL, Dye-Sub | **Canon PIXMA** (`MG/MP/MX/iP/E/TS/G`), **Epson** Stylus / WorkForce / **máy in kim `LQ` 24 kim**, **HP** PCL, **Lexmark**, **Olympus**, **Sony**, **DNP**, **Shinko** |
| **Epson phun màu (`ESC/P-R`)** | `printer-driver-escpr` | ESC/P-R | **Epson** `EcoTank L110/L120/L130/L210/L220/L310/L360/L380/L805/L1300/L1800/L3110/L3150/L3210/L3250`, `Expression`, `WorkForce` |
| **Brother in nhãn (`P-Touch` / `QL`)** | `printer-driver-ptouch` | Brother PTCBP / Raster | **Brother** `QL-500/550/570/580N/600/700/710W/720NW/800/810W/820NWB`, `PT-P700/P750W/2430PC/1230PC` |
| **DYMO in nhãn (`dymo`)** | `printer-driver-dymo` | DYMO Raster | **DYMO** `LabelWriter 300/310/320/330/400/450/4XL`, `LabelManager` |
| **Kodak (`c2esp`)** | `printer-driver-c2esp` | ESP / Kodak | **Kodak** `ESP`, `Hero`, `Office` |
| **Máy in chuẩn văn phòng / Driverless** | `cups-filters` (`everywhere` / `generic`) | IPP Everywhere, PCL 5/5e/6, PostScript, PDF | Mọi máy in USB/LAN hỗ trợ **IPP Everywhere / AirPrint / PCL5 / PostScript / BR-Script / KPDL** (HP, Brother, Kyocera, Ricoh, Xerox, Canon, Pantum, Lexmark) |
| **Máy in nhiệt hóa đơn & tem vận đơn** | CUPS `Raw Queue` hoặc PPD hãng | TSPL, ZPL, EPL2, CPCL, EZPL, ESC/POS | **Xprinter** (`XP-420B/470B/350B/80C/58IIH`), **Zebra** (`ZD220/GK420/LP2844`), **TSC**, **HPRT**, **Rongta**, **Gprinter**, **Godex**, **Epson TM-T82/T88** |

> **Lưu ý với Canon imageCLASS MF4122 (`04a9:26a3`) & các máy Canon UFR II / UFRII LT:**
> - **Chức năng Quét (Scan):** Đã hỗ trợ **sẵn ngay** qua SANE (`sane-pixma`) — cắm USB vào Armbian là quét & AirScan dùng ngay.
> - **Chức năng In (Print):** Tải gói chính hãng *Canon UFR II/UFRII LT Printer Driver for Linux* (`.tar.gz`, có sẵn `.deb` cho `arm64` & `amd64`) từ trang Canon Support rồi chạy 1 lệnh:
>   `sudo bash /opt/airprint-linux/scripts/install-canon-ufrii.sh /duong-dan/linux-UFRII-drv-*.tar.gz`
>
> **Lưu ý với HP LaserJet Pro P1102 / P1102w / P1566 / M1132:** Nếu máy mới xuất xưởng vẫn hiện ổ đĩa CD ảo (*HP Smart Install*) khi cắm USB, hãy cắm máy in vào máy tính Windows **1 lần duy nhất** và chạy công cụ chính hãng `SIUtility.exe` của HP để tắt Smart Install.
>
> **Lưu ý với nhóm HP XQX cần nạp firmware `.dl` (`1018`, `1020`, `P1005`, `P1006`, `P1007`, `P1008`, `P1505`):** Chạy lệnh `sudo getweb p1006` (thay `p1006` bằng đúng mã máy) 1 lần để `foo2zjs` tự động nạp firmware khi cắm cáp USB.

---

## Hướng dẫn cài đặt chi tiết (3 cách linh hoạt)

### Cách 1 — Cài 1 lệnh bằng `install.sh` *(Khuyên dùng cho Armbian / Raspberry Pi / Debian / Ubuntu)*

Tự động cài CUPS, Avahi AirPrint, toàn bộ kho driver đa hãng trong 1 lần gọi APT, tự biên dịch **`captdriver`** theo đúng kiến trúc CPU và kích hoạt dịch vụ `systemd`:

```bash
git clone https://github.com/marion001/AirPrint-Linux-Server.git
cd AirPrint-Linux-Server
sudo bash install.sh
```

**Biến môi trường tùy chọn:**
```bash
# Đổi cổng Web UI (mặc định: 8088)
sudo AIRPRINT_PORT=8090 bash install.sh

# Bỏ qua biên dịch Canon captdriver (cài nhanh hơn nếu không dùng Canon LBP CAPT)
sudo SKIP_CAPT=1 bash install.sh
```

### Cách 2 — Cài bằng gói `.deb` di động (`Architecture: all`)

Chỉ 1 tệp `.deb` duy nhất chạy được trên mọi máy `arm64`, `armhf`, `amd64`:

```bash
# 1. Cài gói .deb dựng sẵn trong thư mục dist/
sudo apt update
sudo apt install -y ./dist/airprint-linux_2026.12.13-2_all.deb

# 2. (Tùy chọn) Nếu dùng Canon LBP2900/3000/3010, cài thêm captdriver:
sudo bash /opt/airprint-linux/scripts/install-captdriver.sh
```

Tự đóng gói lại tệp `.deb` sau khi sửa code hoặc giao diện:
```bash
bash scripts/build-deb.sh
# Tệp xuất ra tại: dist/airprint-linux_<phiên-bản>_all.deb
```

### Cách 3 — Chạy bằng Docker / Docker Compose *(CasaOS / Portainer / Proxmox / NAS)*

Dùng `network_mode: host` (để Avahi phát quảng bá AirPrint mDNS trong mạng LAN) và ánh xạ trực tiếp `/dev/bus/usb`:

```bash
cd docker
docker compose up -d --build
```

Xem log hoặc dừng container:
```bash
docker compose logs -f
docker compose down
```

---

## Hướng dẫn vận hành & sử dụng hằng ngày

### 1. Truy cập giao diện quản trị

| Dịch vụ | Địa chỉ | Chức năng |
|---|---|---|
| **Web UI Obsidian (`EN \| VI`)** | `http://<IP-Armbian>:8088` | Quản lý máy in, Tự nhận USB, kéo thả in nhanh, **Quét tài liệu & Photocopy 1 chạm**, ghép CCCD, tài nguyên & log |
| **AirScan (eSCL)** | `http://<IP-Armbian>:8088/eSCL` | Máy chủ quét không dây qua Avahi `_uscan._tcp` cho macOS Image Capture, Windows Scan & Mopria |
| **CUPS Admin gốc** | `http://<IP-Armbian>:631` | Cấu hình nâng cao CUPS, đổi thông số mặc định PPD, quản trị hàng đợi gốc |

#### Tổng quan 8 Tab trên giao diện Web UI (`:8088`)

| Tab | Chức năng chính |
|---|---|
| **Máy in** | Thẻ máy in trực tiếp qua SSE (`/events`), cảnh báo lỗi phần cứng/rút USB, In trang thử, Đổi tên, Chép IPP, In nhanh 29 khổ giấy kèm `mm`, Lịch sử lệnh in rõ tên tệp mới nhất lên đầu |
| **Chẩn đoán** | Thay đổi kết nối USB và hàng đợi từ khi Web UI khởi động, kết quả in CUPS gần đây, chi tiết CAPT và theo dõi trang in thử |
| **Quét & Photo** | Quét tài liệu SANE (JPEG/PNG/PDF, 75–600 DPI), thư viện ảnh đã quét, Photocopy 1 chạm, địa chỉ AirScan `/eSCL` |
| **Thêm máy in** | Dò thủ công máy in USB/LAN (`lpinfo`), tìm kiếm chọn nhanh trong kho 5.413+ driver PPD |
| **Ghép CCCD** | Ghép 2 mặt CCCD/CMND (`85.6 × 54 mm`) đúng tỷ lệ thật trên khổ A4 ngay trên trình duyệt |
| **Hệ thống & OTG** | Theo dõi CPU/RAM/ổ đĩa, trạng thái dịch vụ `systemd`, bật/tắt tự nhận USB, cầu nối USB OTG (`g_printer`) & danh sách `lsusb` |
| **Nhật ký (Logs)** | Đọc trực tiếp `CUPS error_log`, nhật ký `systemd`, USB nhân Linux (`dmesg`), bật/tắt `CUPS Debug`, tải báo cáo `.txt`, nút **Reset USB máy in** 1 chạm |
| **Mật khẩu** | Bật/đổi/tắt khóa Web UI chỉ cần mật khẩu (có ô tích ẩn/hiện & nút **Đăng xuất** màu đỏ trên thanh đầu trang), Mã khôi phục 12 ký tự & hướng dẫn lệnh `airprint-passwd` |
| **Cập nhật** | Kiểm tra `version.json` trên GitHub, xem ghi chú bản mới, bật/tắt tự động kiểm tra 12 giờ & cập nhật trực tuyến 1 chạm |

### 2. Tự nhận máy in USB (Plug & Play) hoặc thêm thủ công

- **Tự động hoàn toàn (mặc định bật):** Chỉ cần cắm cáp USB máy in vào Armbian / Linux và bật nguồn — sau ~3 giây, `udev` tự gọi `auto-add-usb-printer.py` chọn đúng driver PPD tốt nhất (`CanonLBP-2900-3000.ppd`, `HP-LaserJet_Pro_P1102.ppd`, `brlaser`, `splix`...) và phát **AirPrint / IPP** ngay.
- **Thêm thủ công / máy in mạng:** Mở `http://<IP-Armbian>:8088` (chọn `VI` ở góc phải thanh tiêu đề nếu muốn tiếng Việt) → bấm **Thêm máy in** → **Quét thiết bị** → chọn thiết bị và driver PPD mong muốn → bấm **Thêm máy in & Chia sẻ AirPrint**.

### 3. In & Quét từ các thiết bị trong mạng

- **iPhone / iPad / macOS (AirPrint & AirScan):** Mở ảnh/PDF → **Chia sẻ → In** để in; mở **Image Capture / Printers & Scanners** trên macOS để quét không dây qua AirScan (`_uscan._tcp`).
- **Android (Mopria / Dịch vụ in mặc định):** Cài đặt → Thiết bị đã kết nối → In → Dịch vụ in mặc định tự tìm thấy máy in trong cùng mạng Wi-Fi.
- **Windows 10 / 11:** Bấm nút **Chép IPP** (`Copy IPP`) trên Web UI để sao chép `http://<IP-Armbian>:631/printers/<Ten_May_In>` → **Settings → Printers & scanners → Add manually → Select a shared printer by name** → dán đường dẫn IPP (dùng sẵn *Microsoft IPP Class Driver*).
- **Trình duyệt web (`EN | VI`):** Kéo thả trực tiếp tệp PDF/ảnh lên `http://<IP-Armbian>:8088` để in, hoặc mở tab **Quét & Photo** (`Scan & Copy`) để quét sang JPEG/PNG/PDF và bấm **Photocopy 1 chạm**.

### 4. Vừa in Wi-Fi vừa cắm USB trực tiếp sang PC (Cầu nối USB Printer Gadget `g_printer`)

Biến Android TV Box Armbian / Raspberry Pi thành **máy in USB ảo cắm trực tiếp vào PC**, trong khi vẫn phát **AirPrint / Wi-Fi** cho điện thoại trên cùng một máy in thật — mọi lệnh in đều đi chung qua hàng đợi CUPS an toàn, không cần rút cắm cáp hay mua bộ chia USB Switch.

#### Yêu cầu phần cứng & Cảnh báo an toàn nguồn +5V VBUS

> **CẢNH BÁO AN TOÀN QUAN TRỌNG (Khi dùng cáp USB-A 2 đầu đực):**
> Rất nhiều Android TV Box (Amlogic S905W/S905X, Rockchip, Allwinner) **cấp sẵn nguồn `+5V` ra cổng USB OTG** ngay cả khi đang cắm adapter 5V riêng. **KHÔNG cắm thẳng cáp USB-A 2 đầu đực 4 dây nguyên bản giữa TV Box đang có nguồn và máy tính PC** — hai nguồn 5V đấu chập vào nhau có thể làm sập nguồn, tự reset hoặc **cháy IC nguồn USB trên PC/Box**!
>
> **Cách làm cáp an toàn:** Dùng cáp USB-A 2 đầu đực **đã ngắt dây đỏ (`+5V`)** (hoặc dán một mẩu băng dính cách điện nhỏ che chân ngoài cùng `+5V` ở 1 đầu giắc USB-A) — chỉ giữ lại **3 dây `GND`, `D+`, `D-`**. Box vẫn dùng nguồn adapter 5V riêng của Box bình thường.

#### Hướng dẫn thiết lập từng bước

1. **Kiểm tra board có cổng OTG UDC không:**
   ```bash
   ls /sys/class/udc
   # Ví dụ trên TV Box Amlogic S905W: c9100000.usb
   ```
   *(Nếu trống nghĩa là board không có bộ điều khiển USB Device hoặc file DTB đang khóa cổng ở chế độ `host` cố định.)*
2. **Cắm đúng 2 cổng USB trên Android TV Box:**
   - **Cổng USB Host thường** → cắm vào **máy in thật** (Canon LBP2900, HP P1102...).
   - **Cổng USB OTG** *(thường là cổng dùng để cắm máy tính nạp ROM bằng USB Burning Tool)* → cắm **cáp 2 đầu đực đã ngắt dây đỏ `+5V`** sang **máy tính PC**.
3. **Bật cầu nối USB Gadget** ngay trên Web UI (**Hệ thống & OTG → Bật cầu nối USB Gadget**) hoặc qua dòng lệnh:
   ```bash
   sudo systemctl enable --now airprint-usb-gadget
   ls -l /dev/g_printer0
   ```
4. **Cài driver cho máy in USB ảo trên Windows (`AirPrint Linux USB Bridge`):**
   - **Chế độ A — `AIRPRINT_GADGET_RAW=0` *(Mặc định & Khuyên dùng cho Canon LBP2900 và mọi máy in CUPS)*:**
     - Windows sẽ nhận máy in USB mới trên cổng `USB001`.
     - Chọn driver PostScript có sẵn trong Windows (ví dụ: **Microsoft → MS Publisher Color Printer** hoặc **HP → HP LaserJet PostScript / Generic PostScript**).
     - Windows gửi PostScript qua USB → `usb_gadget_daemon.py` đẩy vào CUPS → CUPS dịch chuẩn sang Canon CAPT / HP / Brother và xếp hàng chung mượt mà với AirPrint Wi-Fi.
   - **Chế độ B — `AIRPRINT_GADGET_RAW=1` *(Tùy chọn chỉ dành cho máy in 1 chiều)*:**
     - Chuyển nút **Chế độ: Raw thẳng (`RAW=1`)** trên Web UI (hoặc sửa `/etc/default/airprint-linux`) nếu muốn cài thẳng driver gốc của hãng trên Windows cho các máy in **1 chiều** (HP P1102, Brother, máy in tem nhiệt). **Không dùng `RAW=1` cho Canon LBP2900** vì giao thức CAPT cần phản hồi 2 chiều qua CUPS.
5. **Cố định máy in đích cho cổng USB OTG (tùy chọn)** trong `/etc/default/airprint-linux`:
   ```ini
   AIRPRINT_GADGET_PRINTER=Canon_LBP2900
   AIRPRINT_GADGET_RAW=0
   ```

### 5. Quản lý dịch vụ & cấu hình hệ thống

Tệp cấu hình chung: `/etc/default/airprint-linux`
```ini
AIRPRINT_HOST=0.0.0.0
AIRPRINT_PORT=8088
AIRPRINT_MAX_UPLOAD_MB=100
AIRPRINT_AUTO_ADD=1
AIRPRINT_AUTO_UPDATE=1
AIRPRINT_GADGET_PRINTER=
AIRPRINT_GADGET_RAW=0
```

Các lệnh quản trị `systemd` thường dùng:
```bash
# Kiểm tra trạng thái các dịch vụ
sudo systemctl status cups avahi-daemon airprint-webui airprint-usb-gadget

# Khởi động lại Web UI sau khi sửa /etc/default/airprint-linux
sudo systemctl restart airprint-webui

# Xem nhật ký trực tiếp
sudo journalctl -u airprint-webui -u cups -f

# Gỡ cài đặt gọn gàng
sudo bash uninstall.sh
```

---

## Hướng dẫn tự thêm driver & phát triển mở rộng

Kiến trúc **AirPrint Linux** được tách lớp rõ ràng để bất kỳ ai cũng có thể thêm máy in mới, tùy biến giao diện hoặc đóng gói bản phân phối riêng.

### Bước 1 — Khảo sát thông tin USB & IEEE 1284 của máy in

Cắm máy in vào board Linux rồi chạy:
```bash
lsusb
lpinfo -l -v
```
Ghi lại:
- **USB `VID:PID`** (ví dụ `04a9:2676` của Canon LBP2900, `03f0:002a` của HP P1102).
- **`device-id`**: `MFG:...;MDL:...;CMD:...;` — trường `CMD:` cho biết ngôn ngữ máy in hiểu (`CAPT`, `ZJS`, `PCL5E`, `POSTSCRIPT`, `SPL`, `ESCPR`, `TSPL`, `ZPL`...).

### Bước 2 — Tích hợp driver mới (chọn 1 trong 3 hướng)

#### Hướng A — Cài thêm gói driver có sẵn trong kho Debian/Ubuntu
Tìm gói driver phù hợp:
```bash
apt-cache search printer-driver
```
Cài đặt gói đó rồi khởi động lại CUPS (`sudo systemctl restart cups`). Muốn đưa vĩnh viễn vào bộ cài chung, thêm tên gói vào mảng `DRIVER_PKGS` trong [`install.sh`](install.sh) và trường `Recommends:` trong [`scripts/build-deb.sh`](scripts/build-deb.sh).

#### Hướng B — Cài trực tiếp tệp `.ppd` hoặc biên dịch `.drv` của hãng
Nhiều máy in nhiệt (Xprinter, TSC, Rongta, HPRT, Zebra) hoặc máy in văn phòng cung cấp sẵn tệp `.ppd` / `.drv` Linux:
```bash
# Chép tệp .ppd có sẵn vào thư mục model của CUPS
sudo mkdir -p /usr/share/cups/model/custom
sudo cp TenMayIn.ppd /usr/share/cups/model/custom/

# Hoặc biên dịch nguồn .drv ra .ppd bằng ppdc
sudo ppdc -d /usr/share/cups/model/custom ten-may-in.drv

# Tải lại CUPS để Web UI tự nhận ngay
sudo systemctl restart cups
lpinfo -m | grep -i TenMayIn
```

#### Hướng C — Tự biên dịch bộ lọc CUPS (`rasterto*`) từ mã nguồn C/C++
Áp dụng cho các driver mã nguồn mở trên GitHub chưa có gói APT (như các nhánh fork `captdriver` hỗ trợ `LBP3100`/`LBP6000`, `epson-inkjet-printer-escpr2`, driver máy in nhiệt...):

1. Biên dịch nhị phân `rasterto<ten>` và cài vào `/usr/lib/cups/filter/` quyền `0755` (`root:root`):
   ```bash
   sudo install -Dm755 rastertomyprinter /usr/lib/cups/filter/rastertomyprinter
   ```
2. Đặt tệp `.ppd` tương ứng (có dòng `*cupsFilter: "application/vnd.cups-raster 0 rastertomyprinter"`) vào `/usr/share/cups/model/custom/`.
3. Khởi động lại CUPS: `sudo systemctl restart cups`.
4. Để tự động hóa cho người dùng khác, tạo script mới `scripts/install-<driver>.sh` (theo mẫu [`scripts/install-captdriver.sh`](scripts/install-captdriver.sh)) rồi gọi trong [`install.sh`](install.sh).

### Bước 3 — Tăng điểm gợi ý driver tự động trên Web UI (Tùy chọn)

Mở [`app/airprint_server.py`](app/airprint_server.py), tìm hàm `search_drivers(query)`:
```python
if "capt" in hay and "lbp" in query.lower():
    score += 15
if "brlaser" in hay and "brother" in query.lower():
    score += 15
# Thêm luật ưu tiên driver mới của bạn tại đây:
if "myprinter" in hay and "mybrand" in query.lower():
    score += 15
```

### Bước 4 — Tùy biến Web UI & đóng gói lại bản `.deb`

- Mã nguồn giao diện nằm tại [`app/static/`](app/static/) (`index.html`, `style.css`, `app.js`) — HTML/CSS/JS thuần, chỉnh xong tải lại trang là thấy ngay, không cần bước build phức tạp.
- Mã nguồn backend nằm tại [`app/airprint_server.py`](app/airprint_server.py).
- Chạy thử nhanh ngay trên máy Linux:
  ```bash
  AIRPRINT_PORT=8088 python3 app/airprint_server.py
  ```
- Cập nhật số phiên bản trong [`VERSION`](VERSION) rồi đóng gói lại `.deb`:
  ```bash
  bash scripts/build-deb.sh
  ```

---

## Bảo mật mật khẩu Web UI & Khôi phục khi quên mật khẩu

Mặc định sau khi cài, giao diện Web UI ở cổng `:8088` mở tự do trong mạng LAN để tiện thiết lập ban đầu. Bạn có thể bật khóa mật khẩu bất kỳ lúc nào:

1. Mở tab **`Mật khẩu`** trên Web UI, nhập mật khẩu mới (tối thiểu 4 ký tự, có ô tích **Hiện mật khẩu**) rồi bấm **Bật mật khẩu đăng nhập**.
2. Lưu lại **Mã khôi phục 12 ký tự** (`XXXX-XXXX-XXXX`) hiển thị ngay bên dưới.
3. **In qua AirPrint (`:631`) và quét AirScan (`/eSCL`) vẫn hoạt động bình thường**, không bị ảnh hưởng khi bật mật khẩu Web UI.

### Quên mật khẩu Web UI thì lấy lại thế nào?
- **Cách 1 — Đặt lại ngay trên trình duyệt:** Bấm **Quên mật khẩu?** ở màn hình đăng nhập, nhập **Mã khôi phục 12 ký tự** để đặt mật khẩu mới và vào thẳng giao diện.
- **Cách 2 — Xem lại mật khẩu hoặc mở khóa bằng dòng lệnh SSH trên Linux (`airprint-passwd`):**
  ```bash
  sudo airprint-passwd show              # Xem trạng thái đăng nhập và mã khôi phục
  sudo airprint-passwd set              # Nhập mật khẩu mới và bật bảo vệ
  sudo airprint-passwd disable           # Tắt ngay mật khẩu (mở khóa Web UI)
  sudo airprint-passwd enable            # Bật lại mật khẩu đăng nhập
  sudo airprint-passwd regen-code        # Tạo mã khôi phục mới
  ```
  *(Cấu hình mật khẩu lưu tại `/etc/airprint-linux/auth.json` với quyền `0600 root:root`, không bị mất khi cập nhật trực tuyến từ GitHub.)*

---

## Cấu trúc thư mục dự án

```text
AirPrint-Linux-Server/
├── README.md                        # Tài liệu tiếng Anh (quốc tế)
├── README.vi.md                     # Tài liệu tiếng Việt (tệp này)
├── LICENSE                          # Giấy phép GNU GPL-3.0-or-later
├── VERSION                          # Phiên bản phát hành (DD/MM/YYYY)
├── version.json                     # Tệp khai báo phiên bản cho cơ chế tự cập nhật GitHub
├── install.sh                       # Bộ cài 1 lệnh đa nền tảng
├── uninstall.sh                     # Trình gỡ cài đặt sạch
├── app/
│   ├── airprint_server.py           # Máy chủ HTTP/REST/SSE (/events) & bảo mật Web UI (Python 3 chuẩn)
│   ├── usb_gadget_daemon.py         # Dịch vụ cầu nối /dev/g_printer0 → CUPS lp
│   └── static/                      # Giao diện Obsidian Cyber Glass (index.html, style.css, app.js, favicon.svg)
├── scripts/
│   ├── configure-cups.sh            # Mở CUPS LAN :631, ReadyPaperSizes, AirPrint & Avahi eSCL
│   ├── airprint-passwd.py           # Công cụ dòng lệnh (airprint-passwd) xem/đổi/tắt mật khẩu Web UI
│   ├── auto-add-usb-printer.py      # Tự nhận USB Plug-and-Play & chọn PPD thông minh
│   ├── install-captdriver.sh        # Tự biên dịch ValdikSS/captdriver (val) + vá CUPS USB race condition
│   ├── install-carps.sh             # Tự biên dịch Canon CARPS (rastertocarps + PPD)
│   ├── install-canon-ufrii.sh       # Trợ lý cài driver chính hãng Canon UFR II / UFRII LT (MF4122, LBP6030...)
│   ├── self-update.py               # Bộ tự cập nhật từ GitHub (đọc version.json & kiểm tra trước khi áp dụng)
│   ├── usb-gadget-bridge.sh         # Nạp & cấu hình module USB OTG g_printer
│   └── build-deb.sh                 # Đóng gói tệp .deb Architecture: all vào dist/
├── udev/
│   └── 99-airprint-usb-autopnp.rules # Luật udev tự kích hoạt khi cắm cáp máy in USB
├── systemd/
│   ├── airprint-webui.service       # Dịch vụ Web UI
│   └── airprint-usb-gadget.service  # Dịch vụ cầu nối USB OTG (tùy chọn)
├── docker/
│   ├── Dockerfile                   # Container đa kiến trúc nền Debian
│   ├── docker-compose.yml           # Chạy Docker mạng host + truyền USB
│   └── entrypoint.sh                # Trình khởi chạy dịch vụ trong container
└── dist/
    └── airprint-linux_*_all.deb     # Gói .deb di động dựng sẵn
```

---

## Bản quyền & nguồn tham khảo

- Phân phối theo giấy phép **GNU GPL-3.0-or-later** ([LICENSE](LICENSE)).
- Dựa trên hệ sinh thái in & quét mã nguồn mở Linux: **OpenPrinting CUPS**, **Avahi**, **SANE (`sane-backends` / `sane-airscan`)**, **[ValdikSS/captdriver](https://github.com/ValdikSS/captdriver/tree/val)** / **[mounaiban/captdriver](https://github.com/mounaiban/captdriver)**, **[ondrej-zary/carps-cups](https://github.com/ondrej-zary/carps-cups)**, **[OpenPrinting/foo2zjs](https://github.com/OpenPrinting/foo2zjs)** (GPL-2.0-or-later), **[Owl-Maintain/brlaser](https://github.com/Owl-Maintain/brlaser)**, **OpenPrinting SpliX**, **Gutenprint**, **HPLIP/HPIJS**, **epson-inkjet-printer-escpr**, **ptouch-driver**, **dymo-cups-drivers**.
- Phiên bản vi điều khiển chị em ([ESP32s3_N16R8-AirPrint](https://github.com/marion001/ESP32s3_N16R8-AirPrint)):
  - Firmware tổng hợp phân phối theo giấy phép **GNU GPL-3.0-or-later** ([LICENSE](https://github.com/marion001/ESP32s3_N16R8-AirPrint/blob/main/LICENSE)).
  - Giữ nguyên thông báo bản quyền MIT của dự án nền tảng **[ngxson/esp32-usb-to-airprint](https://github.com/ngxson/esp32-usb-to-airprint)** ([LICENSE.upstream-MIT](https://github.com/marion001/ESP32s3_N16R8-AirPrint/blob/main/LICENSE.upstream-MIT)).
  - Phần CAPT/Hi-SCoA kế thừa từ **[ValdikSS/captdriver](https://github.com/ValdikSS/captdriver/tree/val)** (xem `components/capt/UPSTREAM.md`); phần JBIG/XQX/ZjStream tham chiếu `components/xqx/UPSTREAM.md` và **OpenPrinting/foo2zjs** (GPL-2.0-or-later).
- Dự án độc lập, không liên kết hay được chứng nhận bởi Canon, HP, Brother, Epson, Samsung hoặc Apple.
