# Anomaly Detection Web Application

Web-based interface สำหรับตรวจหา Anomaly ในข้อมูลทางการเงิน โดยใช้ Hybrid Anomaly Detection Engine (IQR fence + Rolling Window + Isolation Forest)

Repository: https://github.com/kaebmoo/anomaly_web
รายละเอียดวิธีตรวจจับ พร้อมภาพประกอบ อ่านได้ที่ [HOW.md](HOW.md)

## 🎯 คุณสมบัติหลัก

### 1. **Upload & Auto-Detection**
- รองรับไฟล์ CSV, Excel (.xlsx, .xlsm) อัปโหลดหลายไฟล์พร้อมกันได้
- รองรับทั้ง **Long Format** และ **Crosstab Format**
- Auto-detect columns และแนะนำการตั้งค่า
- แสดง preview ข้อมูล พร้อม statistics

### 2. **Interactive Configuration**
- เลือก input mode (Long/Crosstab)
- เลือก columns สำหรับ dimensions, date, value
- Auto-suggest numeric columns
- กำหนด parameters สำหรับ anomaly detection
- บันทึกและโหลด configuration templates

### 3. **Anomaly Detection**
- **Time Series Analysis**: Rolling Window method
- **Peer Group Analysis**: Isolation Forest (optional)
- Real-time progress tracking
- Crosstab report พร้อมการทาสีตาม anomaly

### 4. **Master Data Join**
- Upload master เอง (หน่วยงาน, product, GL revenue/expense ฯลฯ) ระบบจำไว้ใช้ซ้ำ
- เลือกว่าจะ join master ไหน ด้วย key ไหน และดึงคอลัมน์อะไรมาเติมในรายงาน
- Join หลังคำนวณเสร็จ เพิ่มได้แค่คอลัมน์คำอธิบาย ตัวเลขไม่เปลี่ยน (มีชีต Join_Summary ยืนยัน)

### 5. **Output Management**
- Auto-generate filename พร้อม timestamp
- Download Excel report
- Browse & manage input/output files
- เก็บประวัติการทำงาน

## 📦 Installation

### ข้อกำหนด
- Python 3.10 ถึง 3.12 (`requirements.txt` ปักเวอร์ชัน pandas/numpy ที่ยังไม่มี wheel สำหรับ 3.13 ขึ้นไป)

### 1. Clone repository
```bash
git clone https://github.com/kaebmoo/anomaly_web.git
cd anomaly_web
```

### 2. สร้าง virtual environment
```bash
python3 -m venv venv
source venv/bin/activate  # สำหรับ Mac/Linux
# หรือ
venv\Scripts\activate  # สำหรับ Windows
```

### 3. ติดตั้ง dependencies
```bash
pip install -r requirements.txt
```

### 4. Directories
ไม่ต้องสร้างเอง แอปจะสร้าง `uploads/`, `outputs/`, `configs/`, `progress/`, `masters/` ให้อัตโนมัติตอนรันครั้งแรก โฟลเดอร์เหล่านี้อยู่ใน `.gitignore` แล้ว

## 🚀 การใช้งาน

### เริ่มต้น Web Application

```bash
python app.py
```

เปิด browser ไปที่: `http://localhost:9000` (แอป bind ที่ `0.0.0.0:9000` เครื่องอื่นในวงเดียวกันเข้าถึงได้)

### ขั้นตอนการใช้งาน

#### **Step 1: Upload File**
1. เลือกไฟล์ CSV หรือ Excel
2. เลือก Input Mode:
   - **Long Format**: ข้อมูลที่มี columns แยก (YEAR, MONTH, VALUE, ...)
   - **Crosstab Format**: ข้อมูลรูปแบบ pivot table (rows เป็น items, columns เป็นเดือน)
3. ใส่รายละเอียด (optional) เช่น "Expense Data 2024"
4. กด Upload

#### **Step 2: Preview & Configure**
1. ดู preview ข้อมูล (100 แถวแรก)
2. ระบบจะ auto-detect:
   - **Numeric Columns**: แนะนำเป็น VALUE column
   - **Date Columns**: แนะนำเป็น YEAR/MONTH
   - **Text Columns**: แนะนำเป็น Dimensions
