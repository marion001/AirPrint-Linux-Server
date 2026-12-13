'use strict';

const $ = (id) => document.getElementById(id);

const I18N = {
  en: {
    reloadTitle: 'Reload page',
    tabPrint: 'Printers',
    tabDiagnostics: "Diagnostics",
    diagPrinter: "Printer",
    diagUsb: "USB connection",
    diagConnected: "Connected",
    diagDisconnected: "Disconnected",
    diagNotUsb: "Non-USB printer",
    diagUnknown: "Unknown",
    diagLastUsb: "Last seen connecting",
    diagQueue: "CUPS queue",
    diagQueueEnabled: "Queue enabled",
    diagAccepting: "Accepting jobs",
    diagRejecting: "Rejecting new jobs",
    diagWaiting: "Unfinished jobs",
    diagLastSuccess: "Last completed job",
    diagLastFailure: "Last failed job",
    diagSubmittedAt: "submitted {time}",
    diagHistory: "Recent activity",
    diagHistoryNote: "USB and queue changes observed since the Web UI started.",
    diagNone: "No changes observed yet.",
    diagTechnical: "Technical details",
    diagUsbConnected: "USB connection detected",
    diagUsbDisconnected: "USB disconnected",
    diagQueueIssue: "Printer or queue issue",
    diagPending: "Waiting in queue",
    diagHeld: "Held",
    diagStopped: "Stopped",
    diagAccepted: "Accepted by CUPS",
    diagNoId: "Test page sent. See the print queue for its status.",
    diagUnavailable: "Job details unavailable",
    diagCompleted: "Completed by CUPS",
    diagSending: "Sending test page…",
    diagReady: "Enabled and idle",
    diagPrinting: "Printing",
    tabScan: 'Scan & Copy',
    tabAdd: 'Add Printer',
    tabCard: 'ID Card',
    tabSystem: 'System & OTG',
    tabLogs: 'Logs',
    tabSecurity: 'Password',
    tabUpdate: 'Updates',
    logsHeading: 'Logs & Print Diagnostics',
    logsSub: 'Inspect live CUPS filter/CAPT/USB errors, service journals, and kernel USB events. Reset stuck USB printer buffers in one click.',
    btnResetUsb: 'Reset USB Printers',
    btnDlLogs: 'Download .txt',
    logSrcCups: 'CUPS Error Log',
    logSrcSvc: 'Systemd Services',
    logSrcUsb: 'Kernel USB (dmesg)',
    logSrcAll: 'Full Diagnostics',
    logAuto: 'Auto (3s)',
    cupsDbgOn: 'CUPS Debug: ON (Click to Off)',
    cupsDbgOff: 'CUPS Debug: OFF (Click to On)',
    usbResetDone: 'USB printers reset & stuck jobs cleared',
    installedPrinters: 'Installed Printers',
    btnAutoPnp: 'Auto-Detect USB',
    btnRefresh: 'Refresh',
    btnGoAdd: '+ Add Printer',
    noPrinters: 'No printers configured yet. Plug in a USB printer (auto-detected) or click Add Printer.',
    quickPrintTitle: 'Quick Print (PDF / Image / Text)',
    dzTitle: 'Drag & drop a PDF or image here',
    dzSub: 'Or click to browse (max 100 MB · PDF, JPG, PNG, WebP, TXT)',
    lblTargetPrinter: 'Target Printer',
    lblCopies: 'Copies',
    lblMedia: 'Paper Size',
    grpOffice: 'Office & ISO',
    grpPhoto: 'Photo & Postcard',
    grpEnv: 'Envelopes',
    grpThermal: 'Labels & Thermal Receipts',
    optPhoto4x6: 'Photo 4×6 in / 10×15 cm (102 × 152 mm)',
    optPhoto5x7: 'Photo 5×7 in / 13×18 cm (127 × 178 mm)',
    optPostcard: 'Postcard / Hagaki (100 × 148 mm)',
    optEnvDL: 'Envelope DL (110 × 220 mm)',
    optEnvC5: 'Envelope C5 (162 × 229 mm)',
    optEnvC6: 'Envelope C6 (114 × 162 mm)',
    optEnv10: 'Envelope #10 (105 × 241 mm)',
    optEnvMonarch: 'Envelope Monarch (98 × 191 mm)',
    optLabel100x150: 'Shipping Label A6 (100 × 150 mm)',
    optLabel100x100: 'Square Label (100 × 100 mm)',
    optLabel75x100: 'Barcode Label (75 × 100 mm)',
    optLabel50x30: 'Small Label (50 × 30 mm)',
    optReceipt80: 'Receipt K80 (80 × 200 mm)',
    optReceipt58: 'Receipt K58 (58 × 200 mm)',
    lblDuplex: 'Duplex Mode',
    optOneSided: 'One-sided (Simplex)',
    optTwoLong: 'Two-sided (Long edge)',
    optTwoShort: 'Two-sided (Short edge)',
    lblNup: 'Pages per Sheet (N-up)',
    optNup1: '1 page / sheet',
    optNup2: '2 pages / sheet',
    optNup4: '4 pages / sheet',
    optNup6: '6 pages / sheet',
    optNup9: '9 pages / sheet',
    lblPageSet: 'Page Subset (Manual Duplex)',
    optPageAll: 'All pages',
    optPageOdd: 'Odd pages only (1, 3, 5…)',
    optPageEven: 'Even pages only (2, 4, 6…)',
    lblPageRanges: 'Page Range (Optional)',
    phPageRanges: 'e.g. 1-3, 5, 8-10',
    lblOrient: 'Orientation',
    optAuto: 'Auto',
    optPortrait: 'Portrait',
    optLandscape: 'Landscape',
    lblColor: 'Color Mode',
    optMono: 'Monochrome (Laser / Saver)',
    optColor: 'Color (Inkjet / Color Laser)',
    chkFit: 'Fit to page',
    chkReverse: 'Reverse page order',
    btnPrintSubmit: 'Send Print Job',
    jobsTitle: 'Print Queue & History',
    noJobs: 'No print jobs yet.',
    scanHeading: 'Document Scanner & Photocopy',
    scanSub: 'Scan from any USB/network SANE scanner to JPEG, PNG, or PDF — or photocopy directly to a printer. Also advertised over Wi-Fi AirScan (eSCL).',
    btnRefreshScanners: 'Scan for Scanners',
    scanSettingsTitle: 'Scan & Copy Settings',
    lblScanner: 'Scanner Device',
    lblDpi: 'Resolution (DPI)',
    lblScanMode: 'Color Mode',
    optScanColor: 'Color',
    optScanGray: 'Grayscale',
    optScanBW: 'Black & White',
    lblScanPaper: 'Scan Area',
    optScanMax: 'Full Platen (Max)',
    lblScanSource: 'Source',
    optFlatbed: 'Flatbed Glass',
    optADF: 'ADF Feeder',
    lblScanFmt: 'Output Format',
    lblCopyPrinter: 'Photocopy Printer',
    lblCopyCount: 'Photocopy Copies',
    btnStartScan: 'Scan Document',
    btnPhotocopy: '1-Click Photocopy',
    btnCopyEscl: 'Copy eSCL',
    scanPreviewTitle: 'Latest Scan Preview',
    btnDownload: 'Download',
    btnPrintThis: 'Print',
    noScanPreview: 'Place a page on the scanner and click Scan Document.',
    savedScansTitle: 'Recent Scanned Documents',
    noSavedScans: 'No scanned files saved yet.',
    addHeading: 'Add USB / Network Printer',
    addSub: 'USB printers are auto-added via Plug & Play. Use this page to add network printers or manually pick a specific PPD driver.',
    btnScanDevices: 'Scan Devices',
    step1Devices: '1. Discovered Devices',
    clickScanDevices: 'Click Scan Devices to search connected USB and LAN printers.',
    step2Config: '2. Queue & Driver Setup',
    lblQueueName: 'Printer Name (AirPrint / LAN, ASCII only)',
    lblUri: 'Device URI',
    lblDriverSearch: 'Search Driver (PPD)',
    phDriverSearch: 'e.g. LBP2900, P1102, brlaser, Gutenprint, raw…',
    btnSearch: 'Search',
    lblSelectDriver: 'Select Driver',
    lblDesc: 'Display Description',
    lblLoc: 'Location (Optional)',
    chkDefault: 'Set as default printer',
    btnCreatePrinter: 'Add Printer & Share via AirPrint',
    cardHeading: '2-Sided ID Card Composer (A4)',
    cardSub: 'Processed locally in your browser — places front and back sides at exact 85.6 × 54 mm ID-1 physical scale on A4 and prints in one click.',
    lblCardFront: 'Front Side Image',
    lblCardBack: 'Back Side Image',
    chkCardBorder: 'Draw thin cut-guide border around cards',
    btnPrintCard: 'Print ID Sheet Now',
    btnDownloadCard: 'Download A4 PNG',
    sysHeading: 'System, Auto-PnP & USB OTG Bridge',
    sysSub: 'Monitor board telemetry, USB Plug-and-Play automation, connected USB devices, and optional USB Gadget OTG bridge.',
    btnRestartCups: 'Restart CUPS & AirPrint',
    btnLoadLogs: 'Load Logs',
    sysHwTitle: 'Hardware & Services',
    gadgetTitle: 'USB Printer Gadget Bridge (Simultaneous Wi-Fi + PC USB)',
    gadgetDesc: 'On boards with a USB OTG Device Controller (/sys/class/udc/*), enabling this bridge exposes the OTG port as a virtual USB printer to your PC while sharing the same CUPS queue with Wi-Fi AirPrint.',
    btnGadgetStart: 'Start USB Gadget',
    btnGadgetStop: 'Stop Bridge',
    usbListTitle: 'Connected USB Devices (lsusb)',
    logsTitle: 'Recent Service Logs',
    logsPlaceholder: 'Click "Load Logs" to inspect CUPS, Avahi, and AirPrint Linux Server logs.',
    lblVersion: 'Version',
    footerTag: 'CUPS + Avahi AirPrint + SANE/eSCL AirScan · Portable Linux',
    // Dynamic strings
    copiedOk: 'Copied to clipboard',
    copiedFail: 'Auto-copy blocked on HTTP — please highlight and copy manually',
    stReady: 'Ready',
    stPrinting: 'Printing',
    stStopped: 'Paused',
    badgeDefault: 'Default',
    btnCopyIpp: 'Copy IPP',
    btnCopyRaw: 'Copy 9100',
    btnTestPage: 'Test Page',
    btnRename: 'Rename',
    btnSetDefault: 'Set Default',
    renameTitle: 'Rename Printer',
    renameSub: 'Set a custom AirPrint display name and queue ID to easily tell multiple USB printers apart.',
    lblRenDesc: 'Display Name (AirPrint / iPhone / macOS)',
    lblRenQueue: 'Queue ID (CUPS / Windows IPP URL, ASCII only)',
    lblRenLoc: 'Location / USB Port Note (Optional)',
    btnSaveRename: 'Save Name',
    renameSaved: 'Printer renamed successfully',
    btnEnable: 'Resume',
    btnPause: 'Pause',
    btnClear: 'Clear Queue',
    btnDelete: 'Delete',
    btnCancel: 'Cancel',
    btnSelect: 'Select',
    jobActive: 'Processing',
    jobDone: 'Completed',
    jobCanceled: 'Canceled',
    jobAborted: 'Failed',
    jobUntitled: 'Untitled document',
    jobPhoto: 'Photo',
    jobTestPage: 'AirPrint Test Page',
    fmtTestPage: 'Test Page',
    fmtText: 'Text',
    btnClearJobs: 'Clear All History',
    confirmClearJobs: 'Clear all print job history (and cancel any queued jobs)?',
    jobsCleared: 'Print job history cleared',
    noPrinterOpt: 'No printer configured',
    noScannerOpt: 'No SANE scanner detected',
    saneMissingOpt: 'SANE (scanimage) not installed',
    scanningBusy: 'Scanning document… please wait',
    photocopyBusy: 'Scanning & sending to printer…',
    scanDone: 'Scan completed',
    photocopyDone: 'Photocopy sent to printer',
    autoPnpAdded: 'Auto-added USB printer(s): ',
    autoPnpNone: 'No new USB printers found (all already configured or none plugged in).',
    autoAddOn: 'USB Auto-PnP: ON (Click to Disable)',
    autoAddOff: 'USB Auto-PnP: OFF (Click to Enable)',
    confirmDeletePrinter: 'Remove printer "{name}" from CUPS?',
    confirmDeleteScan: 'Delete scanned file "{name}"?',
    pickFileFirst: 'Please select or drop a PDF/image file first',
    pickCardFirst: 'Please choose at least one ID card image first',
    cardFrontPh: 'Front Side (85.6 × 54 mm)',
    cardBackPh: 'Back Side (85.6 × 54 mm)',
    selectedFile: 'Selected: {name} ({kb} KB)',
    scanningDevices: 'Scanning USB & network printers…',
    noDiscovered: 'No printers detected. Check USB cable & power, then click Scan Devices.',
    noUsb: '(No external USB devices detected)',
    printStation: 'Print Server',
    freeDisk: 'Free',
    kvBoard: 'Board / Arch',
    kvOs: 'OS / Kernel',
    kvWeb: 'Web Console / AirScan',
    kvCups: 'CUPS Admin / IPP',
    kvMem: 'RAM / Free Disk',
    kvTemp: 'CPU Temperature',
    kvNoSensor: 'No sensor',
    kvServices: 'CUPS / Avahi / SANE',
    kvAutoPnp: 'USB Auto Plug-and-Play',
    kvRaw9100: 'RAW TCP 9100+ (JetDirect)',
    raw9100On: 'RAW TCP 9100: ON',
    raw9100Off: 'RAW TCP 9100: OFF',
    kvEnabled: 'Enabled',
    kvDisabled: 'Disabled',
    kvUdc: 'USB OTG Controller (UDC)',
    kvNoUdc: 'No UDC detected on this board',
    kvGdev: 'Device /dev/g_printer0',
    kvGready: 'Ready (active)',
    kvGoff: 'Inactive',
    kvGsvc: 'Service airprint-usb-gadget',
    kvGraw: 'Forwarding Mode',
    kvGrawCups: 'CUPS PostScript (RAW=0 · Best for Canon LBP2900)',
    kvGrawRaw: 'Direct Raw Pass-through (RAW=1 · 1-way HP/Brother/Thermal)',
    btnGrawCups: 'Mode: CUPS Filter (RAW=0)',
    btnGrawRaw: 'Mode: Raw Direct (RAW=1)',
    gadgetWarn: '⚠ +5V POWER SAFETY (USB-A to USB-A cable): Many Android TV Boxes output +5V on their USB OTG port. NEVER connect a standard 4-wire USB-A-to-A cable directly between an active TV Box and a PC — two 5V supplies shorted together can reboot or damage USB ports! Always cut the red (+5V) wire or tape over the +5V pin on one end (connect GND, D+, D- only).',
    gadgetSteps: [
      '<b>Port wiring:</b> Plug the real printer into a normal <b>USB Host</b> port. Connect the modified 3-wire (GND/D+/D-) cable from the board\'s <b>USB OTG</b> port (usually the ROM-flashing port) to your PC.',
      '<b>Enable the bridge:</b> Click <b>Start USB Gadget</b> above (or run <code>sudo systemctl enable --now airprint-usb-gadget</code> for auto-start on boot). Wait until <code>/dev/g_printer0</code> shows Ready.',
      '<b>DTB check (Armbian TV Box):</b> The OTG port must be in <code>otg</code> or <code>peripheral</code> mode in the board\'s Device Tree. If Windows sees nothing after starting the gadget, your current DTB locks the port to <code>host</code> mode.',
      '<b>Windows Driver (RAW=0 — Recommended for Canon LBP2900 & all CUPS printers):</b> Windows detects a new USB printer (<code>USB001</code>). Assign the built-in <b>MS Publisher Color Printer</b> or <b>HP LaserJet PostScript</b> driver — Windows sends PostScript into the box, and CUPS translates it cleanly for Canon CAPT / HP / Brother alongside AirPrint Wi-Fi.',
      '<b>Windows Driver (RAW=1 — Optional for 1-way printers):</b> Switch to <code>RAW=1</code> only for unidirectional printers (HP P1102, Brother, thermal label printers) if you want Windows to use the vendor\'s native driver directly. Avoid <code>RAW=1</code> on bidirectional Canon LBP2900.',
    ],
    openPdf: 'Open PDF',
    updTitle: 'GitHub Online Updates (Drivers & Web UI)',
    updDesc: 'Checks version.json on GitHub automatically every 12 hours to pull new printer driver matching rules, scripts, and Web UI improvements without changing your CUPS queues.',
    btnCheckUpdate: 'Check for Updates',
    btnApplyUpdate: 'Update from GitHub Now',
    autoUpdOn: 'Auto-Update: ON (Click to Disable)',
    autoUpdOff: 'Auto-Update: OFF (Click to Enable)',
    kvUpdCur: 'Installed Version',
    kvUpdLatest: 'Latest on GitHub',
    kvUpdState: 'Update Status',
    kvUpdNotes: 'Release Notes',
    updAvail: 'New update available!',
    updCurrent: 'Up to date',
    updUnchecked: 'Not checked yet',
    updChecking: 'Checking GitHub version.json…',
    updApplying: 'Downloading & verifying update from GitHub…',
    updDoneReload: 'Update installed! Reloading page in 4 seconds…',
    al_paper_jam_title: 'Paper Jam',
    al_paper_jam_hint: 'Paper jam detected inside the printer — clear the jammed sheet, close the cover firmly, and power-cycle the printer.',
    al_out_of_paper_title: 'Out of Paper',
    al_out_of_paper_hint: 'Paper tray is empty — load paper into the tray and press the printer button if blinking.',
    al_cover_open_title: 'Cover Open',
    al_cover_open_hint: 'Printer cover or toner door is open — close it firmly to resume printing.',
    al_no_cartridge_title: 'No Toner / Cartridge',
    al_no_cartridge_hint: 'Toner/ink cartridge is missing or empty — check and reseat the cartridge.',
    al_toner_low_title: 'Low Toner / Ink',
    al_toner_low_hint: 'Toner or ink supply is running low.',
    al_service_error_title: 'Hardware Error',
    al_service_error_hint: 'Printer reported an internal hardware fault — power off for 10 seconds and turn back on.',
    al_disconnected_title: 'Offline / Unplugged',
    al_disconnected_hint: 'USB printer is powered off or cable is unplugged.',
    al_offline_title: 'Not Ready',
    al_offline_hint: 'Printer is currently offline or busy recovering — check the printer LED and paper tray.',
    al_capt_idle_offline_title: 'USB connected · CAPT offline',
    al_capt_idle_offline_hint: 'The printer reports idle, paper available, and no engine fault. Send a test page to check whether it is ready to print.',
    al_job_error_title: 'Print Error',
    al_job_error_hint: 'Last print job reported an error — check the Logs tab or click Reset USB Printers.',
    btnLogout: 'Sign Out',
    authCardTitle: 'Web UI Login Security',
    authCardDesc: 'Protect this Web UI with a password. AirPrint (:631) and AirScan (/eSCL) continue working normally for LAN devices.',
    authProtected: 'Protected',
    authOpen: 'Open LAN',
    lblAuthPw: 'Password',
    chkShowPw: 'Show password',
    lblAuthCurPw: 'Current Password',
    lblAuthNewPw: 'New Password (min 4 chars)',
    lblAuthConfPw: 'Confirm Password',
    btnAuthEnable: 'Enable Login Password',
    btnAuthChange: 'Save New Password',
    btnAuthDisable: 'Disable Login Password',
    lblRecoveryCode: 'Recovery Code (Save this in case you forget your password)',
    btnShow: 'Show',
    btnHide: 'Hide',
    btnCopy: 'Copy',
    btnRegenCode: 'New Code',
    authCliHint: 'Forgot password? View or reset directly via SSH terminal on Linux:',
    authLoginSub: 'Sign in to manage printers & settings',
    btnSignIn: 'Sign In',
    btnForgotPw: 'Forgot password?',
    forgotDesc: 'Enter your 12-character Recovery Code to set a new password right away, or view your forgotten password via SSH command line below.',
    lblRecCodeInput: 'Recovery Code (e.g. ABCD-EFGH-2345)',
    btnResetWithCode: 'Reset Password & Sign In',
    forgotCliTitle: 'Or view / reset password via SSH command line:',
    btnBackLogin: '← Back to Sign In',
    errPwMismatch: 'New password and confirmation do not match',
    errPwShort: 'Password must be at least 4 characters',
    errCurPwReq: 'Please enter your current password',
    authEnabledToast: 'Web UI login password enabled!',
    authChangedToast: 'Password updated successfully!',
    authDisabledToast: 'Web UI login password disabled',
    authRecoveredToast: 'Password reset! Please save your new Recovery Code in System tab.',
    authRegenToast: 'Generated new Recovery Code',
    authLoggedOut: 'Signed out',
  },
  vi: {
    reloadTitle: 'Tải lại trang',
    tabPrint: 'Máy in',
    tabDiagnostics: 'Chẩn đoán',
    diagPrinter: 'Máy in',
    diagUsb: 'Kết nối USB',
    diagConnected: 'Đã kết nối',
    diagDisconnected: 'Đã ngắt kết nối',
    diagNotUsb: 'Máy in không dùng USB',
    diagUnknown: 'Chưa xác định',
    diagLastUsb: 'Lần gần nhất phát hiện kết nối',
    diagQueue: 'Hàng đợi CUPS',
    diagQueueEnabled: 'Đã bật hàng đợi',
    diagAccepting: 'Đang nhận lệnh',
    diagRejecting: 'Đang từ chối lệnh mới',
    diagWaiting: 'Lệnh chưa kết thúc',
    diagLastSuccess: 'Lệnh in hoàn tất gần nhất',
    diagLastFailure: 'Lệnh in lỗi gần nhất',
    diagSubmittedAt: 'gửi lúc {time}',
    diagHistory: 'Hoạt động gần đây',
    diagHistoryNote: 'Các thay đổi USB và hàng đợi kể từ khi Web UI khởi động.',
    diagNone: 'Chưa ghi nhận thay đổi.',
    diagTechnical: 'Chi tiết kỹ thuật',
    diagUsbConnected: 'Phát hiện kết nối USB',
    diagUsbDisconnected: 'USB đã ngắt kết nối',
    diagQueueIssue: 'Vấn đề ở máy in hoặc hàng đợi',
    diagPending: 'Đang chờ trong hàng đợi',
    diagHeld: 'Đang giữ lệnh',
    diagStopped: 'Đã dừng',
    diagAccepted: 'CUPS đã nhận lệnh',
    diagNoId: 'Đã gửi trang thử. Xem hàng đợi để theo dõi.',
    diagUnavailable: 'Không còn thông tin lệnh in',
    diagCompleted: 'CUPS báo đã hoàn tất',
    diagSending: 'Đang gửi trang thử…',
    diagReady: 'Đang bật và rảnh',
    diagPrinting: 'Đang in',
    tabScan: 'Quét & Photo',
    tabAdd: 'Thêm máy in',
    tabCard: 'Ghép CCCD',
    tabSystem: 'Hệ thống & OTG',
    tabLogs: 'Nhật ký (Logs)',
    tabSecurity: 'Mật khẩu',
    tabUpdate: 'Cập nhật',
    logsHeading: 'Nhật ký & Chẩn đoán lỗi in',
    logsSub: 'Xem trực tiếp lỗi bộ lọc CUPS / CAPT / USB, nhật ký dịch vụ hệ thống và sự kiện USB nhân Linux. Xả treo cổng USB máy in chỉ với 1 chạm.',
    btnResetUsb: 'Reset USB máy in',
    btnDlLogs: 'Tải tệp .txt',
    logSrcCups: 'Lỗi in CUPS (error_log)',
    logSrcSvc: 'Dịch vụ hệ thống',
    logSrcUsb: 'USB nhân Linux (dmesg)',
    logSrcAll: 'Báo cáo tổng hợp',
    logAuto: 'Tự làm mới (3s)',
    cupsDbgOn: 'Debug CUPS: ĐANG BẬT',
    cupsDbgOff: 'Debug CUPS: ĐANG TẮT',
    usbResetDone: 'Đã reset cổng USB máy in & xóa lệnh kẹt',
    installedPrinters: 'Danh sách máy in đã cài',
    btnAutoPnp: 'Tự nhận USB ngay',
    btnRefresh: 'Làm mới',
    btnGoAdd: '+ Thêm máy in',
    noPrinters: 'Chưa có máy in nào. Cắm cáp USB máy in (tự nhận tự động) hoặc bấm + Thêm máy in.',
    quickPrintTitle: 'In nhanh tài liệu (PDF / Ảnh / Văn bản)',
    dzTitle: 'Kéo thả tệp PDF hoặc ảnh vào đây',
    dzSub: 'Hoặc bấm để chọn tệp (tối đa 100 MB · PDF, JPG, PNG, WebP, TXT)',
    lblTargetPrinter: 'Máy in đích',
    lblCopies: 'Số bản in',
    lblMedia: 'Khổ giấy',
    grpOffice: 'Văn phòng & ISO',
    grpPhoto: 'Ảnh & Bưu thiếp',
    grpEnv: 'Phong bì',
    grpThermal: 'Tem vận đơn & Hóa đơn nhiệt',
    optPhoto4x6: 'Ảnh 10×15 cm / 4×6 in (102 × 152 mm)',
    optPhoto5x7: 'Ảnh 13×18 cm / 5×7 in (127 × 178 mm)',
    optPostcard: 'Bưu thiếp / Hagaki (100 × 148 mm)',
    optEnvDL: 'Phong bì DL (110 × 220 mm)',
    optEnvC5: 'Phong bì C5 (162 × 229 mm)',
    optEnvC6: 'Phong bì C6 (114 × 162 mm)',
    optEnv10: 'Phong bì #10 (105 × 241 mm)',
    optEnvMonarch: 'Phong bì Monarch (98 × 191 mm)',
    optLabel100x150: 'Tem vận đơn A6 (100 × 150 mm)',
    optLabel100x100: 'Tem vuông (100 × 100 mm)',
    optLabel75x100: 'Tem mã vạch (75 × 100 mm)',
    optLabel50x30: 'Tem nhỏ (50 × 30 mm)',
    optReceipt80: 'Hóa đơn K80 (80 × 200 mm)',
    optReceipt58: 'Hóa đơn K58 (58 × 200 mm)',
    lblDuplex: 'Chế độ 2 mặt',
    optOneSided: 'In 1 mặt',
    optTwoLong: 'In 2 mặt (lật cạnh dài)',
    optTwoShort: 'In 2 mặt (lật cạnh ngắn)',
    lblNup: 'Ghép trang / tờ (N-up)',
    optNup1: '1 trang / tờ',
    optNup2: '2 trang / tờ',
    optNup4: '4 trang / tờ',
    optNup6: '6 trang / tờ',
    optNup9: '9 trang / tờ',
    lblPageSet: 'Tập trang (in 2 mặt thủ công)',
    optPageAll: 'Tất cả các trang',
    optPageOdd: 'Chỉ trang lẻ (1, 3, 5…)',
    optPageEven: 'Chỉ trang chẵn (2, 4, 6…)',
    lblPageRanges: 'Khoảng trang (tùy chọn)',
    phPageRanges: 'VD: 1-3, 5, 8-10',
    lblOrient: 'Hướng giấy',
    optAuto: 'Tự động',
    optPortrait: 'Dọc (Portrait)',
    optLandscape: 'Ngang (Landscape)',
    lblColor: 'Chế độ màu',
    optMono: 'Đen trắng (Laser / Tiết kiệm)',
    optColor: 'Màu (Máy phun / Laser màu)',
    chkFit: 'Tự co vừa trang (Fit to page)',
    chkReverse: 'Đảo ngược thứ tự trang',
    btnPrintSubmit: 'Gửi lệnh in ngay',
    jobsTitle: 'Hàng đợi & Lịch sử lệnh in',
    noJobs: 'Chưa có lệnh in nào.',
    scanHeading: 'Quét tài liệu & Photocopy 1 chạm',
    scanSub: 'Quét từ mọi máy scan / máy đa năng USB & mạng (SANE) ra JPEG, PNG hoặc PDF — hoặc Photocopy thẳng sang máy in. Tự quảng bá AirScan (eSCL) qua Wi-Fi.',
    btnRefreshScanners: 'Quét tìm máy scan',
    scanSettingsTitle: 'Thiết lập Quét & Photocopy',
    lblScanner: 'Máy quét (Scanner)',
    lblDpi: 'Độ phân giải (DPI)',
    lblScanMode: 'Chế độ màu',
    optScanColor: 'Màu (Color)',
    optScanGray: 'Thang xám (Gray)',
    optScanBW: 'Đen trắng (Lineart)',
    lblScanPaper: 'Khổ quét',
    optScanMax: 'Toàn mặt kính (Max)',
    lblScanSource: 'Nguồn nạp giấy',
    optFlatbed: 'Mặt kính (Flatbed)',
    optADF: 'Khay nạp tự động (ADF)',
    lblScanFmt: 'Định dạng lưu',
    lblCopyPrinter: 'Máy in Photocopy',
    lblCopyCount: 'Số bản Photocopy',
    btnStartScan: 'Quét tài liệu ngay',
    btnPhotocopy: 'Photocopy 1 chạm',
    btnCopyEscl: 'Chép eSCL',
    scanPreviewTitle: 'Xem trước bản quét mới nhất',
    btnDownload: 'Tải về',
    btnPrintThis: 'In bản này',
    noScanPreview: 'Đặt tài liệu lên mặt kính rồi bấm Quét tài liệu ngay.',
    savedScansTitle: 'Kho bản quét gần đây',
    noSavedScans: 'Chưa có bản quét nào được lưu.',
    addHeading: 'Thêm máy in USB / Mạng thủ công',
    addSub: 'Máy in USB sẽ tự động cài đặt nhờ Plug & Play. Dùng trang này nếu bạn muốn thêm máy in mạng hoặc chọn thủ công một driver PPD cụ thể.',
    btnScanDevices: 'Quét thiết bị',
    step1Devices: '1. Thiết bị phát hiện được',
    clickScanDevices: 'Bấm Quét thiết bị để tìm máy in USB và máy in mạng LAN.',
    step2Config: '2. Cấu hình hàng đợi & Driver',
    lblQueueName: 'Tên máy in (hiển thị trên AirPrint / LAN, không dấu)',
    lblUri: 'Địa chỉ thiết bị (Device URI)',
    lblDriverSearch: 'Tìm kiếm Driver (PPD)',
    phDriverSearch: 'VD: LBP2900, P1102, brlaser, Gutenprint, raw…',
    btnSearch: 'Tìm',
    lblSelectDriver: 'Chọn Driver áp dụng',
    lblDesc: 'Mô tả hiển thị',
    lblLoc: 'Vị trí (tùy chọn)',
    chkDefault: 'Đặt làm máy in mặc định',
    btnCreatePrinter: 'Thêm máy in & Chia sẻ AirPrint',
    cardHeading: 'Ghép 2 mặt thẻ CCCD / CMND lên tờ A4',
    cardSub: 'Xử lý trực tiếp trên trình duyệt — tự căn đúng kích thước chuẩn ID-1 (85.6 × 54 mm) trên khổ A4 và bấm in 1 chạm.',
    lblCardFront: 'Ảnh mặt trước',
    lblCardBack: 'Ảnh mặt sau',
    chkCardBorder: 'Kẻ viền mảnh quanh thẻ để dễ cắt',
    btnPrintCard: 'In trang ghép ngay',
    btnDownloadCard: 'Tải ảnh A4',
    sysHeading: 'Hệ thống, Tự nhận USB & Cầu nối OTG',
    sysSub: 'Theo dõi phần cứng, bật/tắt tự động nhận máy in USB (Plug & Play), danh sách USB và cầu nối USB Gadget cắm trực tiếp PC.',
    btnRestartCups: 'Khởi động lại CUPS & AirPrint',
    btnLoadLogs: 'Đọc nhật ký',
    sysHwTitle: 'Thông số phần cứng & Dịch vụ',
    gadgetTitle: 'Cầu nối USB Printer Gadget (Vừa Wi-Fi vừa USB PC)',
    gadgetDesc: 'Trên các board có cổng USB OTG hỗ trợ Device (/sys/class/udc/*), bật cầu nối này sẽ biến cổng OTG thành máy in USB ảo cắm thẳng sang PC — đi chung hàng đợi CUPS với AirPrint Wi-Fi.',
    btnGadgetStart: 'Bật cầu nối USB Gadget',
    btnGadgetStop: 'Tắt cầu nối',
    usbListTitle: 'Thiết bị USB đang cắm (lsusb)',
    logsTitle: 'Nhật ký dịch vụ gần nhất',
    logsPlaceholder: 'Bấm "Đọc nhật ký" để xem log của CUPS, Avahi và AirPrint Linux Server.',
    lblVersion: 'Phiên bản',
    footerTag: 'CUPS + Avahi AirPrint + SANE/eSCL AirScan · Đa nền tảng Linux',
    copiedOk: 'Đã sao chép',
    copiedFail: 'Trình duyệt chặn tự sao chép trên HTTP — hãy bôi đen và chép thủ công',
    stReady: 'Sẵn sàng',
    stPrinting: 'Đang in',
    stStopped: 'Tạm dừng',
    badgeDefault: 'Mặc định',
    btnCopyIpp: 'Chép IPP',
    btnCopyRaw: 'Chép 9100',
    btnTestPage: 'In trang thử',
    btnRename: 'Đổi tên',
    btnSetDefault: 'Đặt mặc định',
    renameTitle: 'Đổi tên máy in',
    renameSub: 'Đặt tên hiển thị AirPrint và mã hàng đợi riêng để dễ phân biệt khi cắm nhiều máy in USB trên cùng một board.',
    lblRenDesc: 'Tên hiển thị (AirPrint / iPhone / macOS)',
    lblRenQueue: 'Mã hàng đợi CUPS / URL IPP (không dấu)',
    lblRenLoc: 'Vị trí / Ghi chú cổng USB (tùy chọn)',
    btnSaveRename: 'Lưu tên mới',
    renameSaved: 'Đã đổi tên máy in thành công',
    btnEnable: 'Kích hoạt lại',
    btnPause: 'Tạm dừng',
    btnClear: 'Xóa hàng đợi',
    btnDelete: 'Xóa',
    btnCancel: 'Hủy',
    btnSelect: 'Chọn',
    jobActive: 'Đang xử lý',
    jobDone: 'Hoàn tất',
    jobCanceled: 'Đã hủy',
    jobAborted: 'Lỗi in',
    jobUntitled: 'Tài liệu không tên',
    jobPhoto: 'Ảnh',
    jobTestPage: 'Trang in thử AirPrint',
    fmtTestPage: 'Trang thử',
    fmtText: 'Văn bản',
    btnClearJobs: 'Xóa toàn bộ lịch sử',
    confirmClearJobs: 'Xóa toàn bộ lịch sử lệnh in (và hủy các lệnh đang chờ nếu có)?',
    jobsCleared: 'Đã xóa toàn bộ lịch sử lệnh in',
    noPrinterOpt: 'Chưa có máy in',
    noScannerOpt: 'Chưa phát hiện máy scan SANE nào',
    saneMissingOpt: 'Chưa cài SANE (scanimage)',
    scanningBusy: 'Đang quét tài liệu… vui lòng đợi',
    photocopyBusy: 'Đang quét và gửi lệnh in Photocopy…',
    scanDone: 'Đã quét xong tài liệu',
    photocopyDone: 'Đã gửi bản Photocopy tới máy in',
    autoPnpAdded: 'Đã tự động thêm máy in USB: ',
    autoPnpNone: 'Không thấy máy in USB mới nào (tất cả đã cài sẵn hoặc chưa cắm cáp).',
    autoAddOn: 'Tự nhận USB: ĐANG BẬT (Bấm để tắt)',
    autoAddOff: 'Tự nhận USB: ĐANG TẮT (Bấm để bật)',
    confirmDeletePrinter: 'Xóa máy in "{name}" khỏi CUPS?',
    confirmDeleteScan: 'Xóa bản quét "{name}"?',
    pickFileFirst: 'Hãy chọn hoặc kéo thả tệp PDF/ảnh trước',
    pickCardFirst: 'Hãy chọn ít nhất 1 ảnh thẻ trước',
    cardFrontPh: 'Mặt trước (85.6 × 54 mm)',
    cardBackPh: 'Mặt sau (85.6 × 54 mm)',
    selectedFile: 'Đã chọn: {name} ({kb} KB)',
    scanningDevices: 'Đang quét cổng USB và mạng LAN…',
    noDiscovered: 'Chưa thấy máy in nào. Kiểm tra cáp USB và nguồn rồi bấm Quét thiết bị.',
    noUsb: '(Chưa phát hiện thiết bị USB ngoài nào)',
    printStation: 'Trạm in',
    freeDisk: 'Trống',
    kvBoard: 'Board / Kiến trúc',
    kvOs: 'Hệ điều hành / Kernel',
    kvWeb: 'Web Console / AirScan',
    kvCups: 'CUPS Admin / IPP',
    kvMem: 'RAM / Ổ đĩa trống',
    kvTemp: 'Nhiệt độ CPU',
    kvNoSensor: 'Không có cảm biến',
    kvServices: 'CUPS / Avahi / SANE',
    kvAutoPnp: 'Tự nhận USB (Plug & Play)',
    kvRaw9100: 'RAW TCP 9100+ (JetDirect)',
    raw9100On: 'RAW TCP 9100: BẬT',
    raw9100Off: 'RAW TCP 9100: TẮT',
    kvEnabled: 'Đang bật',
    kvDisabled: 'Đang tắt',
    kvUdc: 'USB OTG (UDC)',
    kvNoUdc: 'Không phát hiện UDC trên board này',
    kvGdev: 'Thiết bị /dev/g_printer0',
    kvGready: 'Đã sẵn sàng (đang chạy)',
    kvGoff: 'Chưa kích hoạt',
    kvGsvc: 'Dịch vụ airprint-usb-gadget',
    kvGraw: 'Chế độ chuyển tiếp lệnh in',
    kvGrawCups: 'Qua bộ lọc CUPS (RAW=0 · Khuyên dùng cho Canon LBP2900)',
    kvGrawRaw: 'Truyền thẳng Raw (RAW=1 · Máy in 1 chiều HP/Brother/Nhiệt)',
    btnGrawCups: 'Chế độ: Qua CUPS (RAW=0)',
    btnGrawRaw: 'Chế độ: Raw thẳng (RAW=1)',
    gadgetWarn: '⚠ CẢNH BÁO AN TOÀN NGUỒN +5V (Cáp USB 2 đầu đực): Nhiều Android TV Box cấp sẵn 5V ra cổng USB OTG. KHÔNG cắm thẳng cáp 4 dây bình thường giữa TV Box đang có nguồn và PC vì 2 nguồn 5V đấu chập nhau có thể gây reset hoặc cháy cổng USB! Hãy cắt bỏ dây đỏ (+5V) hoặc dán băng dính che chân +5V ở 1 đầu giắc USB-A (chỉ nối 3 dây GND, D+, D-).',
    gadgetSteps: [
      '<b>Cắm đúng 2 cổng:</b> Cắm máy in thật vào cổng <b>USB Host</b> thường. Cắm cáp 2 đầu đực (đã ngắt dây đỏ +5V) từ cổng <b>USB OTG</b> của Box (thường là cổng nạp ROM USB Burning Tool) sang PC.',
      '<b>Bật cầu nối:</b> Bấm <b>Bật cầu nối USB Gadget</b> ở trên (hoặc chạy <code>sudo systemctl enable --now airprint-usb-gadget</code> để tự chạy khi khởi động) cho đến khi <code>/dev/g_printer0</code> báo Đã sẵn sàng.',
      '<b>Lưu ý DTB (Armbian TV Box):</b> Cổng OTG cần chạy ở chế độ <code>otg</code>/<code>peripheral</code> trong Device Tree. Nếu bật lên mà PC vẫn không thấy thiết bị USB mới, bản DTB hiện tại của Box đang khóa cứng cổng ở chế độ <code>host</code>.',
      '<b>Chọn driver trên Windows (RAW=0 — Khuyên dùng cho Canon LBP2900 & mọi máy in):</b> Khi Windows nhận máy in USB ảo (<code>USB001</code>), hãy chọn driver chuẩn có sẵn <b>MS Publisher Color Printer</b> hoặc <b>HP LaserJet PostScript</b> — Windows gửi PostScript sang Box, CUPS trên Box sẽ dịch chuẩn sang CAPT/HP/Brother và xếp hàng chung với AirPrint Wi-Fi không bị xung đột.',
      '<b>Chọn driver trên Windows (RAW=1 — Tùy chọn cho máy in 1 chiều):</b> Chỉ chuyển sang <code>RAW=1</code> với máy in 1 chiều (HP P1102, Brother, máy in tem nhiệt) nếu muốn cài thẳng driver gốc của hãng trên Windows. Không nên dùng <code>RAW=1</code> cho Canon LBP2900 (giao tiếp CAPT 2 chiều).',
    ],
    openPdf: 'Mở tệp PDF',
    updTitle: 'Cập nhật trực tuyến từ GitHub (Driver & Web UI)',
    updDesc: 'Tự động kiểm tra version.json trên GitHub mỗi 12 giờ để cập nhật mã máy in mới, script và giao diện Web UI mà vẫn giữ nguyên toàn bộ máy in CUPS đã cài.',
    btnCheckUpdate: 'Kiểm tra bản mới',
    btnApplyUpdate: 'Cập nhật từ GitHub ngay',
    autoUpdOn: 'Tự động cập nhật: ĐANG BẬT (Bấm để tắt)',
    autoUpdOff: 'Tự động cập nhật: ĐANG TẮT (Bấm để bật)',
    kvUpdCur: 'Phiên bản đang chạy',
    kvUpdLatest: 'Bản mới nhất trên GitHub',
    kvUpdState: 'Trạng thái cập nhật',
    kvUpdNotes: 'Ghi chú phiên bản',
    updAvail: 'Có bản cập nhật mới!',
    updCurrent: 'Đang ở bản mới nhất',
    updUnchecked: 'Chưa kiểm tra',
    updChecking: 'Đang kiểm tra version.json trên GitHub…',
    updApplying: 'Đang tải và xác minh bản cập nhật từ GitHub…',
    updDoneReload: 'Đã cập nhật xong! Tự tải lại trang sau 4 giây…',
    al_paper_jam_title: 'Kẹt giấy',
    al_paper_jam_hint: 'Phát hiện kẹt giấy bên trong máy in — vui lòng gỡ giấy kẹt, đóng chặt nắp máy và tắt/bật lại nguồn máy in.',
    al_out_of_paper_title: 'Hết giấy',
    al_out_of_paper_hint: 'Khay giấy đang trống — nạp thêm giấy vào khay và bấm nút trên máy in nếu đèn đang nháy.',
    al_cover_open_title: 'Nắp máy đang mở',
    al_cover_open_hint: 'Nắp máy in hoặc nắp hộp mực chưa đóng chặt — hãy đóng kín lại để tiếp tục in.',
    al_no_cartridge_title: 'Chưa lắp / Hết hộp mực',
    al_no_cartridge_hint: 'Không nhận thấy hộp mực hoặc hộp mực đã cạn — kiểm tra và lắp lại hộp mực.',
    al_toner_low_title: 'Sắp hết mực',
    al_toner_low_hint: 'Lượng mực trong hộp sắp cạn, nên chuẩn bị thay/đổ mực.',
    al_service_error_title: 'Lỗi phần cứng',
    al_service_error_hint: 'Máy in báo lỗi phần cứng bên trong — hãy tắt công tắc nguồn 10 giây rồi bật lại.',
    al_disconnected_title: 'Chưa kết nối / Tắt nguồn',
    al_disconnected_hint: 'Máy in USB đang tắt nguồn hoặc lỏng cáp kết nối.',
    al_offline_title: 'Chưa sẵn sàng',
    al_offline_hint: 'Máy in đang ngoại tuyến hoặc chờ phục hồi — kiểm tra đèn báo và khay giấy trên máy in.',
    al_capt_idle_offline_title: 'Đã kết nối USB · CAPT ngoại tuyến',
    al_capt_idle_offline_hint: 'Máy in báo đang rảnh, có giấy và không báo lỗi cơ khí. Hãy in thử một trang để kiểm tra.',
    al_job_error_title: 'Lỗi lệnh in',
    al_job_error_hint: 'Lệnh in gần nhất gặp lỗi — mở tab Nhật ký (Logs) để xem chi tiết hoặc bấm Reset USB máy in.',
    btnLogout: 'Đăng xuất',
    authCardTitle: 'Bảo mật đăng nhập Web UI',
    authCardDesc: 'Khóa giao diện quản trị Web UI bằng mật khẩu. In qua AirPrint (:631) và quét AirScan (/eSCL) trên mạng LAN vẫn hoạt động bình thường.',
    authProtected: 'Đang bảo vệ',
    authOpen: 'Mở (LAN)',
    lblAuthPw: 'Mật khẩu',
    chkShowPw: 'Hiện mật khẩu',
    lblAuthCurPw: 'Mật khẩu hiện tại',
    lblAuthNewPw: 'Mật khẩu mới (tối thiểu 4 ký tự)',
    lblAuthConfPw: 'Nhập lại mật khẩu mới',
    btnAuthEnable: 'Bật mật khẩu đăng nhập',
    btnAuthChange: 'Đổi mật khẩu',
    btnAuthDisable: 'Tắt mật khẩu đăng nhập',
    lblRecoveryCode: 'Mã khôi phục (Lưu lại để đặt lại mật khẩu nếu quên)',
    btnShow: 'Hiện',
    btnHide: 'Ẩn',
    btnCopy: 'Chép',
    btnRegenCode: 'Tạo mã mới',
    authCliHint: 'Quên mật khẩu? Có thể xem lại mật khẩu hoặc mở khóa trực tiếp qua dòng lệnh SSH trên Linux:',
    authLoginSub: 'Đăng nhập để quản lý máy in và cấu hình',
    btnSignIn: 'Đăng nhập',
    btnForgotPw: 'Quên mật khẩu?',
    forgotDesc: 'Nhập Mã khôi phục 12 ký tự để đặt lại mật khẩu mới ngay tại đây, hoặc xem lại mật khẩu đã quên bằng dòng lệnh SSH bên dưới.',
    lblRecCodeInput: 'Mã khôi phục (VD: ABCD-EFGH-2345)',
    btnResetWithCode: 'Đặt lại mật khẩu & Đăng nhập',
    forgotCliTitle: 'Hoặc xem lại / đặt lại mật khẩu bằng dòng lệnh SSH:',
    btnBackLogin: '← Quay lại đăng nhập',
    errPwMismatch: 'Mật khẩu mới và mật khẩu nhập lại không khớp',
    errPwShort: 'Mật khẩu phải có ít nhất 4 ký tự',
    errCurPwReq: 'Vui lòng nhập mật khẩu hiện tại',
    authEnabledToast: 'Đã bật bảo vệ mật khẩu Web UI!',
    authChangedToast: 'Đã đổi mật khẩu thành công!',
    authDisabledToast: 'Đã tắt mật khẩu đăng nhập Web UI',
    authRecoveredToast: 'Đã đặt lại mật khẩu! Hãy lưu lại Mã khôi phục mới ở mục Hệ thống.',
    authRegenToast: 'Đã tạo Mã khôi phục mới',
    authLoggedOut: 'Đã đăng xuất',
  },
};

