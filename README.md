# TÀI LIỆU PHÂN TÍCH VÀ THIẾT KẾ HỆ THỐNG
## Hệ Thống Quản Lý Bãi Xe Thông Minh Sử Dụng Nhận Dạng Biển Số

---

## MỤC LỤC

1. [Software Requirements Specification (SRS)](#1-software-requirements-specification-srs)
2. [Functional Requirements](#2-functional-requirements)
3. [Non-Functional Requirements](#3-non-functional-requirements)
4. [Use Case Diagram & Specifications](#4-use-case-diagram--specifications)
5. [Data Flow Diagram (DFD)](#5-data-flow-diagram-dfd)
6. [Sequence Diagram](#6-sequence-diagram)
7. [Flowchart](#7-flowchart)
8. [Database Design](#8-database-design)
9. [High-Level Design](#9-high-level-design)
10. [Low-Level Design](#10-low-level-design)
11. [System Architecture](#11-system-architecture)
12. [Algorithms](#12-algorithms)
13. [Testing Strategy](#13-testing-strategy)

---

## 1. SOFTWARE REQUIREMENTS SPECIFICATION (SRS)

### 1.1 Giới Thiệu

**Tên Dự Án:** Hệ Thống Quản Lý Bãi Xe Thông Minh

**Mục Đích:** Phát triển hệ thống tự động hóa quản lý ra vào bãi xe sử dụng công nghệ nhận dạng biển số xe (License Plate Recognition - LPR) dựa trên Deep Learning.

**Phạm Vi:**
- Nhận dạng biển số xe Việt Nam từ hình ảnh
- Quản lý xe vào/ra bãi tự động
- Lưu trữ lịch sử ra vào
- Thống kê và báo cáo

### 1.2 Mô Tả Tổng Quan

Hệ thống sử dụng:
- **YOLOv8**: Phát hiện vị trí biển số xe trong ảnh
- **Tesseract OCR**: Đọc ký tự trên biển số
- **PyQt5**: Giao diện người dùng
- **SQLite**: Cơ sở dữ liệu
- **OpenCV**: Xử lý ảnh

### 1.3 Người Dùng Mục Tiêu

- Nhân viên quản lý bãi xe
- Quản lý bãi xe
- Nhân viên bảo vệ
- Kế toán viên

### 1.4 Ràng Buộc

- Hệ thống chạy trên Windows/Linux
- Yêu cầu có camera hoặc ảnh đầu vào
- Cần model YOLOv8 đã được huấn luyện
- Tesseract OCR phải được cài đặt

---

## 2. FUNCTIONAL REQUIREMENTS

### FR-01: Nhận Dạng Biển Số Xe
**Mô tả:** Hệ thống phải nhận dạng biển số xe Việt Nam từ hình ảnh
- **Input:** Hình ảnh xe (JPG, PNG, BMP)
- **Output:** Chuỗi ký tự biển số và confidence score
- **Processing:**
  - Phát hiện vị trí biển số bằng YOLOv8
  - Tiền xử lý ảnh (resize, threshold, enhance)
  - OCR với Tesseract
  - Validate format biển số VN

### FR-02: Quản Lý Xe Vào Bãi
**Mô tả:** Ghi nhận xe vào bãi với thông tin đầy đủ
- **Input:** Biển số xe, hình ảnh, confidence score
- **Output:** Xác nhận lưu thành công
- **Business Rules:**
  - Kiểm tra xe đã tồn tại trong bãi
  - Ghi nhận thời gian vào
  - Lưu hình ảnh xe

### FR-03: Quản Lý Xe Ra Bãi
**Mô tả:** Ghi nhận xe ra khỏi bãi
- **Input:** Biển số xe
- **Output:** Xác nhận xe đã ra
- **Business Rules:**
  - Kiểm tra xe có trong bãi
  - Ghi nhận thời gian ra
  - Cập nhật trạng thái

### FR-04: Xem Danh Sách Xe Trong Bãi
**Mô tả:** Hiển thị danh sách xe đang đỗ
- **Output:** Bảng danh sách (biển số, thời gian vào, confidence)
- **Features:** Sắp xếp, làm mới real-time

### FR-05: Xem Lịch Sử Ra Vào
**Mô tả:** Hiển thị lịch sử tất cả xe
- **Output:** Bảng lịch sử (biển số, vào, ra, trạng thái)
- **Features:** Tìm kiếm, lọc, xuất báo cáo

### FR-06: Thống Kê Bãi Xe
**Mô tả:** Hiển thị thống kê tổng quan
- **Metrics:**
  - Số xe đang đỗ
  - Tổng số xe trong ngày
  - Thời gian đỗ trung bình

---

## 3. NON-FUNCTIONAL REQUIREMENTS

### NFR-01: Performance
- **Thời gian nhận dạng:** < 3 giây/ảnh
- **Độ chính xác:** ≥ 85% với biển số rõ nét
- **Response time UI:** < 1 giây
- **Database query:** < 500ms

### NFR-02: Usability
- Giao diện trực quan, dễ sử dụng
- Hỗ trợ tiếng Việt
- Feedback rõ ràng cho mọi thao tác
- Hướng dẫn sử dụng đầy đủ

### NFR-03: Reliability
- **Uptime:** 99%
- Tự động backup database
- Error handling toàn diện
- Graceful degradation khi thiếu component

### NFR-04: Maintainability
- Code modular, dễ bảo trì
- Documentation đầy đủ
- Logging chi tiết
- Easy to upgrade model

### NFR-05: Security
- Bảo vệ dữ liệu người dùng
- Backup tự động
- Access control (future)
- Data encryption (future)

### NFR-06: Scalability
- Xử lý được 1000+ bản ghi/ngày
- Database có thể mở rộng
- Support multiple cameras (future)

### NFR-07: Compatibility
- Windows 10/11
- Linux (Ubuntu 20.04+)
- Python 3.8+
- Screen resolution: 1280x720 minimum

---

## 4. USE CASE DIAGRAM & SPECIFICATIONS

### 4.1 Use Case Diagram

```
                    ┌─────────────────────┐
                    │  Parking Management │
                    │      System         │
                    └─────────────────────┘
                              │
        ┌─────────────────────┼─────────────────────┐
        │                     │                     │
        ▼                     ▼                     ▼
┌──────────────┐     ┌──────────────┐     ┌──────────────┐
│   Detect     │     │   Vehicle    │     │   Vehicle    │
│ License Plate│     │    Entry     │     │     Exit     │
└──────────────┘     └──────────────┘     └──────────────┘
        │                     │                     │
        └─────────────────────┴─────────────────────┘
                              │
                    ┌─────────┴─────────┐
                    │                   │
                    ▼                   ▼
            ┌──────────────┐    ┌──────────────┐
            │ View Current │    │ View History │
            │   Vehicles   │    │              │
            └──────────────┘    └──────────────┘
                    │                   │
                    └─────────┬─────────┘
                              │
                              ▼
                    ┌──────────────────┐
                    │  Generate Stats  │
                    └──────────────────┘
                              │
                    ┌─────────┴─────────┐
                    │                   │
                [Staff User]      [Admin User]
```

### 4.2 Use Case Specifications

#### UC-01: Detect License Plate
**Actor:** Staff User
**Precondition:** Hệ thống đã sẵn sàng, model đã load
**Main Flow:**
1. User chọn hình ảnh xe
2. System hiển thị preview ảnh
3. User nhấn "Detect License Plate"
4. System xử lý ảnh với YOLOv8
5. System thực hiện OCR
6. System hiển thị kết quả (biển số + confidence)
**Postcondition:** Biển số được nhận dạng và hiển thị
**Alternative Flow:**
- 4a. Không phát hiện được biển số → Thông báo lỗi
- 5a. OCR thất bại → Yêu cầu ảnh rõ hơn

#### UC-02: Vehicle Entry
**Actor:** Staff User
**Precondition:** Biển số đã được nhận dạng
**Main Flow:**
1. System hiển thị biển số đã detect
2. User nhấn "Vehicle Entry"
3. System kiểm tra xe đã tồn tại
4. System lưu thông tin vào database
5. System hiển thị thông báo thành công
6. System refresh danh sách xe
**Postcondition:** Xe được ghi nhận vào bãi
**Alternative Flow:**
- 3a. Xe đã tồn tại → Cập nhật thông tin
- 4a. Lỗi database → Thông báo lỗi

#### UC-03: Vehicle Exit
**Actor:** Staff User
**Precondition:** Biển số đã được nhận dạng
**Main Flow:**
1. System hiển thị biển số đã detect
2. User nhấn "Vehicle Exit"
3. System kiểm tra xe có trong bãi
4. System cập nhật thời gian ra
5. System tính thời gian đỗ
6. System hiển thị thông báo
**Postcondition:** Xe được ghi nhận ra bãi
**Alternative Flow:**
- 3a. Xe không có trong bãi → Thông báo lỗi

---

## 5. DATA FLOW DIAGRAM (DFD)

### 5.1 Context Diagram (Level 0)

```
                    ┌──────────┐
                    │  Staff   │
                    │  User    │
                    └────┬─────┘
                         │
            Image ───────┼───────► Vehicle Info
            Commands     │         Statistics
                         │
                         ▼
              ┌──────────────────────┐
              │  Parking Management  │
              │       System         │
              └──────────────────────┘
                         │
                         ▼
                  ┌─────────────┐
                  │  Database   │
                  └─────────────┘
```

### 5.2 Level 1 DFD

```
     [User]
       │
       │ Image
       ▼
┌──────────────┐      Detection Result    ┌──────────────┐
│   Process    │─────────────────────────►│   Process    │
│   1.0        │                          │   2.0        │
│ Detect Plate │                          │ Manage Entry │
└──────────────┘                          └──────┬───────┘
                                                 │
                                          Vehicle Data
                                                 │
                                                 ▼
       ┌─────────────────────────────────────────────────┐
       │              D1: Vehicles Database              │
       └─────────────────────────────────────────────────┘
                                                 │
                                          Query Data
                                                 │
       ┌─────────────────┬────────────────────┬─┴────────┐
       │                 │                    │          │
       ▼                 ▼                    ▼          ▼
┌──────────┐     ┌──────────┐        ┌──────────┐  ┌──────────┐
│ Process  │     │ Process  │        │ Process  │  │ Process  │
│  3.0     │     │  4.0     │        │  5.0     │  │  6.0     │
│View      │     │View      │        │Generate  │  │Manage    │
│Current   │     │History   │        │Statistics│  │Exit      │
└──────────┘     └──────────┘        └──────────┘  └──────────┘
```

### 5.3 Level 2 DFD - Process 1.0 (Detect Plate)

```
   [User Input: Image]
           │
           ▼
    ┌─────────────┐
    │   1.1       │
    │ Load Image  │
    └──────┬──────┘
           │ Raw Image
           ▼
    ┌─────────────┐
    │   1.2       │
    │ YOLO Detect │
    └──────┬──────┘
           │ Bounding Box
           ▼
    ┌─────────────┐
    │   1.3       │
    │ Crop Plate  │
    └──────┬──────┘
           │ Plate Image
           ▼
    ┌─────────────┐
    │   1.4       │
    │ Preprocess  │
    └──────┬──────┘
           │ Processed Image
           ▼
    ┌─────────────┐
    │   1.5       │
    │ OCR Extract │
    └──────┬──────┘
           │ Text
           ▼
    ┌─────────────┐
    │   1.6       │
    │  Validate   │
    └──────┬──────┘
           │
           ▼
    [License Plate Number]
```

---

## 6. SEQUENCE DIAGRAM

### 6.1 Sequence: Detect and Entry Vehicle

```
User          UI           Detector      YOLOv8    Tesseract    Database
 │             │               │            │          │           │
 │─Select─────►│               │            │          │           │
 │  Image      │               │            │          │           │
 │             │               │            │          │           │
 │─Click───────►│               │            │          │           │
 │  Detect     │               │            │          │           │
 │             │               │            │          │           │
 │             │─Start─────────►│            │          │           │
 │             │   Thread      │            │          │           │
 │             │               │            │          │           │
 │             │               │─Predict────►│          │           │
 │             │               │            │          │           │
 │             │               │◄─Boxes─────│          │           │
 │             │               │            │          │           │
 │             │               │─Crop───────┤          │           │
 │             │               │  Plate     │          │           │
 │             │               │            │          │           │
 │             │               │─OCR────────┼─────────►│           │
 │             │               │            │          │           │
 │             │               │◄─Text──────┼──────────│           │
 │             │               │            │          │           │
 │             │               │─Validate───┤          │           │
 │             │               │            │          │           │
 │             │◄─Result───────│            │          │           │
 │             │  (plate,conf) │            │          │           │
 │             │               │            │          │           │
 │◄─Display────│               │            │          │           │
 │  Result     │               │            │          │           │
 │             │               │            │          │           │
 │─Click───────►│               │            │          │           │
 │  Entry      │               │            │          │           │
 │             │               │            │          │           │
 │             │─Add Vehicle───┼────────────┼──────────┼──────────►│
 │             │               │            │          │           │
 │             │◄─Success──────┼────────────┼──────────┼───────────│
 │             │               │            │          │           │
 │◄─Confirm────│               │            │          │           │
 │             │               │            │          │           │
```

### 6.2 Sequence: Vehicle Exit

```
User          UI        Database
 │             │            │
 │─Enter───────►│            │
 │ Plate #     │            │
 │             │            │
 │─Click───────►│            │
 │  Exit       │            │
 │             │            │
 │             │─Query──────►│
 │             │ Check IN   │
 │             │            │
 │             │◄─Found─────│
 │             │            │
 │             │─Update─────►│
 │             │ Set OUT    │
 │             │            │
 │             │◄─Success───│
 │             │            │
 │◄─Confirm────│            │
 │             │            │
```

---

## 7. FLOWCHART

### 7.1 Main Detection Flowchart

```
        START
          │
          ▼
    ┌───────────┐
    │ Load Image│
    └─────┬─────┘
          │
          ▼
    ┌───────────┐
    │Image Valid?│
    └─────┬─────┘
          │
     ┌────┴────┐
   NO│         │YES
     │         ▼
     │   ┌───────────┐
     │   │YOLO Detect│
     │   └─────┬─────┘
     │         │
     │         ▼
     │   ┌───────────┐
     │   │Plate Found?│
     │   └─────┬─────┘
     │         │
     │    ┌────┴────┐
     │  NO│         │YES
     │    │         ▼
     │    │   ┌───────────┐
     │    │   │Crop Plate │
     │    │   └─────┬─────┘
     │    │         │
     │    │         ▼
     │    │   ┌───────────┐
     │    │   │Preprocess │
     │    │   │  Image    │
     │    │   └─────┬─────┘
     │    │         │
     │    │         ▼
     │    │   ┌───────────┐
     │    │   │ Tesseract │
     │    │   │    OCR    │
     │    │   └─────┬─────┘
     │    │         │
     │    │         ▼
     │    │   ┌───────────┐
     │    │   │Text Valid?│
     │    │   └─────┬─────┘
     │    │         │
     │    │    ┌────┴────┐
     │    │  NO│         │YES
     │    │    │         ▼
     │    │    │   ┌───────────┐
     │    │    │   │  Return   │
     │    │    │   │  Result   │
     │    │    │   └─────┬─────┘
     │    │    │         │
     ▼    ▼    ▼         ▼
  ┌─────────────────────────┐
  │   Return Error/Result   │
  └───────────┬─────────────┘
              │
              ▼
            END
```

### 7.2 Vehicle Entry/Exit Flowchart

```
        START
          │
          ▼
    ┌───────────┐
    │Get Plate #│
    └─────┬─────┘
          │
          ▼
    ┌───────────┐
    │Entry/Exit?│
    └─────┬─────┘
          │
     ┌────┴────┐
     │         │
   ENTRY      EXIT
     │         │
     ▼         ▼
┌─────────┐ ┌─────────┐
│Check if │ │Check if │
│Exists   │ │In Parking│
└────┬────┘ └────┬────┘
     │           │
     ▼           ▼
┌─────────┐ ┌─────────┐
│Exists?  │ │Found?   │
└────┬────┘ └────┬────┘
     │           │
  YES│NO      YES│NO
     │ │         │ │
     ▼ ▼         ▼ ▼
  ┌──────┐   ┌──────┐
  │Update│   │Error │
  │Record│   │      │
  └───┬──┘   └───┬──┘
      │          │
      │  ┌───────┘
      │  │ │
      ▼  ▼ ▼
  ┌──────────┐
  │  Save    │
  │ Database │
  └─────┬────┘
        │
        ▼
  ┌──────────┐
  │Refresh UI│
  └─────┬────┘
        │
        ▼
       END
```

---

## 8. DATABASE DESIGN

### 8.1 Entity Relationship Diagram (ERD)

```
┌─────────────────────────────────────┐
│           VEHICLES                  │
├─────────────────────────────────────┤
│ PK  id                 INTEGER      │
│ UK  license_plate      TEXT         │
│     entry_time         TEXT         │
│     exit_time          TEXT         │
│     status             TEXT         │
│     image_path         TEXT         │
│     confidence_score   REAL         │
│     created_at         TEXT         │
└─────────────────────────────────────┘
```

### 8.2 Table Specifications

#### Table: vehicles

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | INTEGER | PRIMARY KEY, AUTOINCREMENT | ID tự động tăng |
| license_plate | TEXT | UNIQUE, NOT NULL | Biển số xe |
| entry_time | TEXT | NOT NULL | Thời gian vào |
| exit_time | TEXT | NULL | Thời gian ra |
| status | TEXT | DEFAULT 'IN' | Trạng thái: IN/OUT |
| image_path | TEXT | NULL | Đường dẫn ảnh |
| confidence_score | REAL | NULL | Độ tin cậy (0-1) |
| created_at | TEXT | DEFAULT CURRENT_TIMESTAMP | Thời gian tạo |

### 8.3 Database Indexes

```sql
-- Index for fast lookup by license plate
CREATE INDEX idx_license_plate ON vehicles(license_plate);

-- Index for status queries
CREATE INDEX idx_status ON vehicles(status);

-- Index for time-based queries
CREATE INDEX idx_entry_time ON vehicles(entry_time);
```

### 8.4 Sample Queries

```sql
-- Lấy xe đang trong bãi
SELECT license_plate, entry_time, confidence_score 
FROM vehicles 
WHERE status = 'IN' 
ORDER BY entry_time DESC;

-- Lấy lịch sử theo ngày
SELECT * FROM vehicles 
WHERE DATE(entry_time) = '2025-11-05' 
ORDER BY entry_time DESC;

-- Thống kê số xe trong ngày
SELECT 
    COUNT(*) as total,
    SUM(CASE WHEN status='IN' THEN 1 ELSE 0 END) as currently_in
FROM vehicles 
WHERE DATE(entry_time) = DATE('now');

-- Tính thời gian đỗ trung bình
SELECT AVG(
    JULIANDAY(exit_time) - JULIANDAY(entry_time)
) * 24 as avg_hours
FROM vehicles 
WHERE exit_time IS NOT NULL;
```

---

## 9. HIGH-LEVEL DESIGN

### 9.1 System Architecture

```
┌─────────────────────────────────────────────────────────┐
│                 Presentation Layer                       │
│  ┌────────────────────────────────────────────────────┐ │
│  │              PyQt5 GUI                             │ │
│  │  - Main Window                                     │ │
│  │  - Detection Panel                                 │ │
│  │  - Management Panel                                │ │
│  │  - Statistics Dashboard                            │ │
│  └────────────────────────────────────────────────────┘ │
└────────────────────┬────────────────────────────────────┘
                     │
┌────────────────────┴────────────────────────────────────┐
│                 Business Logic Layer                     │
│  ┌─────────────────────────────────────────────────┐   │
│  │         Application Controllers                  │   │
│  │  - ParkingManagementApp                         │   │
│  │  - Event Handlers                               │   │
│  │  - Validators                                   │   │
│  └─────────────────────────────────────────────────┘   │
│                                                          │
│  ┌─────────────────────────────────────────────────┐   │
│  │         Core Processing                          │   │
│  │  - LicensePlateDetector (QThread)               │   │
│  │  - Image Processor                              │   │
│  │  - OCR Engine                                   │   │
│  └─────────────────────────────────────────────────┘   │
└────────────────────┬────────────────────────────────────┘
                     │
┌────────────────────┴────────────────────────────────────┐
│                 Data Access Layer                        │
│  ┌─────────────────────────────────────────────────┐   │
│  │         DatabaseManager                          │   │
│  │  - CRUD Operations                              │   │
│  │  - Query Builder                                │   │
│  │  - Transaction Management                       │   │
│  └─────────────────────────────────────────────────┘   │
└────────────────────┬────────────────────────────────────┘
                     │
┌────────────────────┴────────────────────────────────────┐
│                 External Components                      │
│  ┌───────────────┐  ┌───────────────┐  ┌────────────┐  │
│  │   YOLOv8      │  │  Tesseract    │  │   SQLite   │  │
│  │   Model       │  │     OCR       │  │  Database  │  │
│  └───────────────┘  └───────────────┘  └────────────┘  │
└─────────────────────────────────────────────────────────┘
```

### 9.2 Component Diagram

```
┌──────────────────────────────────────────────────────┐
│                    GUI Component                      │
│  ┌────────────┐  ┌────────────┐  ┌────────────┐    │
│  │ Detection  │  │Management  │  │ Statistics │    │
│  │   Panel    │  │   Panel    │  │   Panel    │    │
│  └────┬───────┘  └────┬───────┘  └────┬───────┘    │
└───────┼──────────────┼──────────────┼──────────────┘
        │              │              │
        └──────────────┼──────────────┘
                       │
        ┌──────────────▼──────────────┐
        │  Controller Component       │
        │  ┌──────────────────────┐   │
        │  │ParkingManagementApp  │   │
        │  └──────────────────────┘   │
        └──────────────┬──────────────┘
                       │
        ┌──────────────┼──────────────┐
        │              │              │
        ▼              ▼              ▼
┌──────────────┐ ┌──────────────┐ ┌──────────────┐
│  Detection   │ │   Database   │ │    Image     │
│  Component   │ │  Component   │ │  Component   │
│              │ │              │ │              │
│  - YOLO      │ │  - Manager   │ │  - Loader    │
│  - OCR       │ │  - Queries   │ │  - Processor │
│  - Validator │ │  - CRUD      │ │  - Display   │
└──────────────┘ └──────────────┘ └──────────────┘
```

### 9.3 Deployment Diagram

```
┌─────────────────────────────────────────────────┐
│         Client Machine (Windows/Linux)          │
│                                                  │
│  ┌────────────────────────────────────────┐    │
│  │  Application Process                   │    │
│  │  ┌──────────────────────────────────┐  │    │
│  │  │  Python Runtime Environment      │  │    │
│  │  │  - PyQt5                         │  │    │
│  │  │  - OpenCV                        │  │    │
│  │  │  - Ultralytics (YOLOv8)      │  │    │
│  │  │  - PyTesseract                 │  │    │
│  │  └──────────────────────────────────┘  │    │
│  │                                         │    │
│  │  ┌──────────────────────────────────┐  │    │
│  │  │  Application Components          │  │    │
│  │  │  - GUI Layer                     │  │    │
│  │  │  - Business Logic                │  │    │
│  │  │  - Data Access Layer             │  │    │
│  │  └──────────────────────────────────┘  │    │
│  └────────────────────────────────────────┘    │
│                                                  │
│  ┌────────────────────────────────────────┐    │
│  │  Local File System                     │    │
│  │  - best.pt (YOLO Model)                │    │
│  │  - parking_management.db (SQLite)      │    │
│  │  - Vehicle Images                      │    │
│  └────────────────────────────────────────┘    │
│                                                  │
│  ┌────────────────────────────────────────┐    │
│  │  External Binaries                     │    │
│  │  - Tesseract OCR Engine                │    │
│  └────────────────────────────────────────┘    │
└─────────────────────────────────────────────────┘
```

---

## 10. LOW-LEVEL DESIGN

### 10.1 Class Diagram

```
┌─────────────────────────────────────────┐
│         DatabaseManager                  │
├─────────────────────────────────────────┤
│ - db_name: str                          │
├─────────────────────────────────────────┤
│ + __init__()                            │
│ + init_database(): void                 │
│ + add_vehicle(plate, path, conf): bool  │
│ + exit_vehicle(plate): bool             │
│ + get_all_vehicles(): list              │
│ + get_current_vehicles(): list          │
└─────────────────────────────────────────┘
                    △
                    │ uses
                    │
┌─────────────────────────────────────────┐
│    EnhancedLicensePlateDetector         │
│           (QThread)                     │
├─────────────────────────────────────────┤
│ - model: YOLO                           │
│ - image_path: str                       │
├─────────────────────────────────────────┤
│ + load_model(): void                    │
│ + set_image(path): void                 │
│ + run(): void                           │
│ + enhanced_ocr(img): str                │
│ + validate_vietnamese_plate(txt): bool  │
├─────────────────────────────────────────┤
│ signals:                                │
│ • result_ready(str, ndarray, float)     │
│ • progress_update(int)                  │
└─────────────────────────────────────────┘
                    △
                    │ uses
                    │
┌─────────────────────────────────────────┐
│      ParkingManagementApp               │
│         (QMainWindow)                   │
├─────────────────────────────────────────┤
│ - db: DatabaseManager                   │
│ - detector: LicensePlateDetector        │
│ - current_license_plate: str            │
│ - current_confidence: float             │
│ - UI components: QWidget[]              │
├─────────────────────────────────────────┤
│ + __init__()                            │
│ + init_ui(): void                       │
│ + create_detection_panel(): QFrame      │
│ + create_management_panel(): QFrame     │
│ + load_image(): void                    │
│ + detect_license_plate(): void          │
│ + on_detection_result(str, arr, f): void│
│ + vehicle_entry(): void                 │
│ + vehicle_exit(): void                  │
│ + refresh_vehicle_list(): void          │
│ + update_progress(int): void            │
│ + apply_modern_style(): void            │
└─────────────────────────────────────────┘
```

### 10.2 Method Specifications

#### DatabaseManager.add_vehicle()

```python
def add_vehicle(self, license_plate: str, 
                image_path: str = None, 
                confidence: float = None) -> bool
"""
Add vehicle to parking database

Parameters:
    license_plate (str): Vehicle license plate number
    image_path (str, optional): Path to vehicle image
    confidence (float, optional): Detection confidence score (0-1)

Returns:
    bool: True if successful, False otherwise

Raises:
    sqlite3.Error: If database operation fails

Algorithm:
    1. Get current timestamp
    2. Prepare SQL INSERT OR REPLACE statement
    3. Execute with parameters
    4. Commit transaction
    5. Return success status

Time Complexity: O(1)
Space Complexity: O(1)
"""
```

#### EnhancedLicensePlateDetector.enhanced_ocr()

```python
def enhanced_ocr(self, plate_img: np.ndarray) -> str
"""
Enhanced OCR processing for Vietnamese license plates

Parameters:
    plate_img (ndarray): Cropped license plate image

Returns:
    str: Extracted license plate text or None

Algorithm:
    1. Convert to grayscale
    2. Resize to optimal OCR size (50-80px height)
    3. Apply 3 preprocessing methods:
       - OTSU thresholding
       - Adaptive thresholding
       - CLAHE + OTSU
    4. Try 3 OCR configs (PSM 6, 7, 8)
    5. Collect all candidates
    6. Vote for most common valid result
    7. Return best candidate

Time Complexity: O(n*m) where n=preprocessing methods, m=OCR configs
Space Complexity: O(k) where k=number of candidates
"""
```

### 10.3 State Diagram - Vehicle Status

```
                    ┌─────────┐
                    │  START  │
                    └────┬────┘
                         │
                         ▼
                  ┌─────────────┐
                  │ NOT_ENTERED │
                  └──────┬──────┘
                         │
                    entry_vehicle()
                         │
                         ▼
                  ┌─────────────┐
        ┌─────────│     IN      │
        │         └──────┬──────┘
        │                │
   entry_vehicle()  exit_vehicle()
    (replace)            │
        │                ▼
        │         ┌─────────────┐
        └────────►│    OUT      │
                  └──────┬──────┘
                         │
                         ▼
                    ┌─────────┐
                    │   END   │
                    └─────────┘
```

### 10.4 Activity Diagram - Detection Process

```
        ┌─────────────┐
        │   START     │
        └──────┬──────┘
               │
               ▼
        ┌─────────────┐
        │ Load Image  │
        └──────┬──────┘
               │
               ▼
        ┌─────────────┐
        │Convert RGB  │
        └──────┬──────┘
               │
               ├────────────────────┐
               │                    │
               ▼                    ▼
        ┌─────────────┐      ┌─────────────┐
        │YOLO Predict │      │Show Progress│
        └──────┬──────┘      └─────────────┘
               │
               ▼
        ┌─────────────┐
        │ For Each    │
        │   Box       │
        └──────┬──────┘
               │
               ▼
        ┌─────────────┐
        │ Crop Plate  │
        └──────┬──────┘
               │
               ├────────────────────┐
               │                    │
               ▼                    ▼
        ┌─────────────┐      ┌─────────────┐
        │Preprocess   │      │  Resize     │
        │  (3 methods)│      │             │
        └──────┬──────┘      └─────────────┘
               │
               ▼
        ┌─────────────┐
        │ OCR         │
        │(3 configs)  │
        └──────┬──────┘
               │
               ▼
        ┌─────────────┐
        │ Vote Best   │
        │ Candidate   │
        └──────┬──────┘
               │
               ▼
        ┌─────────────┐
        │  Validate   │
        │   Format    │
        └──────┬──────┘
               │
        ┌──────┴──────┐
        │             │
       YES           NO
        │             │
        ▼             ▼
  ┌──────────┐  ┌──────────┐
  │Return    │  │Continue  │
  │Result    │  │Loop      │
  └────┬─────┘  └────┬─────┘
       │             │
       └──────┬──────┘
              │
              ▼
       ┌─────────────┐
       │   END       │
       └─────────────┘
```

---

## 11. SYSTEM ARCHITECTURE

### 11.1 Architectural Pattern: Layered Architecture

```
┌────────────────────────────────────────────────────────┐
│                  PRESENTATION LAYER                     │
│  ┌──────────────────────────────────────────────────┐  │
│  │  User Interface (PyQt5)                          │  │
│  │  - Windows, Dialogs, Widgets                     │  │
│  │  - Event Handlers                                │  │
│  │  - Data Binding                                  │  │
│  └──────────────────────────────────────────────────┘  │
└────────────────────────────────────────────────────────┘
                         │ API Calls
                         ▼
┌────────────────────────────────────────────────────────┐
│                   APPLICATION LAYER                     │
│  ┌──────────────────────────────────────────────────┐  │
│  │  Business Logic                                  │  │
│  │  - Workflow Management                           │  │
│  │  - Validation Rules                              │  │
│  │  - Business Rules                                │  │
│  └──────────────────────────────────────────────────┘  │
└────────────────────────────────────────────────────────┘
                         │
                         ▼
┌────────────────────────────────────────────────────────┐
│                   DOMAIN LAYER                          │
│  ┌──────────────────────────────────────────────────┐  │
│  │  Core Services                                   │  │
│  │  - Detection Service (YOLO + OCR)                │  │
│  │  - Image Processing Service                      │  │
│  │  - Validation Service                            │  │
│  └──────────────────────────────────────────────────┘  │
└────────────────────────────────────────────────────────┘
                         │
                         ▼
┌────────────────────────────────────────────────────────┐
│              DATA ACCESS LAYER                          │
│  ┌──────────────────────────────────────────────────┐  │
│  │  Data Management                                 │  │
│  │  - Database Manager                              │  │
│  │  - Repository Pattern                            │  │
│  │  - Query Builder                                 │  │
│  └──────────────────────────────────────────────────┘  │
└────────────────────────────────────────────────────────┘
                         │
                         ▼
┌────────────────────────────────────────────────────────┐
│              INFRASTRUCTURE LAYER                       │
│  ┌──────────────────────────────────────────────────┐  │
│  │  External Dependencies                           │  │
│  │  - SQLite Database                               │  │
│  │  - File System                                   │  │
│  │  - YOLOv8 Model                                  │  │
│  │  - Tesseract OCR                                 │  │
│  └──────────────────────────────────────────────────┘  │
└────────────────────────────────────────────────────────┘
```

### 11.2 Architectural Decisions

| Decision | Rationale | Trade-offs |
|----------|-----------|------------|
| **Layered Architecture** | Clear separation of concerns, maintainability | Slight performance overhead |
| **SQLite Database** | Lightweight, no server needed, portable | Limited concurrency |
| **PyQt5 for GUI** | Rich widgets, cross-platform, mature | Large binary size |
| **YOLOv8 for Detection** | State-of-art accuracy, fast inference | Requires GPU for best performance |
| **Tesseract OCR** | Open-source, widely used, good accuracy | Sensitive to image quality |
| **QThread for Processing** | Non-blocking UI, responsive | Complexity in thread management |

### 11.3 Design Patterns Used

#### 11.3.1 Singleton Pattern - DatabaseManager
```python
class DatabaseManager:
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
```

#### 11.3.2 Observer Pattern - Qt Signals/Slots
```python
# Signal emission
self.result_ready.emit(license_text, image, confidence)

# Slot connection
self.detector.result_ready.connect(self.on_detection_result)
```

#### 11.3.3 Strategy Pattern - OCR Processing
```python
# Multiple preprocessing strategies
strategies = [otsu_threshold, adaptive_threshold, clahe_enhance]
for strategy in strategies:
    result = strategy(image)
    candidates.append(ocr(result))
```

#### 11.3.4 Repository Pattern - Data Access
```python
class VehicleRepository:
    def add(self, vehicle): pass
    def update(self, vehicle): pass
    def find_by_plate(self, plate): pass
    def find_all_in_parking(self): pass
```

---

## 12. ALGORITHMS

### 12.1 License Plate Detection Algorithm

```python
Algorithm: detect_license_plate(image_path)
Input: Path to vehicle image
Output: (license_plate_text, confidence_score, annotated_image)

1. Load image from file
   IF image is None:
       RETURN ("Error: Cannot load image", 0.0, None)

2. Convert image to RGB format

3. Run YOLO prediction with confidence threshold 0.3
   results = yolo_model.predict(image)

4. Initialize variables:
   best_plate = None
   best_confidence = 0.0
   best_text = None

5. FOR each detection result in results:
      FOR each bounding box in result.boxes:
          a. Extract coordinates (x1, y1, x2, y2)
          b. Get confidence score
          
          IF confidence > best_confidence:
              c. Crop plate region from image
              d. Apply enhanced_ocr() on cropped plate
              e. Validate plate format
              
              IF text is valid:
                  best_plate = cropped_image
                  best_confidence = confidence
                  best_text = text
                  
              f. Draw bounding box and text on original image

6. IF best_text exists:
       RETURN (best_text, best_confidence, annotated_image)
   ELSE:
       RETURN ("No plate detected", 0.0, annotated_image)

Time Complexity: O(n*m*k) where:
  n = number of detections
  m = preprocessing methods
  k = OCR configurations
Space Complexity: O(w*h) for image storage
```

### 12.2 Enhanced OCR Algorithm

```python
Algorithm: enhanced_ocr(plate_image)
Input: Cropped license plate image (numpy array)
Output: Recognized text string or None

1. Convert plate_image to grayscale

2. Resize image for optimal OCR:
   IF height < 50:
       scale = 50 / height
       resize to (width * scale, 50)
   ELSE IF height > 100:
       scale = 80 / height
       resize to (width * scale, 80)

3. Create preprocessing methods array:
   methods = [
       otsu_threshold(gray),
       adaptive_threshold(gray),
       clahe_enhance(gray)
   ]

4. Create OCR configurations array:
   configs = [
       '--oem 3 --psm 7 -c tessedit_char_whitelist=...',
       '--oem 3 --psm 8 -c tessedit_char_whitelist=...',
       '--oem 3 --psm 6 -c tessedit_char_whitelist=...'
   ]

5. Initialize candidates = []

6. FOR each processed_image in methods:
       FOR each config in configs:
           TRY:
               text = pytesseract.image_to_string(processed_image, config)
               cleaned_text = remove_non_alphanumeric(text)
               
               IF length(cleaned_text) >= 6:
                   candidates.append(cleaned_text)
           CATCH exception:
               continue

7. IF candidates is not empty:
       counter = count_occurrences(candidates)
       
       FOR each (candidate, count) in counter sorted by count:
           IF validate_vietnamese_plate(candidate):
               RETURN candidate

8. RETURN None

Time Complexity: O(m*k*p) where:
  m = preprocessing methods (3)
  k = OCR configs (3)
  p = OCR processing time
Space Complexity: O(m + c) where c = candidates
```

### 12.3 Vietnamese Plate Validation Algorithm

```python
Algorithm: validate_vietnamese_plate(text)
Input: Text string to validate
Output: Boolean (True if valid, False otherwise)

1. IF text is empty OR length(text) < 6:
       RETURN False

2. Remove all non-alphanumeric characters:
   text = regex_replace(text, '[^A-Z0-9]', '')

3. Define Vietnamese plate patterns:
   patterns = [
       '^[0-9]{2}[A-Z]{1,2}[0-9]{4,5},    # 29A12345
       '^[0-9]{2}[A-Z]{1}[0-9]{1}[0-9]{4}, # 30G112345
       '^[A-Z]{2}[0-9]{4,5}                # AA12345
   ]

4. FOR each pattern in patterns:
       IF regex_match(text, pattern):
           RETURN True

5. Additional validation:
   has_letter = any character is alphabetic
   has_number = any character is numeric
   valid_length = 6 <= length(text) <= 10

6. RETURN (has_letter AND has_number AND valid_length)

Time Complexity: O(n*p) where:
  n = length of text
  p = number of patterns
Space Complexity: O(1)
```

### 12.4 Database Query Optimization

```python
Algorithm: get_vehicles_with_caching()
Input: None
Output: List of vehicles

1. Initialize cache with TTL (Time To Live)

2. cache_key = "current_vehicles"

3. IF cache.exists(cache_key):
       RETURN cache.get(cache_key)

4. Execute SQL query:
   SELECT license_plate, entry_time, confidence_score
   FROM vehicles
   WHERE status = 'IN'
   ORDER BY entry_time DESC

5. results = fetch_all()

6. cache.set(cache_key, results, ttl=60 seconds)

7. RETURN results

Time Complexity: 
  - Cache hit: O(1)
  - Cache miss: O(log n) with index
Space Complexity: O(n)
```

---

## 13. TESTING STRATEGY

### 13.1 Testing Pyramid

```
                   ┌─────────────┐
                   │  Manual     │
                   │   Tests     │  5%
                   └─────────────┘
              ┌─────────────────────┐
              │   Integration Tests │  25%
              └─────────────────────┘
         ┌─────────────────────────────┐
         │      Unit Tests             │  70%
         └─────────────────────────────┘
```

### 13.2 Unit Test Cases

#### Test Suite: DatabaseManager

| Test Case ID | Test Name | Input | Expected Output | Priority |
|--------------|-----------|-------|-----------------|----------|
| UT-DB-01 | test_add_vehicle_success | Valid plate | True | High |
| UT-DB-02 | test_add_duplicate_vehicle | Existing plate | Replace record | High |
| UT-DB-03 | test_exit_vehicle_exists | Valid plate IN status | True | High |
| UT-DB-04 | test_exit_vehicle_not_exists | Non-existent plate | False | Medium |
| UT-DB-05 | test_get_current_vehicles | Multiple vehicles | List of IN vehicles | High |
| UT-DB-06 | test_database_migration | Old schema DB | Upgraded schema | High |

#### Test Suite: LicensePlateDetector

| Test Case ID | Test Name | Input | Expected Output | Priority |
|--------------|-----------|-------|-----------------|----------|
| UT-LP-01 | test_load_model_success | Valid model path | Model loaded | Critical |
| UT-LP-02 | test_load_model_failure | Invalid path | Error handled | High |
| UT-LP-03 | test_detect_valid_plate | Clear plate image | Valid plate text | Critical |
| UT-LP-04 | test_detect_no_plate | No plate image | "No plate detected" | High |
| UT-LP-05 | test_detect_blurry_plate | Blurry image | Low confidence | Medium |
| UT-LP-06 | test_validate_vn_plate_valid | "29A12345" | True | High |
| UT-LP-07 | test_validate_vn_plate_invalid | "ABC" | False | High |
| UT-LP-08 | test_ocr_multiple_methods | Plate image | Best result | High |

### 13.3 Integration Test Cases

| Test Case ID | Test Name | Description | Priority |
|--------------|-----------|-------------|----------|
| IT-01 | test_full_entry_flow | Load image → Detect → Entry → Verify DB | Critical |
| IT-02 | test_full_exit_flow | Detect existing vehicle → Exit → Verify DB | Critical |
| IT-03 | test_ui_detection_integration | UI button → Detector → Update UI | High |
| IT-04 | test_database_ui_sync | DB update → UI refresh | High |
| IT-05 | test_concurrent_operations | Multiple detections simultaneously | Medium |

### 13.4 System Test Cases

| Test Case ID | Scenario | Steps | Expected Result |
|--------------|----------|-------|-----------------|
| ST-01 | Complete vehicle entry | 1. Launch app<br>2. Load image<br>3. Click detect<br>4. Click entry | Vehicle recorded in DB |
| ST-02 | Complete vehicle exit | 1. Detect existing vehicle<br>2. Click exit | Status updated to OUT |
| ST-03 | View statistics | 1. Add multiple vehicles<br>2. Check current count | Correct count displayed |
| ST-04 | Handle invalid image | 1. Load corrupt image<br>2. Click detect | Error message shown |
| ST-05 | Performance test | Process 100 images | < 5 min total time |

### 13.5 Test Implementation Example

```python
import unittest
import sqlite3
from database_manager import DatabaseManager

class TestDatabaseManager(unittest.TestCase):
    
    def setUp(self):
        """Set up test database"""
        self.db = DatabaseManager()
        self.db.db_name = "test_parking.db"
        self.db.init_database()
    
    def tearDown(self):
        """Clean up test database"""
        import os
        if os.path.exists("test_parking.db"):
            os.remove("test_parking.db")
    
    def test_add_vehicle_success(self):
        """Test adding a new vehicle"""
        result = self.db.add_vehicle("29A12345", None, 0.95)
        self.assertTrue(result)
        
        # Verify in database
        conn = sqlite3.connect(self.db.db_name)
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM vehicles WHERE license_plate = ?",
            ("29A12345",)
        )
        record = cursor.fetchone()
        conn.close()
        
        self.assertIsNotNone(record)
        self.assertEqual(record[1], "29A12345")
        self.assertEqual(record[4], "IN")
    
    def test_exit_vehicle_success(self):
        """Test vehicle exit"""
        # First add vehicle
        self.db.add_vehicle("29A12345", None, 0.95)
        
        # Then exit
        result = self.db.exit_vehicle("29A12345")
        self.assertTrue(result)
        
        # Verify status
        conn = sqlite3.connect(self.db.db_name)
        cursor = conn.cursor()
        cursor.execute(
            "SELECT status FROM vehicles WHERE license_plate = ?",
            ("29A12345",)
        )
        status = cursor.fetchone()[0]
        conn.close()
        
        self.assertEqual(status, "OUT")
    
    def test_get_current_vehicles(self):
        """Test getting vehicles in parking"""
        # Add multiple vehicles
        self.db.add_vehicle("29A11111", None, 0.90)
        self.db.add_vehicle("29B22222", None, 0.85)
        self.db.add_vehicle("29C33333", None, 0.92)
        
        # Exit one vehicle
        self.db.exit_vehicle("29B22222")
        
        # Get current vehicles
        current = self.db.get_current_vehicles()
        
        self.assertEqual(len(current), 2)
        plates = [v[0] for v in current]
        self.assertIn("29A11111", plates)
        self.assertIn("29C33333", plates)
        self.assertNotIn("29B22222", plates)

if __name__ == '__main__':
    unittest.main()
```

### 13.6 Performance Testing

```python
import time
import numpy as np

def test_detection_performance():
    """Test detection speed"""
    detector = EnhancedLicensePlateDetector()
    
    # Test with 100 images
    times = []
    for i in range(100):
        start = time.time()
        detector.set_image(f"test_images/img_{i}.jpg")
        detector.run()
        end = time.time()
        times.append(end - start)
    
    avg_time = np.mean(times)
    max_time = np.max(times)
    min_time = np.min(times)
    
    print(f"Average detection time: {avg_time:.2f}s")
    print(f"Max detection time: {max_time:.2f}s")
    print(f"Min detection time: {min_time:.2f}s")
    
    # Assert performance requirements
    assert avg_time < 3.0, "Average detection time exceeds 3 seconds"
```

### 13.7 Test Coverage Goals

| Component | Target Coverage | Current Coverage |
|-----------|----------------|------------------|
| DatabaseManager | 90% | - |
| LicensePlateDetector | 85% | - |
| ParkingManagementApp | 75% | - |
| OCR Processing | 80% | - |
| Validation | 95% | - |
| **Overall** | **85%** | - |

---

## 14. ADDITIONAL DOCUMENTATION

### 14.1 Installation Guide

```bash
# 1. Install Python dependencies
pip install PyQt5 opencv-python pytesseract ultralytics numpy

# 2. Install Tesseract OCR
# Windows: Download from https://github.com/UB-Mannheim/tesseract/wiki
# Linux: sudo apt-get install tesseract-ocr
# macOS: brew install tesseract

# 3. Place YOLO model
# Copy best.pt to application directory

# 4. Run application
python parking_management.py
```

### 14.2 Configuration

```python
# config.py
class Config:
    # Database
    DB_NAME = "parking_management.db"
    
    # Model
    MODEL_PATH = "best.pt"
    CONFIDENCE_THRESHOLD = 0.3
    
    # OCR
    TESSERACT_PATH = r"C:\Program Files\Tesseract-OCR\tesseract.exe"  # Windows
    OCR_LANGUAGE = "eng"
    
    # UI
    WINDOW_WIDTH = 1400
    WINDOW_HEIGHT = 900
    
    # Processing
    MAX_IMAGE_SIZE = (1920, 1080)
    OCR_MIN_HEIGHT = 50
    OCR_MAX_HEIGHT = 80
```

### 14.3 Error Codes

| Code | Description | Action |
|------|-------------|--------|
| E001 | Model not found | Check best.pt exists |
| E002 | Tesseract not installed | Install Tesseract OCR |
| E003 | Database connection failed | Check file permissions |
| E004 | Invalid image format | Use JPG/PNG format |
| E005 | No plate detected | Try clearer image |
| E006 | OCR failed | Improve image quality |
| E007 | Validation failed | Check plate format |

### 14.4 API Documentation

```python
class DatabaseManager:
    """
    Manages all database operations for parking management.
    
    Methods:
        add_vehicle(plate, path, conf) -> bool
            Add a new vehicle entry
            
        exit_vehicle(plate) -> bool
            Mark vehicle as exited
            
        get_current_vehicles() -> list
            Get all vehicles currently in parking
            
        get_all_vehicles() -> list
            Get complete vehicle history
    """
```

### 14.5 Maintenance Procedures

**Daily:**
- Check disk space
- Verify database integrity
- Review error logs

**Weekly:**
- Backup database
- Clean old images
- Update statistics

**Monthly:**
- Optimize database
- Update model if available
- Review system performance

---

## 15. CONCLUSION

### 15.1 System Summary

Hệ thống Quản Lý Bãi Xe Thông Minh là một giải pháp hoàn chỉnh sử dụng Deep Learning để tự động hóa quá