3. ปรับแต่ง configuration:
   - **Input Mode Settings**
     - Long: เลือก YEAR, MONTH columns
     - Crosstab: เลือก ID variables, date columns
   - **Target Column**: column ที่ต้องการตรวจหา anomaly
   - **Dimensions**: columns สำหรับจัดกลุ่มข้อมูล
   - **Detection Options**:
     - ✓ Time Series Analysis (แนะนำ)
     - ✓ Peer Group Analysis (ใช้เวลานาน)
   - **Parameters**:
     - Rolling Window: 3-12 เดือน (default: 3)
     - Min History: 3-6 เดือน (default: 3)

4. (Optional) เติมข้อมูลจาก Master ดูหัวข้อ [Master Data Join](#-master-data-join)
5. (Optional) บันทึก configuration เป็น template เพื่อใช้งานภายหลัง

#### **Step 3: Run Detection**
1. กด "Run Anomaly Detection"
2. ติดตามความคืบหน้า:
   - Loading data...
   - Preprocessing...
   - Time Series Analysis... (30-50%)
   - Peer Group Analysis... (50-70%) - ถ้าเปิดใช้งาน
   - Generating Report... (70-95%)
   - Saving... (95-100%)
3. รอจนเสร็จ (อาจใช้เวลา 1-10 นาที ขึ้นอยู่กับขนาดข้อมูล)

#### **Step 4: Download & Review**
1. Download Excel file
2. เปิดดู Report ที่มี sheets:
   - **Crosstab_Report**: ตารางสรุป พร้อมทาสีตาม anomaly
   - **Full_Audit_Log (Time)**: รายละเอียด Time Series anomalies
   - **Full_Audit_Log (Peer)**: รายละเอียด Peer Group anomalies (ถ้ามี)
   - **Peer_Crosstab_Report**: Peer Group crosstab (ถ้ามี)
   - **Join_Summary**: สรุปการ join master (ถ้าเลือก master ไว้)

#### **Step 5: History & Re-run**
1. เข้าหน้า "History"
2. ดู input files และ output files ทั้งหมด
3. สามารถ:
   - Re-run anomaly detection ด้วย config ใหม่
   - Download output files เก่า
   - ลบไฟล์ที่ไม่ต้องการ

## 🔗 Master Data Join

ใช้เติมชื่อ/คำอธิบายข้างรหัสในรายงาน เช่น ชื่อหน่วยงานข้าง `COST_CENTER` ชื่อ product ข้าง `PRODUCT_KEY`

1. เมนู **Master Data** → upload ไฟล์ CSV/Excel (แถวแรกเป็นชื่อคอลัมน์ มี key + คอลัมน์คำอธิบาย) ทำครั้งเดียว ระบบจำไว้
2. หน้ากำหนดค่า ส่วนที่ 5 **เติมข้อมูลจาก Master** → เลือก master, จับคู่คอลัมน์รายงานกับ key ใน master (หลายคู่ได้ ถ้า key มีหลายคอลัมน์), ติ๊กคอลัมน์ที่จะดึงมา
3. กด **ตรวจสอบการจับคู่** เพื่อดู % ที่ match และตัวอย่าง key ที่ไม่พบ ก่อนรัน
4. กด **เริ่มวิเคราะห์** ได้ไฟล์ Excel ใหม่ที่มีคอลัมน์ชื่อวางถัดจากคอลัมน์ key

**ต้องรันใหม่** ไฟล์ Excel ที่ออกไปแล้วจะไม่ถูกแก้ ถ้าใช้ไฟล์ input และค่าตั้งเดิม ตัวเลขจะเท่ารายงานเดิมทุกช่อง

**กติกาที่ทำให้ตัวเลขไม่เปลี่ยน**
- Join หลังคำนวณ anomaly และทาสีเสร็จแล้ว เป็น left join แถวรายงานไม่หาย
- Key ใน master ซ้ำแต่ค่าต่างกัน → ระบบหยุดและบอก key ที่ซ้ำ (แถวที่ซ้ำเป๊ะทุกคอลัมน์ตัดทิ้งให้เอง)
- Key ทั้งสองฝั่งถูกตัดช่องว่าง และ `101.0` ถือเท่ากับ `101` ก่อนเทียบ (ไม่เติม 0 นำหน้า: `0101` ≠ `101`)
- หลัง join ตรวจซ้ำว่าจำนวนแถวและผลรวมทุกคอลัมน์ตัวเลขเท่าเดิม ไม่เท่า → ไม่ออกรายงาน
- Key ของรายงานต้องเป็นหนึ่งใน Crosstab Report Dimensions
- แถวที่ไม่พบใน master แสดง `(ไม่พบใน master)`

ชีต **Join_Summary** แสดงต่อชีต: master ที่ใช้, % match, key ที่ไม่พบ, checksum (ผลรวมทุกคอลัมน์ตัวเลข) ก่อน/หลัง join

Join ใช้กับชีต Crosstab_Report และ Full_Audit_Log ทั้งสองแบบ ยังไม่รวม Peer_Crosstab_Report

## 📊 รูปแบบข้อมูลที่รองรับ

### Long Format (แนะนำ)
```csv
YEAR,MONTH,GROUP_NAME,GL_CODE,GL_NAME,EXPENSE_VALUE
2024,1,IT,5001,Software License,50000
2024,1,IT,5002,Hardware,30000
2024,2,IT,5001,Software License,52000
...
```

### Crosstab Format
```csv
GROUP_NAME,GL_CODE,GL_NAME,2024-01,2024-02,2024-03
IT,5001,Software License,50000,52000,51000
IT,5002,Hardware,30000,32000,31000
HR,6001,Salary,100000,105000,103000
...
```

## ⚙️ Configuration Parameters

### **Input Mode Settings**

#### Long Format
- `date_column`: Column วันที่ที่ใช้แทน YEAR+MONTH ได้
- `col_year`: Column ที่เก็บปี (default: "YEAR")
- `col_month`: Column ที่เก็บเดือน (default: "MONTH")
- `date_parse_mode`: วิธีแปลงวันที่ (`auto`, `dmy_dot`, `dmy_slash`, `mdy_slash`, `ymd`, `yyyymmdd`, `excel_serial`, `dayfirst`, `monthfirst`)
- `date_grain`: ระดับการรวมวันที่ก่อนวิเคราะห์ (`month`, `day`, `year`; default: `month`)

#### Crosstab Format
- `crosstab_id_vars`: Columns ที่เป็น dimensions (e.g., ["GROUP_NAME", "GL_CODE"])
- `crosstab_value_name`: ชื่อ column สำหรับค่า (default: "VALUE")
- `crosstab_mode`: วิธีแปลง date columns ("auto", "date", "sequential")
- `crosstab_skiprows`: จำนวนแถวที่ข้ามด้านบน (default: 0)

### **Detection Settings**

- `target_col`: Column ที่ต้องการตรวจหา anomaly
- `crosstab_dimensions`: Dimensions สำหรับ Crosstab Report
- `audit_ts_dimensions`: Dimensions สำหรับ Time Series Analysis
- `audit_peer_group_by`: Dimensions สำหรับ Peer Group
- `audit_peer_item_id`: Column ที่เป็น Item ID สำหรับ Peer Group
- `bad_value_policy`: วิธีจัดการ value ที่แปลงเป็นตัวเลขไม่ได้ (`zero`, `drop`, `error`)
- `bad_date_policy`: วิธีจัดการวันที่ที่แปลงไม่ได้ (`drop`, `error`, `keep`)
- `value_multiplier`: คูณค่าใน value column ก่อนคำนวณ เช่น `-1` เพื่อกลับเครื่องหมาย
- `value_add`: บวกค่าคงที่หลังคูณ value column

### **Analysis Options**

- `run_crosstab_report`: สร้าง Crosstab Report (default: true)
- `run_full_audit_log`: บันทึก Audit Logs (default: true)
- `run_time_series_analysis`: รัน Time Series Analysis (default: true)
- `run_peer_group_analysis`: รัน Peer Group Analysis (default: false)

### **Parameters**

- `crosstab_min_history`: จำนวนเดือนขั้นต่ำสำหรับ crosstab (default: 3)
- `audit_ts_window`: Rolling window สำหรับ time series (default: 3)
- `iqr_k`: ตัวคูณ IQR สำหรับ Time Series/Crosstab (default: 2.0; ค่าน้อย strict, ค่ามาก relaxed)
- `min_change_ratio`: % เปลี่ยนแปลงขั้นต่ำก่อนเริ่มจับ anomaly (default: 0.10 = 10%)
- `constant_change_ratio`: % เปลี่ยนแปลงขั้นต่ำเมื่อประวัติเดิมคงที่/IQR = 0 (default: 0.15 = 15%)
- `peer_contamination`: สัดส่วน candidate outlier ของ Isolation Forest (default: 0.05 = 5%)
- `peer_zscore_threshold`: z-score ขั้นต่ำหลังผ่าน Isolation Forest (default: 2.0)
- `peer_min_group_size`: จำนวนรายการขั้นต่ำต่อ peer group ก่อนวิเคราะห์ (default: 5)
- `highlight_previous_change`: เปิด/ปิดการ highlight คอลัมน์ผลต่างล่าสุดเทียบก่อนหน้า
- `previous_change_highlight_high_ratio`: highlight เมื่อ `PCT_DIFF_PREVIOUS` มากกว่าค่านี้ (default: 0.10 = 10%)
- `previous_change_highlight_low_ratio`: highlight เมื่อ `PCT_DIFF_PREVIOUS` น้อยกว่าค่านี้ (default: -0.10 = -10%)

### **คอลัมน์ผลต่างล่าสุดเทียบก่อนหน้า**

Crosstab Report จะเพิ่ม:
- `PREVIOUS_VALUE`: ค่าของ period ก่อนหน้าล่าสุด
- `DIFF_PREVIOUS`: `LATEST_VALUE - PREVIOUS_VALUE`
- `PCT_DIFF_PREVIOUS`: `DIFF_PREVIOUS / PREVIOUS_VALUE * 100`

ถ้า sheet มีจำนวนแถวเกิน limit ของ Excel ระบบจะแบ่งเป็นหลาย sheet อัตโนมัติ เช่น `Crosstab_Report_1`, `Crosstab_Report_2`

### **Upload ไฟล์ใหญ่**

- เลือกหลายไฟล์ `.csv`, `.xlsx`, `.xlsm` พร้อมกันได้ ถ้าหัวคอลัมน์ตรงกัน
- ระหว่าง upload/merge ระบบจะแสดง progress จาก browser และ server เช่น ไฟล์ที่กำลังรวมและจำนวน row ที่อ่านแล้ว
- ขนาดรวม default ไม่เกิน 2 GB และ override ได้ด้วย environment variable `MAX_UPLOAD_MB`

### **PCT_CHANGE คำนวณอย่างไร**

ค่าเปลี่ยนแปลงของ "เดือนล่าสุด" เทียบกับ "ค่าเฉลี่ยของเดือนก่อนหน้า" มี 2 ที่ที่คำนวณต่างกัน:

| | Crosstab Report (`PCT_CHANGE` ในไฟล์) | Time Series Audit (ใช้ภายใน) |
|---|---|---|
| สูตร | `(LATEST_VALUE - AVG_HISTORICAL) / AVG_HISTORICAL * 100` | `abs(value - HIST_MEAN) / HIST_MEAN` |
| ฐานเทียบ | ค่าเฉลี่ยของ **ทุกเดือนก่อนหน้า** (ตัดค่า ≤ 0 และค่าที่ไม่ใช่ตัวเลขทิ้ง) | ค่าเฉลี่ยของ **`audit_ts_window` เดือนก่อนหน้า** (ไม่รวมเดือนปัจจุบัน) |
| หน่วย | เปอร์เซ็นต์ มีเครื่องหมาย (-20 = ลด 20%) | สัดส่วน ค่าสัมบูรณ์ (0.2 = เปลี่ยน 20%) |
| ฐานเป็น 0 | ได้ 0 | ได้ 0 |
| แสดงในรายงาน | ✅ column `PCT_CHANGE` | ❌ ใช้ตัดสินสถานะแล้วทิ้ง เหลือแค่ `COMPARED_WITH` (Avg Past N + Count) |

ทั้งสองแบบใช้เป็นด่านแรกก่อนเช็ค IQR: ถ้าน้อยกว่า `min_change_ratio` → Normal ทันที และถ้าประวัตินิ่ง (IQR = 0) จะเทียบกับ `constant_change_ratio` แทน

## 🎨 Color Legend

### Crosstab Report
- 🔴 **แดง (Negative_Value)**: ยอดติดลบ
- 🟥 **แดงอ่อน (High_Spike)**: ยอดพุ่งสูงผิดปกติ
- 🟨 **เหลือง (Low_Spike)**: ยอดตกต่ำผิดปกติ
- 🟢 **เขียว (New_Item)**: รายการใหม่ (ข้อมูลไม่พอ)

### Peer Group Crosstab
- 🟥 **แดงอ่อน**: ค่าสูงผิดปกติเทียบกับกลุ่มเพื่อน
- 🟨 **เหลือง**: ค่าต่ำผิดปกติเทียบกับกลุ่มเพื่อน

## 📁 โครงสร้าง Project

```
anomaly_web/
├── app.py                      # Flask application (port 9000)
├── config.py                   # Configuration settings
├── requirements.txt            # Python dependencies
├── README.md                   # เอกสารนี้
├── HOW.md                      # อธิบายอัลกอริทึมการตรวจจับ พร้อมภาพ
├── QUICKSTART.md               # คู่มือเริ่มต้น 5 นาที
├── SAMPLE_DATA.md              # อธิบายข้อมูลตัวอย่าง
├── sample_data.py              # สร้างไฟล์ CSV ตัวอย่าง
├── test_*.py                   # unit tests (รันด้วย python -m pytest)
├── utils/
│   ├── anomaly_engine.py       # IQR fence, Rolling Window, Isolation Forest
│   ├── anomaly_settings.py     # ค่า default และ normalize ของ parameters
│   ├── anomaly_reporter.py     # Excel report + cell highlighting
│   ├── audit_runner.py         # Orchestrates the pipeline + progress
│   ├── data_analyzer.py        # Auto-detect column types
│   ├── data_cleaning.py        # Date/value parsing and cleaning
│   ├── crosstab_converter.py   # Crosstab → Long format
│   ├── csv_io.py               # CSV/Excel reader (auto sep/encoding)
│   ├── file_handler.py         # Upload/output file management
│   ├── config_manager.py       # Saved configuration templates
│   ├── master_data.py          # Master upload/store + join เติมคอลัมน์
│   └── main_audit.py           # CLI รุ่นเก่า (ไม่ได้ใช้โดย web app)
├── templates/                  # HTML templates
├── static/                     # CSS, JS
├── uploads/                    # Input files   (ignored by git)
├── outputs/                    # Excel reports (ignored by git)
├── configs/                    # Saved configs (ignored by git)
├── masters/                    # Master files  (ignored by git)
└── progress/                   # Progress JSON (ignored by git)
```

## 🔧 Troubleshooting

### ปัญหา: "Module not found"
```bash
# ตรวจสอบว่าติดตั้ง dependencies ครบแล้ว
pip install -r requirements.txt
```

### ปัญหา: "Permission denied"
```bash
# ตรวจสอบ permissions ของ directories
chmod -R 755 uploads outputs configs progress
```

### ปัญหา: pip install ล้มเหลวตอน build pandas/numpy
ใช้ Python 3.10 ถึง 3.12 สร้าง venv ใหม่ เช่น `python3.12 -m venv venv`

### ปัญหา: Peer Group ใช้เวลานานมาก
- ปิดการใช้งาน Peer Group Analysis ในกรณีที่ข้อมูลมีขนาดใหญ่ (>100,000 rows)
- หรือลดจำนวน dimensions ที่ใช้ใน `audit_peer_group_by`

### ปัญหา: Memory Error
- ลดขนาดไฟล์ input โดยกรองเฉพาะข้อมูลที่จำเป็น
- เพิ่ม memory limit สำหรับ Python
- ปิดการใช้งาน Peer Group Analysis

## 📝 Notes

1. **ความเร็ว**:
   - Time Series: ~1,000-10,000 rows/second
   - Peer Group: ~100-1,000 rows/second (ช้ากว่ามาก)

2. **ขนาดไฟล์แนะนำ**:
   - < 1 MB: รวดเร็วมาก
   - 1-10 MB: ใช้เวลาปานกลาง (1-3 นาที)
   - 10-100 MB: ใช้เวลานาน (3-10 นาที)
   - > 100 MB: ควรแบ่งไฟล์หรือใช้ command line version

3. **Best Practices**:
   - ใช้ Long Format สำหรับข้อมูลที่มีหลาย dimensions
   - ใช้ Crosstab Format สำหรับข้อมูลที่ต้องการดูแนวโน้มตามเวลา
   - เปิด Peer Group เฉพาะเมื่อต้องการเปรียบเทียบกับกลุ่มเพื่อน
   - บันทึก configuration เป็น template สำหรับงานที่ทำซ้ำ

## 🤝 การพัฒนาเพิ่มเติม

### Features ที่อาจเพิ่มในอนาคต
- [ ] Async processing with Celery/Redis
- [ ] Email notification เมื่อเสร็จ
- [ ] Dashboard สำหรับดู statistics
- [ ] Export to PDF
- [ ] Multi-user support with authentication
- [ ] Schedule automated runs
- [ ] API endpoints for integration

## 📞 Support

หากพบปัญหาหรือมีข้อสงสัย สามารถ:
1. ตรวจสอบ logs ใน console
2. อ่าน error messages ใน UI
3. ตรวจสอบ input file format
4. ลอง configuration ใหม่

---

**Version**: 1.0.0  
**Last Updated**: 2026-10-29  
**Author**: Pornthep (seal)  
**Repository**: https://github.com/kaebmoo/anomaly_web