let lang = localStorage.getItem('airprint_lang') === 'vi' ? 'vi' : 'en';
let state = { system: null, printers: [], jobs: [] };
let updState = null;
let logSource = 'cups';
let scanners = [];
let savedScans = [];
let latestScan = null;
let pickedFile = null;
let cardFrontImg = null;
let cardBackImg = null;

function t(key, vars = null) {
  let s = (I18N[lang] && I18N[lang][key]) || I18N.en[key] || key;
  if (vars) {
    for (const [k, v] of Object.entries(vars)) s = s.replace(`{${k}}`, String(v));
  }
  return s;
}

function applyLang() {
  document.documentElement.lang = lang;
  document.querySelectorAll('.lang-btn').forEach((b) => b.classList.toggle('on', b.dataset.lang === lang));
  document.querySelectorAll('[data-i18n]').forEach((el) => {
    const k = el.dataset.i18n;
    if (I18N[lang][k] != null) el.textContent = I18N[lang][k];
  });
  document.querySelectorAll('[data-i18n-placeholder]').forEach((el) => {
    const k = el.dataset.i18nPlaceholder;
    if (I18N[lang][k] != null) el.placeholder = I18N[lang][k];
  });
  document.querySelectorAll('[data-i18n-title]').forEach((el) => {
    const k = el.dataset.i18nTitle;
    if (I18N[lang][k] != null) el.title = I18N[lang][k];
  });
  document.querySelectorAll('[data-i18n-label]').forEach((el) => {
    const k = el.dataset.i18nLabel;
    if (I18N[lang][k] != null) el.label = I18N[lang][k];
  });
  if (pickedFile) {
    $('dzTitle').textContent = t('selectedFile', { name: pickedFile.name, kb: (pickedFile.size / 1024).toFixed(1) });
  }
  drawCardSheet();
  renderState();
  renderScanners();
  renderScans();
  renderUpdate();
  renderAuthCard();
}

