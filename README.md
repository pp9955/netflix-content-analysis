# 🎬 โครงการวิเคราะห์แนวโน้มคอนเทนต์ของ Netflix (Group 7)

โครงการศึกษาและวิเคราะห์แนวโน้มคอนเทนต์บนแพลตฟอร์ม Netflix ครอบคลุมขั้นตอนการทำ **ETL, Data Warehousing (Galaxy Schema), Data Analysis (Python & Pandas)** และการสร้าง **Interactive Dashboard (Power BI)**

---

## 📌 โครงสร้างโปรเจกต์ (Project Structure)

```text
├── 01_Raw_Data_/                 # ข้อมูลดิบก่อนประมวลผล (Netflix titles, TMDB scores)
├── 02_ETL/                       # กระบวนการ Extract, Transform, Load (RapidMiner XML & Python API)
├── 03_Data_Warehouse_/           # ตาราง Dimension, Fact และ Bridge Tables ตาม Star/Galaxy Schema
├── 04_Dashboard/                 # ไฟล์ Power BI Dashboard (.pbix)
├── 05_AI_Usage_Log/              # บันทึกการใช้งาน AI ในโครงการ
├── netflix_analysis_tutorial.py  # สคริปต์วิเคราะห์และทำ ETL ครบวงจรด้วย Pandas & Python
├── netflix_analysis_notebook.ipynb # Jupyter Notebook สำหรับการเรียนรู้และทดลองรันโค้ด
├── netflix_trends_summary.png    # กราฟสรุปผลแนวโน้มคอนเทนต์
└── README.md
```

---

## 🏗️ สถาปัตยกรรม Data Warehouse (Galaxy Schema)

ระบบออกแบบตามโมเดล **Conformed Dimension / Fact Constellation**:
- **แกนกลาง (Central Dimension):** `show_dim`
- **Bridge Tables (แก้ปัญหา Many-to-Many):**
  - `show_genre_bridge` $\leftrightarrow$ `genre_dim`
  - `show_country_bridge` $\leftrightarrow$ `country_dim`
- **Fact Tables:**
  - `Content_Addition_Fact` $\leftrightarrow$ `date_dim` (ตัวชี้วัดคะแนน TMDB, การนำเข้า, คุณภาพ)
  - `BTS_Fact` $\leftrightarrow$ `person_dim` (รวบรวม Director และ Cast โดยระบุบทบาทผ่าน `role`)

---

## 🚀 วิธีการรันวิเคราะห์ด้วย Python & Pandas

### 1. ติดตั้ง Library ที่จำเป็น:
```bash
pip install pandas numpy matplotlib seaborn
```

### 2. รันสคริปต์วิเคราะห์:
```bash
python netflix_analysis_tutorial.py
```
หรือเปิดไฟล์ `netflix_analysis_notebook.ipynb` บน VS Code / Jupyter Notebook / Google Colab เพื่อรันทีละขั้นตอน

---

## 📊 ผลการวิเคราะห์แนวโน้มเบื้องต้น (Key Insights)
1. **สัดส่วนคอนเทนต์:** ภาพยนตร์ (Movie) มีสัดส่วนประมาณ 69.6% และ ซีรีส์ (TV Show) 30.4%
2. **Top Genres:** หมวดหมู่ที่ถูกเพิ่มมากที่สุดคือ *International Movies, Dramas, Comedies*
3. **ปีที่มีการนำเข้าสูงสุด:** การนำเข้าคอนเทนต์ขึ้นสู่จุดสูงสุดในช่วงปี 2018 - 2020 ก่อนชะลอตัวลงเล็กน้อยในปี 2021