function toast(msg, kind = '') {
  const el = document.createElement('div');
  el.className = `toast ${kind}`;
  el.textContent = msg;
  $('toasts').appendChild(el);
  setTimeout(() => el.remove(), 3800);
}

async function copyText(text) {
  let ok = false;
  if (window.isSecureContext && navigator.clipboard?.writeText) {
    try { await navigator.clipboard.writeText(text); ok = true; } catch { ok = false; }
  }
  if (!ok) {
    const ta = document.createElement('textarea');
    ta.value = text;
    ta.setAttribute('readonly', '');
    ta.style.cssText = 'position:fixed;top:0;left:-9999px;opacity:0';
    document.body.appendChild(ta);
    ta.focus();
    ta.select();
    ta.setSelectionRange(0, text.length);
    try { ok = document.execCommand('copy'); } catch { ok = false; }
    document.body.removeChild(ta);
  }
  toast(ok ? t('copiedOk') : t('copiedFail'), ok ? 'ok' : 'err');
}

function esc(s) {
  return String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
}

function fmtUptime(s) {
  const d = Math.floor(s / 86400), h = Math.floor((s % 86400) / 3600), m = Math.floor((s % 3600) / 60);
  return d ? `${d}d ${h}h ${m}m` : `${h}h ${m}m`;
}

function setPill(el, label, status) {
  el.className = 'pill ' + (status === 'active' ? 'ok' : status === 'failed' ? 'err' : 'warn');
  el.innerHTML = `<span class="dot"></span>${label}`;
}

function switchTab(name) {
  document.querySelectorAll('.tab').forEach((b) => b.classList.toggle('on', b.dataset.tab === name));
  document.querySelectorAll('.panel').forEach((p) => p.classList.toggle('on', p.id === `tab-${name}`));
  if (name === 'add') void scanDevices();
  if (name === 'scan') { void refreshScanners(false); void refreshScans(); }
  if (name === 'update') void loadUpdateStatus(false);
  if (name === 'security') renderAuthCard();
  if (name === 'logs') void loadLogs();
  if (name === 'diagnostics') renderDiagnostics();
}

async function api(path, opts = {}) {
  const r = await fetch(path, opts);
  const j = await r.json().catch(() => ({}));
  if (r.status === 401 && j.auth_required) {
    handleAuthLocked();
    throw new Error(j.error || 'Authentication required');
  }
  if (!r.ok) throw new Error(j.error || `HTTP ${r.status}`);
  return j;
}

const diagnosticTests = new Map();
const diagnosticJobLabels = {
  pending: 'diagPending', held: 'diagHeld', processing: 'diagPrinting',
  stopped: 'diagStopped', completed: 'diagCompleted', canceled: 'jobCanceled', aborted: 'jobAborted',
};
const finishedDiagnosticJobs = new Set(['completed', 'canceled', 'aborted']);
let diagnosticPoll = null;

function diagTime(time) {
  return new Date(time * 1000).toLocaleString(lang === 'vi' ? 'vi-VN' : 'en');
}

function renderDiagnostics() {
  if (!$('tab-diagnostics').classList.contains('on')) return;
  const picker = $('diagPrinter');
  const previous = picker.value;
  picker.innerHTML = state.printers.map((p) =>
    `<option value="${esc(p.name)}">${esc(p.description || p.name)}</option>`).join('');
  if (state.printers.some((p) => p.name === previous)) picker.value = previous;
  else if (state.printers.some((p) => p.default)) picker.value = state.printers.find((p) => p.default).name;
  const printer = state.printers.find((p) => p.name === picker.value);
  const info = state.diagnostics?.[picker.value];
  const jobs = state.jobs.filter((j) => j.printer === picker.value);
  const test = diagnosticTests.get(picker.value);
  const recentJobs = jobs.slice().sort((a, b) => Number(b.id.split('-').pop()) - Number(a.id.split('-').pop()));
  const latest = recentJobs.find((j) => j.cups_state === 'completed');
  const failure = recentJobs.find((j) => j.cups_state === 'aborted');
  const usbKey = { connected: 'diagConnected', disconnected: 'diagDisconnected', not_usb: 'diagNotUsb' };
  const queueKey = { idle: 'diagReady', stopped: 'diagStopped', processing: 'diagPrinting' };
  const queue = printer ? [
    t(queueKey[printer.state] || 'diagUnknown'),
    printer.accepting == null ? '' : t(printer.accepting ? 'diagAccepting' : 'diagRejecting'),
  ].filter(Boolean).join(' · ') : '';
  const values = printer ? [
    ['diagUsb', t(usbKey[printer.usb_status] || 'diagUnknown')],
    ['diagLastUsb', info?.last_connected ? diagTime(info.last_connected) : '—'],
    ['diagQueue', queue],
    ['diagWaiting', jobs.filter((j) => j.state === 'active').length],
    ['diagLastSuccess', latest ? [
      latest.id,
      latest.completed_at ? diagTime(latest.completed_at) : latest.time && t('diagSubmittedAt', { time: latest.time }),
    ].filter(Boolean).join(' · ') : '—'],
    ['diagLastFailure', failure ? [failure.id, failure.reason].filter(Boolean).join(' · ') : '—'],
  ] : [];
  $('diagSummary').innerHTML = values.map(([key, value]) =>
    `<div class="kv"><dt>${esc(t(key))}</dt><dd><b>${esc(value)}</b></dd></div>`).join('');
  $('diagAlert').textContent = printer?.alert ? t(`al_${printer.alert.code}_title`) : '';
  const details = [printer?.reason, printer?.alert?.raw].filter(Boolean);
  $('diagDetails').hidden = !details.length;
  $('diagDetailsText').textContent = [...new Set(details)].join(' · ');
  const events = info?.events || [];
  const eventKeys = {
    connected: 'diagUsbConnected', disconnected: 'diagUsbDisconnected', issue: 'diagQueueIssue',
    stopped: 'diagStopped', enabled: 'diagQueueEnabled', accepting: 'diagAccepting', rejecting: 'diagRejecting',
  };
  $('diagEvents').innerHTML = events.map((event) =>
    `<li><small class="muted">${esc(diagTime(event.time))}</small><div>${esc(t(eventKeys[event.kind]))}${event.detail ? `: ${esc(event.detail)}` : ''}</div></li>`).join('');
  $('diagEmpty').hidden = Boolean(events.length);
  $('btnDiagTest').disabled = !printer || printer.accepting === false || !!test?.sending;
  const cached = test?.id && jobs.find((j) => j.id === test.id);
  const job = test?.job?.cups_state ? test.job : cached || test?.job;
  const status = job?.cups_state || (job?.state === 'active' ? 'pending' : '');
  const reason = job?.reason || (!finishedDiagnosticJobs.has(status) &&
    (printer?.reason || (printer?.alert?.level === 'err' ? t(`al_${printer.alert.code}_title`) : '')));
  $('diagTestStatus').textContent = !test ? '' : test.error || (test.sending ? t('diagSending') :
    !test.id ? t('diagNoId') : [
      test.id, t(diagnosticJobLabels[status] || (test.missing ? 'diagUnavailable' : 'diagAccepted')), reason,
    ].filter(Boolean).join(' · '));
  if (authState.authenticated && test?.id && !finishedDiagnosticJobs.has(status) && !test.missing && !diagnosticPoll) {
    const name = picker.value;
    diagnosticPoll = setTimeout(() => void pollDiagnosticJob(name, test), 2000);
  }
}

async function pollDiagnosticJob(name, test) {
  try {
    if (diagnosticTests.get(name) !== test || !authState.authenticated ||
        !$('tab-diagnostics').classList.contains('on') || $('diagPrinter').value !== name) return;
    const { job } = await api(`/api/jobs/status?id=${encodeURIComponent(test.id)}`);
    if (job) test.job = job;
    else if (Date.now() - test.started > 15000) {
      test.job = null;
      test.missing = true;
    }
  } catch (err) {
    test.error = err.message;
    test.missing = true;
  } finally {
    diagnosticPoll = null;
    renderDiagnostics();
  }
}

$('diagPrinter').onchange = renderDiagnostics;
$('btnDiagTest').onclick = async () => {
  const name = $('diagPrinter').value;
  if (!name || diagnosticTests.get(name)?.sending) return;
  const test = { sending: true };
  diagnosticTests.set(name, test);
  renderDiagnostics();
  try {
    const result = await api('/api/printers/action', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ name, action: 'test' }),
    });
    test.id = result.job_id || '';
    test.started = Date.now();
    void refresh();
  } catch (err) {
    test.error = err.message;
  } finally {
    test.sending = false;
    renderDiagnostics();
  }
};

function renderState() {
  const sys = state.system;
  if (!sys) return;
  renderDiagnostics();

  const defPrinter = state.printers.find((p) => p.default) || state.printers[0];
  document.title = defPrinter
    ? `${defPrinter.name} · AirPrint Linux Server`
    : `${sys.hostname} · AirPrint Linux Server`;

  $('brandSub').textContent = `${sys.board} · ${sys.ip}`;
  $('footVer').textContent = sys.version;
  $('cupsAdminLink').href = `http://${location.hostname}:631/`;
  $('pageHeading').textContent = defPrinter ? defPrinter.name : `${t('printStation')} ${sys.hostname}`;
  $('hostSubtitle').textContent = `${sys.os} · ${sys.arch} · IP ${sys.ip} · Uptime ${fmtUptime(sys.uptime_s)}`;

  setPill($('cupsPill'), 'CUPS', sys.services.cups);
  setPill($('avahiPill'), 'AirPrint', sys.services.avahi);
  setPill($('sanePill'), sys.scan_busy ? 'Scanning' : 'SANE / eSCL', sys.sane_installed ? 'active' : 'inactive');
  $('esclUrlCode').textContent = sys.escl_url || `http://${sys.ip}:${sys.port}/eSCL`;

  $('quickMetrics').innerHTML = [
    sys.temp_c != null ? `<span class="pill ${sys.temp_c > 75 ? 'warn' : 'ok'}">CPU ${sys.temp_c}°C</span>` : '',
    `<span class="pill">RAM ${sys.mem_used_mb}/${sys.mem_total_mb} MB</span>`,
    `<span class="pill">${esc(t('freeDisk'))} ${sys.disk_free_gb} GB</span>`,
    `<span class="pill ${sys.auto_add ? 'ok' : 'warn'}">USB PnP: ${sys.auto_add ? 'ON' : 'OFF'}</span>`,
  ].join('');

  $('printerCount').textContent = String(state.printers.length);
  const selects = [$('selPrinter'), $('cardPrinter'), $('scanCopyPrinter')];
  const prevVals = selects.map((s) => s.value);
  const optsHtml = state.printers.length
    ? state.printers.map((p) => `<option value="${esc(p.name)}">${esc(p.name)}${p.default ? ` (${t('badgeDefault')})` : ''}</option>`).join('')
    : `<option value="">${esc(t('noPrinterOpt'))}</option>`;
  selects.forEach((sel, idx) => {
    sel.innerHTML = optsHtml;
    if (prevVals[idx] && state.printers.some((p) => p.name === prevVals[idx])) sel.value = prevVals[idx];
    else if (defPrinter) sel.value = defPrinter.name;
  });

  if (!state.printers.length) {
    $('printerGrid').innerHTML = `<div class="empty">${esc(t('noPrinters'))}</div>`;
  } else {
    $('printerGrid').innerHTML = state.printers.map((p) => {
      const al = p.alert || null;
      const alTitle = al ? t(`al_${al.code}_title`) : '';
      const alHint = al ? t(`al_${al.code}_hint`) : '';
      const alLevel = al?.level === 'err' ? 'err' : al?.level === 'info' ? 'info' : 'warn';
      const tone = al ? (al.level === 'err' ? 'err' : 'warn') : p.state === 'processing' ? 'busy' : p.state === 'stopped' ? 'err' : 'ok';
      const stLabel = al ? alTitle : p.state === 'processing' ? t('stPrinting') : p.state === 'stopped' ? t('stStopped') : t('stReady');
      const cardCls = `p-card ${p.default ? 'default' : ''} ${al ? (al.level === 'err' ? 'has-err' : 'has-warn') : ''}`;
      return `
        <div class="${cardCls}">
          <div class="p-head">
            <div class="grow">
              <div class="p-name"><span>${esc(p.description || p.name)}</span> ${p.default ? `<span class="pill ok">${esc(t('badgeDefault'))}</span>` : ''}</div>
              <div class="muted small mono">${esc(p.name)}${p.location ? ` · ${esc(p.location)}` : ''}</div>
            </div>
            <span class="pill ${tone}"><span class="dot"></span>${esc(stLabel)}</span>
          </div>
          ${al ? `<div class="p-alert ${alLevel}"><b>${alLevel === 'info' ? 'ℹ' : '⚠'} ${esc(alTitle)}</b><span>${esc(alHint)}${al.raw ? ` <code class="mono">(${esc(al.raw)})</code>` : ''}</span></div>` : ''}
          <div class="p-uri mono">${esc(p.uri || '—')}</div>
          ${p.reason && (!al || p.reason !== al.raw) ? `<div class="small" style="color:var(--warn)">${esc(p.reason)}</div>` : ''}
          <div class="ipp-box">
            <code title="${esc(p.ipp_url)}">${esc(p.ipp_url)}</code>
            <button class="btn" data-copy="${esc(p.ipp_url)}">${esc(t('btnCopyIpp'))}</button>
          </div>
          ${p.raw9100_addr ? `<div class="raw-wrap">
            <div class="raw-lbl small muted">RAW TCP ${esc(p.raw9100_port)} (JetDirect)</div>
            <div class="ipp-box raw-box">
              <code title="${esc(p.raw9100_addr)}">${esc(p.raw9100_addr)}</code>
              <button class="btn" data-copy="${esc(p.raw9100_addr)}">${esc(t('btnCopyRaw'))}</button>
            </div>
          </div>` : ''}
          <div class="p-actions">
            <button class="btn primary" data-act="test" data-name="${esc(p.name)}">${esc(t('btnTestPage'))}</button>
            <button class="btn" data-rename="${esc(p.name)}">${esc(t('btnRename'))}</button>
            ${!p.default ? `<button class="btn" data-act="default" data-name="${esc(p.name)}">${esc(t('btnSetDefault'))}</button>` : ''}
            <button class="btn" data-act="${p.state === 'stopped' ? 'enable' : 'pause'}" data-name="${esc(p.name)}">${esc(p.state === 'stopped' ? t('btnEnable') : t('btnPause'))}</button>
            <button class="btn" data-act="clear" data-name="${esc(p.name)}">${esc(t('btnClear'))}</button>
            <button class="btn danger" data-act="delete" data-name="${esc(p.name)}">${esc(t('btnDelete'))}</button>
          </div>
        </div>
      `;
    }).join('');
  }

  if ($('btnClearJobs')) $('btnClearJobs').disabled = !state.jobs.length;
  if (!state.jobs.length) {
    $('jobsList').innerHTML = `<div class="empty">${esc(t('noJobs'))}</div>`;
  } else {
    const fmtSize = (sz) => {
      const n = Number(sz);
      if (!Number.isFinite(n) || n < 0) return `${sz} B`;
      if (n >= 1024 * 1024) return `${(n / (1024 * 1024)).toFixed(2)} MB`;
      if (n >= 1024) return `${(n / 1024).toFixed(1)} KB`;
      return `${n} B`;
    };
    const localizeJobTitle = (title) => {
      if (!title) return t('jobUntitled');
      const low = title.trim().toLowerCase();
      if (low === 'ảnh' || low === 'photo') return t('jobPhoto');
      if (low === 'airprint test page' || low === 'test page') return t('jobTestPage');
      return title;
    };
    const localizeJobFmt = (fmt) => {
      if (!fmt) return '';
      if (fmt === 'Test Page') return t('fmtTestPage');
      if (fmt === 'Text') return t('fmtText');
      return fmt;
    };
    $('jobsList').innerHTML = state.jobs.map((j) => {
      const stCls = j.state === 'active' ? 'busy' : j.state === 'canceled' ? 'warn' : j.state === 'aborted' ? 'err' : 'ok';
      const stTxt = j.state === 'active' ? t('jobActive') : j.state === 'canceled' ? t('jobCanceled') : j.state === 'aborted' ? t('jobAborted') : t('jobDone');
      const docName = localizeJobTitle(j.title);
      const docFmt = localizeJobFmt(j.format);
      return `
      <div class="job-row">
        <div class="grow" style="min-width:0">
          <div style="display:flex;align-items:center;gap:6px;flex-wrap:wrap">
            <b style="word-break:break-word">📄 ${esc(docName)}</b>
            ${docFmt ? `<span class="pill">${esc(docFmt)}</span>` : ''}
            <span class="pill ${stCls}">${esc(stTxt)}</span>
          </div>
          <div class="muted small mono">${esc(j.id)} · ${esc(j.user)} · ${esc(fmtSize(j.size))} · ${esc(j.time)}</div>
        </div>
        ${j.state === 'active' ? `<button class="btn danger" data-cancel="${esc(j.id)}">${esc(t('btnCancel'))}</button>` : ''}
      </div>
    `;
    }).join('');
  }

  $('sysDetails').innerHTML = [
    [t('kvBoard'), `${sys.board} (${sys.arch}, ${sys.cpus} CPU)`],
    [t('kvOs'), `${sys.os} · ${sys.kernel}`],
    [t('kvWeb'), `http://${sys.ip}:${sys.port} (/eSCL)`],
    [t('kvCups'), `http://${sys.ip}:631`],
    [t('kvMem'), `${sys.mem_used_mb} / ${sys.mem_total_mb} MB · ${sys.disk_free_gb}/${sys.disk_total_gb} GB`],
    [t('kvTemp'), sys.temp_c != null ? `${sys.temp_c} °C` : t('kvNoSensor')],
    [t('kvServices'), `${sys.services.cups} / ${sys.services.avahi} / ${sys.sane_installed ? 'ready' : 'missing'}`],
    [t('kvAutoPnp'), sys.auto_add ? t('kvEnabled') : t('kvDisabled')],
    [t('kvRaw9100'), sys.raw9100 ? `${t('kvEnabled')} (${Object.values(sys.raw9100_ports || {}).join(', ') || '9100'})` : t('kvDisabled')],
  ].map(([k, v]) => `<div class="kv"><span class="muted">${esc(k)}</span><b class="mono">${esc(v)}</b></div>`).join('');

  $('btnToggleAutoAdd').textContent = sys.auto_add ? t('autoAddOn') : t('autoAddOff');
  if ($('btnToggleRaw9100')) {
    $('btnToggleRaw9100').textContent = sys.raw9100 ? t('raw9100On') : t('raw9100Off');
  }

  $('gadgetInfo').innerHTML = [
    [t('kvUdc'), sys.udc.length ? sys.udc.join(', ') : t('kvNoUdc')],
    [t('kvGdev'), sys.gadget_ready ? t('kvGready') : t('kvGoff')],
    [t('kvGsvc'), sys.services.usb_gadget],
    [t('kvGraw'), sys.gadget_raw ? t('kvGrawRaw') : t('kvGrawCups')],
  ].map(([k, v]) => `<div class="kv"><span class="muted">${esc(k)}</span><b class="mono">${esc(v)}</b></div>`).join('');

  if ($('btnToggleGadgetRaw')) {
    $('btnToggleGadgetRaw').textContent = sys.gadget_raw ? t('btnGrawRaw') : t('btnGrawCups');
  }
  if ($('gadgetGuideList')) {
    const steps = (I18N[lang] && I18N[lang].gadgetSteps) || I18N.en.gadgetSteps;
    $('gadgetGuideList').innerHTML = steps.map((s) => `<li>${s}</li>`).join('');
  }

  $('usbList').textContent = sys.usb_devices.length ? sys.usb_devices.join('\n') : t('noUsb');
  if ($('btnToggleCupsDbg')) {
    $('btnToggleCupsDbg').textContent = sys.cups_debug ? t('cupsDbgOn') : t('cupsDbgOff');
  }
  renderUpdate();
}

function renderUpdate() {
  const sys = state.system;
  const u = updState || {};
  const autoOn = u.auto_update ?? sys?.auto_update ?? true;
  const avail = Boolean(u.update_available || sys?.update_available);
  const cur = u.current || sys?.version || '—';
  const latest = u.latest || sys?.latest_version || '—';
  const statusText = u.error ? u.error : avail ? t('updAvail') : u.checked_at ? t('updCurrent') : t('updUnchecked');

  if ($('updPill')) {
    setPill($('updPill'), avail ? 'Update Ready' : 'GitHub', u.error ? 'failed' : avail ? 'inactive' : 'active');
  }
  if ($('btnToggleAutoUpd')) {
    $('btnToggleAutoUpd').textContent = autoOn ? t('autoUpdOn') : t('autoUpdOff');
  }
  if ($('updInfo')) {
    $('updInfo').innerHTML = [
      [t('kvUpdCur'), cur],
      [t('kvUpdLatest'), latest],
      [t('kvUpdState'), `${statusText}${u.checked_at ? ` (${u.checked_at})` : ''}`],
      ...(u.notes ? [[t('kvUpdNotes'), u.notes]] : []),
    ].map(([k, v]) => `<div class="kv"><span class="muted">${esc(k)}</span><b class="mono">${esc(v)}</b></div>`).join('');
  }
}

async function loadUpdateStatus(force = false) {
  if (force) toast(t('updChecking'));
  try {
    updState = await api(`/api/update/status?refresh=${force ? '1' : '0'}`);
    renderUpdate();
    if (force) toast(updState.update_available ? t('updAvail') : t('updCurrent'), 'ok');
  } catch (err) {
    if (force) toast(err.message, 'err');
  }
}

function renderScanners() {
  const sel = $('selScanner');
  if (!sel) return;
  const prev = sel.value;
  if (!state.system?.sane_installed) {
    sel.innerHTML = `<option value="">${esc(t('saneMissingOpt'))}</option>`;
    return;
  }
  if (!scanners.length) {
    sel.innerHTML = `<option value="">${esc(t('noScannerOpt'))}</option>`;
    return;
  }
  sel.innerHTML = scanners.map((s) => `<option value="${esc(s.device)}">${esc(s.label)} [${esc(s.device)}]</option>`).join('');
  if (prev && scanners.some((s) => s.device === prev)) sel.value = prev;
}

function renderScanPreview(scan) {
  latestScan = scan;
  const box = $('scanPreviewBox');
  const actions = $('scanPreviewActions');
  if (!scan) {
    actions.style.display = 'none';
    box.innerHTML = `<div class="empty">${esc(t('noScanPreview'))}</div>`;
    return;
  }
  actions.style.display = 'flex';
  $('btnScanDl').href = `${scan.url}?download=1`;
  $('btnScanDl').download = scan.filename;
  if (scan.format === 'pdf') {
    box.innerHTML = `<div class="empty"><p><b>${esc(scan.filename)}</b> (${(scan.size / 1024).toFixed(1)} KB)</p><a class="btn primary" href="${esc(scan.url)}" target="_blank" rel="noopener">${esc(t('openPdf'))}</a></div>`;
  } else {
    box.innerHTML = `<img src="${esc(scan.url)}?t=${Date.now()}" alt="${esc(scan.filename)}" class="scan-preview-img" />`;
  }
}

function renderScans() {
  $('scansCount').textContent = String(savedScans.length);
  const gal = $('scansGallery');
  if (!savedScans.length) {
    gal.innerHTML = `<div class="empty">${esc(t('noSavedScans'))}</div>`;
    return;
  }
  gal.innerHTML = savedScans.map((s) => `
    <div class="scan-card">
      <div class="scan-thumb" data-open-scan="${esc(s.filename)}">
        ${s.format === 'pdf'
          ? `<div class="pdf-badge mono">PDF</div>`
          : `<img src="${esc(s.url)}" alt="${esc(s.filename)}" loading="lazy" />`}
      </div>
      <div class="scan-meta">
        <div class="mono small ellipsis" title="${esc(s.filename)}">${esc(s.filename)}</div>
        <div class="muted small">${(s.size / 1024).toFixed(1)} KB · ${esc(s.time)}</div>
      </div>
      <div class="row">
        <a class="btn" href="${esc(s.url)}?download=1" download="${esc(s.filename)}">${esc(t('btnDownload'))}</a>
        <button class="btn primary" data-print-scan="${esc(s.filename)}">${esc(t('btnPrintThis'))}</button>
        <button class="btn danger" data-del-scan="${esc(s.filename)}">${esc(t('btnDelete'))}</button>
      </div>
    </div>
  `).join('');
}

async function refresh(force = false) {
  try {
    state = await api(force ? '/api/state?refresh=1' : '/api/state');
    renderState();
  } catch (e) {
    if (force) toast(e.message, 'err');
  }
}

let eventSource = null;
function connectEvents() {
  if (typeof EventSource === 'undefined') {
    void refresh();
    setInterval(() => { if (!document.hidden) void refresh(); }, 5000);
    return;
  }
  if (eventSource) {
    try { eventSource.close(); } catch {}
  }
  eventSource = new EventSource('/events');
  eventSource.addEventListener('state', (ev) => {
    try {
      state = JSON.parse(ev.data);
      renderState();
    } catch {}
  });
  eventSource.onerror = () => {
    // Native EventSource automatically reconnects silently (retry: 3000 ms)
  };
}

async function refreshScanners(force = false) {
  try {
    const r = await api(`/api/scanners?refresh=${force ? '1' : '0'}`);
    scanners = r.scanners || [];
    if (state.system) state.system.sane_installed = r.sane_installed;
    renderScanners();
  } catch (e) {
    toast(e.message, 'err');
  }
}

async function refreshScans() {
  try {
    const r = await api('/api/scans');
    savedScans = r.scans || [];
    renderScans();
    if (!latestScan && savedScans[0]) renderScanPreview(savedScans[0]);
  } catch (e) {
    toast(e.message, 'err');
  }
}

async function triggerAutoPnp() {
  try {
    const r = await api('/api/printers/auto-add', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: '{}' });
    if (r.added && r.added.length) {
      toast(t('autoPnpAdded') + r.added.map((x) => x.name).join(', '), 'ok');
    } else {
      toast(t('autoPnpNone'));
    }
    void refresh();
  } catch (e) {
    toast(e.message, 'err');
  }
}

async function scanDevices() {
  $('discoveredList').innerHTML = `<div class="empty">${esc(t('scanningDevices'))}</div>`;
  try {
    const { devices } = await api('/api/discover');
    if (!devices.length) {
      $('discoveredList').innerHTML = `<div class="empty">${esc(t('noDiscovered'))}</div>`;
      await loadDrivers('');
      return;
    }
    $('discoveredList').innerHTML = devices.map((d, i) => `
      <div class="dev-row" data-dev="${i}">
        <div class="grow">
          <div><b>${esc(d.make_model || d.info || 'USB Printer')}</b></div>
          <div class="p-uri mono">${esc(d.uri)}</div>
        </div>
        <span class="btn">${esc(t('btnSelect'))}</span>
      </div>
    `).join('');
    $('discoveredList').querySelectorAll('.dev-row').forEach((row) => {
      row.onclick = () => {
        const d = devices[Number(row.dataset.dev)];
        const base = (d.make_model || d.info || 'USB_Printer').replace(/[^A-Za-z0-9._-]+/g, '_').replace(/^_+|_+$/g, '').slice(0, 48) || 'USB_Printer';
        $('addName').value = base;
        $('addUri').value = d.uri;
        $('addDesc').value = d.make_model || d.info || base;
        $('driverQuery').value = d.make_model || d.info || '';
        void loadDrivers($('driverQuery').value);
      };
    });
    if (devices[0]) $('discoveredList').querySelector('.dev-row')?.click();
  } catch (e) {
    $('discoveredList').innerHTML = `<div class="empty">${esc(e.message)}</div>`;
  }
}

async function loadDrivers(q) {
  try {
    const { drivers } = await api(`/api/drivers?q=${encodeURIComponent(q)}`);
    $('addModel').innerHTML = drivers.map((d) => `<option value="${esc(d.model)}">${esc(d.desc)} [${esc(d.model)}]</option>`).join('');
  } catch (e) {
    toast(e.message, 'err');
  }
}

function drawCardSheet() {
  const c = $('cardCanvas');
  if (!c) return;
  const ctx = c.getContext('2d');
  ctx.fillStyle = '#ffffff';
  ctx.fillRect(0, 0, c.width, c.height);

  const pxPerMm = c.width / 210;
  const cw = Math.round(85.6 * pxPerMm);
  const ch = Math.round(54.0 * pxPerMm);
  const x = Math.round((c.width - cw) / 2);
  const y1 = Math.round(45 * pxPerMm);
  const y2 = Math.round(115 * pxPerMm);
  const showBorder = $('cardBorder').checked;

  for (const [img, y, label] of [[cardFrontImg, y1, t('cardFrontPh')], [cardBackImg, y2, t('cardBackPh')]]) {
    if (img) {
      ctx.drawImage(img, x, y, cw, ch);
    } else {
      ctx.fillStyle = '#f1f5f9';
      ctx.fillRect(x, y, cw, ch);
      ctx.fillStyle = '#64748b';
      ctx.font = 'bold 26px sans-serif';
      ctx.textAlign = 'center';
      ctx.fillText(label, x + cw / 2, y + ch / 2 + 10);
    }
    if (showBorder) {
      ctx.strokeStyle = '#94a3b8';
      ctx.lineWidth = 2;
      ctx.strokeRect(x, y, cw, ch);
    }
  }
}

function loadCardImage(file, setter) {
  if (!file) return;
  const img = new Image();
  img.onload = () => { setter(img); drawCardSheet(); };
  img.src = URL.createObjectURL(file);
}

// Event bindings
$('brandReload').onclick = (e) => { e.preventDefault(); location.reload(); };
$('langSwitch').onclick = (e) => {
  const b = e.target.closest('.lang-btn');
  if (!b) return;
  lang = b.dataset.lang === 'vi' ? 'vi' : 'en';
  localStorage.setItem('airprint_lang', lang);
  applyLang();
};
$('navTabs').onclick = (e) => {
  const btn = e.target.closest('.tab');
  if (btn) switchTab(btn.dataset.tab);
};
$('btnRefresh').onclick = () => void refresh(true);
$('btnGoAdd').onclick = () => switchTab('add');
$('btnAutoPnp').onclick = () => void triggerAutoPnp();
$('btnAutoPnp2').onclick = () => void triggerAutoPnp();
$('btnRunAutoAddSys').onclick = () => void triggerAutoPnp();
$('btnScanDevices').onclick = () => void scanDevices();
$('btnSearchDriver').onclick = () => void loadDrivers($('driverQuery').value);
$('btnRefreshScanners').onclick = () => void refreshScanners(true);
$('btnRefreshScans').onclick = () => void refreshScans();
$('btnCopyEscl').onclick = () => void copyText($('esclUrlCode').textContent);

$('btnStartScan').onclick = async () => {
  $('btnStartScan').disabled = true;
  $('btnPhotocopy').disabled = true;
  toast(t('scanningBusy'));
  try {
    const r = await api('/api/scan', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        device: $('selScanner').value,
        dpi: Number($('scanDpi').value),
        mode: $('scanMode').value,
        paper: $('scanPaper').value,
        source: $('scanSource').value,
        format: $('scanFormat').value,
      }),
    });
    renderScanPreview(r.scan);
    toast(t('scanDone'), 'ok');
    void refreshScans();
  } catch (err) {
    toast(err.message, 'err');
  } finally {
    $('btnStartScan').disabled = false;
    $('btnPhotocopy').disabled = false;
  }
};

$('btnPhotocopy').onclick = async () => {
  if (!$('scanCopyPrinter').value) return toast(t('noPrinterOpt'), 'err');
  $('btnStartScan').disabled = true;
  $('btnPhotocopy').disabled = true;
  toast(t('photocopyBusy'));
  try {
    const r = await api('/api/photocopy', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        device: $('selScanner').value,
        printer: $('scanCopyPrinter').value,
        dpi: Number($('scanDpi').value),
        mode: $('scanMode').value,
        paper: $('scanPaper').value,
        source: $('scanSource').value,
        copies: Number($('scanCopies').value) || 1,
      }),
    });
    if (r.scan) renderScanPreview(r.scan);
    toast(t('photocopyDone'), 'ok');
    void refreshScans();
    void refresh();
  } catch (err) {
    toast(err.message, 'err');
  } finally {
    $('btnStartScan').disabled = false;
    $('btnPhotocopy').disabled = false;
  }
};

$('btnScanPrintLatest').onclick = async () => {
  if (!latestScan) return;
  try {
    await api('/api/scans/print', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ filename: latestScan.filename, printer: $('scanCopyPrinter').value, copies: Number($('scanCopies').value) || 1 }),
    });
    toast(t('photocopyDone'), 'ok');
    void refresh();
  } catch (err) { toast(err.message, 'err'); }
};

$('scansGallery').onclick = async (e) => {
  const pr = e.target.closest('[data-print-scan]');
  if (pr) {
    try {
      await api('/api/scans/print', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ filename: pr.dataset.printScan, printer: $('scanCopyPrinter').value, copies: 1 }),
      });
      toast(t('photocopyDone'), 'ok');
      void refresh();
    } catch (err) { toast(err.message, 'err'); }
    return;
  }
  const dl = e.target.closest('[data-del-scan]');
  if (dl) {
    const fn = dl.dataset.delScan;
    if (!confirm(t('confirmDeleteScan', { name: fn }))) return;
    try {
      await api('/api/scans/delete', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ filename: fn }),
      });
      if (latestScan?.filename === fn) renderScanPreview(null);
      void refreshScans();
    } catch (err) { toast(err.message, 'err'); }
    return;
  }
  const op = e.target.closest('[data-open-scan]');
  if (op) {
    const found = savedScans.find((x) => x.filename === op.dataset.openScan);
    if (found) renderScanPreview(found);
  }
};

function openRenameModal(name) {
  const p = state.printers.find((x) => x.name === name);
  if (!p) return;
  $('renOldName').value = p.name;
  $('renDesc').value = p.description || p.name;
  $('renNewName').value = p.name;
  $('renLoc').value = p.location || '';
  $('renameModal').classList.add('open');
  $('renDesc').focus();
}

function closeRenameModal() {
  $('renameModal').classList.remove('open');
}

$('btnCloseRename').onclick = closeRenameModal;
$('btnCancelRename').onclick = closeRenameModal;
$('renameModal').onclick = (e) => { if (e.target === $('renameModal')) closeRenameModal(); };
$('renameForm').onsubmit = async (e) => {
  e.preventDefault();
  $('btnSaveRename').disabled = true;
  try {
    await api('/api/printers/rename', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        old_name: $('renOldName').value.trim(),
        new_name: $('renNewName').value.trim(),
        description: $('renDesc').value.trim(),
        location: $('renLoc').value.trim(),
      }),
    });
    closeRenameModal();
    toast(t('renameSaved'), 'ok');
    void refresh();
  } catch (err) {
    toast(err.message, 'err');
  } finally {
    $('btnSaveRename').disabled = false;
  }
};

$('printerGrid').onclick = async (e) => {
  const cp = e.target.closest('[data-copy]');
  if (cp) return void copyText(cp.dataset.copy);
  const rn = e.target.closest('[data-rename]');
  if (rn) return void openRenameModal(rn.dataset.rename);
  const btn = e.target.closest('[data-act]');
  if (!btn) return;
  const { act, name } = btn.dataset;
  if (act === 'delete' && !confirm(t('confirmDeletePrinter', { name }))) return;
  try {
    await api('/api/printers/action', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ name, action: act }),
    });
    toast(`${act}: ${name}`, 'ok');
    void refresh();
  } catch (err) { toast(err.message, 'err'); }
};

$('btnClearJobs').onclick = async () => {
  if (!state.jobs.length) return;
  if (!confirm(t('confirmClearJobs'))) return;
  try {
    await api('/api/jobs/clear-history', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: '{}' });
    toast(t('jobsCleared'), 'ok');
    void refresh(true);
  } catch (err) {
    toast(err.message, 'err');
  }
};

$('jobsList').onclick = async (e) => {
  const btn = e.target.closest('[data-cancel]');
  if (!btn) return;
  try {
    await api('/api/jobs/cancel', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ id: btn.dataset.cancel }),
    });
    toast(`Canceled ${btn.dataset.cancel}`, 'ok');
    void refresh();
  } catch (err) { toast(err.message, 'err'); }
};

const dz = $('dropzone');
dz.onclick = () => $('fileInput').click();
dz.ondragover = (e) => { e.preventDefault(); dz.classList.add('drag'); };
dz.ondragleave = () => dz.classList.remove('drag');
dz.ondrop = (e) => {
  e.preventDefault();
  dz.classList.remove('drag');
  if (e.dataTransfer?.files?.[0]) {
    pickedFile = e.dataTransfer.files[0];
    $('dzTitle').textContent = t('selectedFile', { name: pickedFile.name, kb: (pickedFile.size / 1024).toFixed(1) });
  }
};
$('fileInput').onchange = (e) => {
  if (e.target.files?.[0]) {
    pickedFile = e.target.files[0];
    $('dzTitle').textContent = t('selectedFile', { name: pickedFile.name, kb: (pickedFile.size / 1024).toFixed(1) });
  }
};

$('printForm').onsubmit = async (e) => {
  e.preventDefault();
  if (!pickedFile) return toast(t('pickFileFirst'), 'err');
  if (!$('selPrinter').value) return toast(t('noPrinterOpt'), 'err');
  const fd = new FormData(e.target);
  fd.set('file', pickedFile, pickedFile.name);
  fd.set('fit', e.target.fit.checked ? '1' : '0');
  fd.set('reverse', e.target.reverse.checked ? '1' : '0');
  $('btnPrintSubmit').disabled = true;
  try {
    const r = await api('/api/print', { method: 'POST', body: fd });
    toast(r.message || 'Print job sent', 'ok');
    void refresh();
  } catch (err) { toast(err.message, 'err'); }
  finally { $('btnPrintSubmit').disabled = false; }
};

$('addPrinterForm').onsubmit = async (e) => {
  e.preventDefault();
  try {
    const r = await api('/api/printers/add', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        name: $('addName').value.trim(),
        uri: $('addUri').value.trim(),
        model: $('addModel').value,
        description: $('addDesc').value.trim(),
        location: $('addLoc').value.trim(),
        default: $('addDefault').checked,
      }),
    });
    toast(r.message, 'ok');
    switchTab('print');
    void refresh();
  } catch (err) { toast(err.message, 'err'); }
};

$('cardFront').onchange = (e) => loadCardImage(e.target.files?.[0], (im) => (cardFrontImg = im));
$('cardBack').onchange = (e) => loadCardImage(e.target.files?.[0], (im) => (cardBackImg = im));
$('cardBorder').onchange = () => drawCardSheet();
$('btnDownloadCard').onclick = () => {
  const a = document.createElement('a');
  a.href = $('cardCanvas').toDataURL('image/png');
  a.download = 'ID-Card-2-Sided-A4.png';
  a.click();
};
$('btnPrintCard').onclick = () => {
  if (!cardFrontImg && !cardBackImg) return toast(t('pickCardFirst'), 'err');
  if (!$('cardPrinter').value) return toast(t('noPrinterOpt'), 'err');
  $('cardCanvas').toBlob(async (blob) => {
    const fd = new FormData();
    fd.set('file', blob, 'ID-Card-2-Sided-A4.png');
    fd.set('printer', $('cardPrinter').value);
    fd.set('media', 'A4');
    fd.set('fit', '1');
    fd.set('color', 'mono');
    try {
      await api('/api/print', { method: 'POST', body: fd });
      toast('ID Card sheet sent to printer', 'ok');
      switchTab('print');
      void refresh();
    } catch (err) { toast(err.message, 'err'); }
  }, 'image/png');
};

$('btnToggleAutoAdd').onclick = async () => {
  const act = state.system?.auto_add ? 'auto_add_off' : 'auto_add_on';
  try {
    await api('/api/system/action', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ action: act }) });
    void refresh();
  } catch (err) { toast(err.message, 'err'); }
};
$('btnCheckUpdate').onclick = () => void loadUpdateStatus(true);
$('btnApplyUpdate').onclick = async () => {
  $('btnApplyUpdate').disabled = true;
  toast(t('updApplying'));
  try {
    const r = await api('/api/update/apply', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ force: true }),
    });
    toast(r.updated ? t('updDoneReload') : (r.message || t('updCurrent')), 'ok');
    if (r.updated) setTimeout(() => location.reload(), 4000);
  } catch (err) {
    toast(err.message, 'err');
  } finally {
    $('btnApplyUpdate').disabled = false;
  }
};
$('btnToggleAutoUpd').onclick = async () => {
  const cur = updState?.auto_update ?? state.system?.auto_update ?? true;
  const act = cur ? 'auto_update_off' : 'auto_update_on';
  try {
    await api('/api/system/action', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ action: act }) });
    await loadUpdateStatus(false);
    void refresh();
  } catch (err) { toast(err.message, 'err'); }
};
if ($('btnToggleRaw9100')) {
  $('btnToggleRaw9100').onclick = async () => {
    const act = state.system?.raw9100 ? 'raw9100_off' : 'raw9100_on';
    try {
      await api('/api/system/action', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ action: act }) });
      void refresh(true);
    } catch (err) { toast(err.message, 'err'); }
  };
}
$('btnRestartCups').onclick = async () => {
  try {
    await api('/api/system/action', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ action: 'restart_cups' }) });
    toast('CUPS & Avahi restarted', 'ok');
    void refresh();
  } catch (err) { toast(err.message, 'err'); }
};
$('btnGadgetStart').onclick = async () => {
  try {
    await api('/api/system/action', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ action: 'gadget_start' }) });
    toast('USB Gadget started', 'ok');
    void refresh();
  } catch (err) { toast(err.message, 'err'); }
};
$('btnGadgetStop').onclick = async () => {
  try {
    await api('/api/system/action', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ action: 'gadget_stop' }) });
    toast('USB Gadget stopped', 'ok');
    void refresh();
  } catch (err) { toast(err.message, 'err'); }
};
$('btnToggleGadgetRaw').onclick = async () => {
  const act = state.system?.gadget_raw ? 'gadget_raw_off' : 'gadget_raw_on';
  try {
    await api('/api/system/action', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ action: act }) });
    void refresh();
  } catch (err) { toast(err.message, 'err'); }
};
async function loadLogs() {
  try {
    const n = Number($('logLines')?.value) || 200;
    const { logs } = await api(`/api/logs?source=${encodeURIComponent(logSource)}&n=${n}`);
    $('logsBox').textContent = logs;
    $('logsBox').scrollTop = $('logsBox').scrollHeight;
  } catch (err) { toast(err.message, 'err'); }
}

$('btnGoLogs').onclick = () => switchTab('logs');
$('btnLoadLogs').onclick = () => void loadLogs();
$('logLines').onchange = () => void loadLogs();
$('logSourceTabs').onclick = (e) => {
  const b = e.target.closest('[data-log-src]');
  if (!b) return;
  logSource = b.dataset.logSrc;
  $('logSourceTabs').querySelectorAll('[data-log-src]').forEach((el) => el.classList.toggle('primary', el === b));
  void loadLogs();
};
$('btnToggleCupsDbg').onclick = async () => {
  const act = state.system?.cups_debug ? 'cups_debug_off' : 'cups_debug_on';
  try {
    await api('/api/system/action', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ action: act }) });
    await refresh();
    void loadLogs();
  } catch (err) { toast(err.message, 'err'); }
};
$('btnResetUsb').onclick = async () => {
  try {
    const r = await api('/api/system/action', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ action: 'reset_usb_printers' }) });
    toast(t('usbResetDone') + (r.reset?.length ? `: ${r.reset.join(', ')}` : ''), 'ok');
    void refresh();
    void loadLogs();
  } catch (err) { toast(err.message, 'err'); }
};

let authState = { enabled: false, authenticated: true, username: 'admin', has_password: false, recovery_code: '' };
let showRecCode = false;

function handleAuthLocked() {
  authState.enabled = true;
  authState.authenticated = false;
  if (eventSource) {
    try { eventSource.close(); } catch {}
    eventSource = null;
  }
  $('authOverlay').classList.add('open');
  $('btnLogout').style.display = 'none';
  $('loginPass').value = '';
  $('loginPass').type = 'password';
  if ($('chkShowLoginPw')) $('chkShowLoginPw').checked = false;
  $('loginPass').focus();
}

function renderAuthCard() {
  if ($('authVer')) $('authVer').textContent = authState.version || state.system?.version || '—';
  const pill = $('authPill');
  const pillTxt = $('authPillTxt');
  if (!pill || !pillTxt) return;
  pill.className = `pill ${authState.enabled ? 'ok' : 'warn'}`;
  pillTxt.textContent = authState.enabled ? t('authProtected') : t('authOpen');
  $('btnLogout').style.display = (authState.enabled && authState.authenticated) ? '' : 'none';
  $('cfgAuthCurWrap').style.display = authState.enabled ? '' : 'none';
  $('btnAuthDisable').style.display = authState.enabled ? '' : 'none';
  $('btnAuthSave').textContent = authState.enabled ? t('btnAuthChange') : t('btnAuthEnable');
  if (authState.recovery_code && authState.authenticated) {
    $('authRecoveryBox').style.display = '';
    $('cfgRecoveryCode').textContent = showRecCode ? authState.recovery_code : '••••-••••-••••';
    $('btnToggleRecCode').textContent = showRecCode ? t('btnHide') : t('btnShow');
  } else {
    $('authRecoveryBox').style.display = 'none';
  }
}

async function initAuthAndConnect() {
  try {
    authState = await api('/api/auth/status');
  } catch {
    authState = { enabled: false, authenticated: true, username: 'admin', has_password: false, recovery_code: '' };
  }
  renderAuthCard();
  if (authState.enabled && !authState.authenticated) {
    handleAuthLocked();
  } else {
    $('authOverlay').classList.remove('open');
    connectEvents();
  }
}

function setAuthErr(msg) {
  const el = $('authError');
  if (!msg) { el.style.display = 'none'; el.textContent = ''; return; }
  el.textContent = msg;
  el.style.display = '';
}

document.querySelectorAll('.lang-btn').forEach((btn) => {
  btn.onclick = () => {
    lang = btn.dataset.lang;
    localStorage.setItem('airprint_lang', lang);
    applyLang();
  };
});

$('btnShowForgot').onclick = () => {
  setAuthErr('');
  $('loginForm').style.display = 'none';
  $('forgotPanel').style.display = '';
  $('recCodeInput').focus();
};
$('btnBackLogin').onclick = () => {
  setAuthErr('');
  $('forgotPanel').style.display = 'none';
  $('loginForm').style.display = '';
  $('loginPass').focus();
};

$('chkShowLoginPw').onchange = () => {
  $('loginPass').type = $('chkShowLoginPw').checked ? 'text' : 'password';
};
$('chkShowRecPw').onchange = () => {
  const tp = $('chkShowRecPw').checked ? 'text' : 'password';
  $('recNewPw').type = tp;
  $('recConfPw').type = tp;
};
$('chkShowCfgPw').onchange = () => {
  const tp = $('chkShowCfgPw').checked ? 'text' : 'password';
  $('cfgAuthCurPw').type = tp;
  $('cfgAuthNewPw').type = tp;
  $('cfgAuthConfPw').type = tp;
};

$('loginForm').onsubmit = async (e) => {
  e.preventDefault();
  setAuthErr('');
  try {
    const r = await api('/api/auth/login', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ password: $('loginPass').value }),
    });
    authState = { ...authState, enabled: true, authenticated: true, recovery_code: r.recovery_code || '' };
    $('authOverlay').classList.remove('open');
    $('loginPass').value = '';
    $('loginPass').type = 'password';
    $('chkShowLoginPw').checked = false;
    renderAuthCard();
    connectEvents();
  } catch (err) {
    setAuthErr(err.message);
  }
};

$('recoverForm').onsubmit = async (e) => {
  e.preventDefault();
  setAuthErr('');
  const np = $('recNewPw').value.trim();
  const cp = $('recConfPw').value.trim();
  if (np.length < 4) { setAuthErr(t('errPwShort')); return; }
  if (np !== cp) { setAuthErr(t('errPwMismatch')); return; }
  try {
    const r = await api('/api/auth/recover', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ recovery_code: $('recCodeInput').value.trim(), new_password: np }),
    });
    authState = { enabled: true, authenticated: true, username: r.username || 'admin', has_password: true, recovery_code: r.recovery_code || '' };
    showRecCode = true;
    $('recCodeInput').value = '';
    $('recNewPw').value = '';
    $('recConfPw').value = '';
    $('forgotPanel').style.display = 'none';
    $('loginForm').style.display = '';
    $('authOverlay').classList.remove('open');
    renderAuthCard();
    toast(t('authRecoveredToast'), 'ok');
    connectEvents();
  } catch (err) {
    setAuthErr(err.message);
  }
};

$('btnLogout').onclick = async () => {
  try { await api('/api/auth/logout', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: '{}' }); } catch {}
  toast(t('authLoggedOut'), 'ok');
  handleAuthLocked();
};

$('authConfigForm').onsubmit = async (e) => {
  e.preventDefault();
  const curPw = $('cfgAuthCurPw').value;
  const newPw = $('cfgAuthNewPw').value.trim();
  const confPw = $('cfgAuthConfPw').value.trim();
  if (authState.enabled && !curPw) { toast(t('errCurPwReq'), 'err'); return; }
  if (newPw || !authState.has_password || authState.enabled) {
    if (newPw.length < 4) { toast(t('errPwShort'), 'err'); return; }
    if (newPw !== confPw) { toast(t('errPwMismatch'), 'err'); return; }
  }
  const action = authState.enabled ? 'change' : 'enable';
  try {
    const r = await api('/api/auth/configure', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ action, current_password: curPw, new_password: newPw }),
    });
    authState = { enabled: true, authenticated: true, has_password: true, recovery_code: r.recovery_code || '' };
    showRecCode = true;
    $('cfgAuthCurPw').value = '';
    $('cfgAuthNewPw').value = '';
    $('cfgAuthConfPw').value = '';
    $('chkShowCfgPw').checked = false;
    $('cfgAuthCurPw').type = 'password';
    $('cfgAuthNewPw').type = 'password';
    $('cfgAuthConfPw').type = 'password';
    renderAuthCard();
    toast(action === 'change' ? t('authChangedToast') : t('authEnabledToast'), 'ok');
  } catch (err) {
    toast(err.message, 'err');
  }
};

$('btnAuthDisable').onclick = async () => {
  const curPw = $('cfgAuthCurPw').value;
  if (!curPw) { toast(t('errCurPwReq'), 'err'); $('cfgAuthCurPw').focus(); return; }
  try {
    await api('/api/auth/configure', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ action: 'disable', current_password: curPw }),
    });
    authState.enabled = false;
    authState.authenticated = true;
    $('cfgAuthCurPw').value = '';
    renderAuthCard();
    toast(t('authDisabledToast'), 'ok');
  } catch (err) {
    toast(err.message, 'err');
  }
};

$('btnToggleRecCode').onclick = () => {
  showRecCode = !showRecCode;
  renderAuthCard();
};
$('btnCopyRecCode').onclick = () => {
  if (authState.recovery_code) void copyText(authState.recovery_code);
};
$('btnRegenRecCode').onclick = async () => {
  const curPw = $('cfgAuthCurPw').value;
  if (authState.enabled && !curPw) { toast(t('errCurPwReq'), 'err'); $('cfgAuthCurPw').focus(); return; }
  try {
    const r = await api('/api/auth/configure', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ action: 'regen_code', current_password: curPw }),
    });
    authState.recovery_code = r.recovery_code || '';
    showRecCode = true;
    renderAuthCard();
    toast(t('authRegenToast'), 'ok');
  } catch (err) {
    toast(err.message, 'err');
  }
};

applyLang();
void initAuthAndConnect();
setInterval(() => {
  if (!document.hidden && $('logAutoRefresh')?.checked && $('tab-logs')?.classList.contains('on') && authState.authenticated) {
    void loadLogs();
  }
}, 3000);
