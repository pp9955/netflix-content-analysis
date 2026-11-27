# -*- coding: utf-8 -*-
"""
=============================================================================
   NETFLIX DATA ANALYSIS & ETL CRASH COURSE (Pandas + Python)
   โปรเจกต์: วิเคราะห์แนวโน้มคอนเทนต์ของ Netflix (Group 7)
=============================================================================
ไฟล์นี้ถูกสร้างขึ้นมาเพื่อให้คุณเรียนรู้ Pandas แบบเร่งรัดจากชุดข้อมูลจริงของตัวเอง
ครอบคลุมตั้งแต่:
  1. การสำรวจข้อมูล (Exploratory Data Analysis)
  2. การคลีนข้อมูลและการแก้ Data Anomaly (Data Cleaning)
  3. เทคนิคแตกข้อมูลหลายค่าด้วย .explode()
  4. การวิเคราะห์แนวโน้มด้วย GroupBy & Pivot Table
  5. การสร้าง Star Schema (Dimension, Bridge, Fact Table) แทน RapidMiner
  6. การสร้างกราฟสรุปผล (Visualization)
=============================================================================
"""

import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

# ตั้งค่าการแสดงผลใน Terminal / Console ให้อ่านง่าย
pd.set_option('display.max_columns', None)
pd.set_option('display.width', 1000)

# หาตำแหน่งโฟลเดอร์ปัจจุบันแบบอัตโนมัติ
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
RAW_DATA_PATH = os.path.join(BASE_DIR, "01_Raw_Data_", "netflix_titles.csv")

if not os.path.exists(RAW_DATA_PATH):
    # กรณีรันจากโฟลเดอร์อื่น
    RAW_DATA_PATH = r"C:\Users\arson\Downloads\Group7_โครงการวิเคราะห์แนวโน้มคอนเทนต์ของ Netflix-20261127T063837Z-1-001\Group7_โครงการวิเคราะห์แนวโน้มคอนเทนต์ของ Netflix\01_Raw_Data_\netflix_titles.csv"

print("=" * 80)
print(f"กำลังโหลดข้อมูลจาก: {RAW_DATA_PATH}")
df = pd.read_csv(RAW_DATA_PATH)
print(" โหลดข้อมูลสำเร็จ!")
print("=" * 80)

# =============================================================================
# [STEP 1] สำรวจข้อมูลเบื้องต้น (Exploratory Data Analysis)
# =============================================================================
print("\n [STEP 1] ตรวจสอบขนาดและ 5 แถวแรกของข้อมูล:")
print(f"ขนาดตาราง (แถว, คอลัมน์): {df.shape}")
print("\n--- แสดง 5 แถวแรก (df.head()) ---")
print(df.head(5)[['show_id', 'type', 'title', 'release_year', 'rating', 'duration']])

print("\n--- ตรวจสอบ Missing Values แต่ละคอลัมน์ ---")
missing = df.isnull().sum()
print(missing[missing > 0])

# =============================================================================
# [STEP 2] คลีนข้อมูลจริง (Data Cleaning)
# =============================================================================
print("\n" + "=" * 80)
print(" [STEP 2] เริ่มขั้นตอนการคลีนข้อมูล (Data Cleaning)...")

# 2.1 แก้ไข Data Anomaly ของ Louis C.K. (ที่ duration หลุดไปอยู่ใน rating)
fix_mask = df['duration'].isnull() & df['rating'].str.contains('min', na=False)
df.loc[fix_mask, 'duration'] = df.loc[fix_mask, 'rating']
df.loc[fix_mask, 'rating'] = np.nan
print(f"-> แก้ไขข้อมูล duration สลับกับ rating สำเร็จ ({fix_mask.sum()} แถว)")

# 2.2 เติมค่าว่าง (Imputation)
df['director'] = df['director'].fillna('Unknown')
df['country'] = df['country'].fillna('Unknown')
df['cast'] = df['cast'].fillna('Unknown')
df['rating'] = df['rating'].fillna('Unknown')

# 2.3 จัดการแปลงวันที่ (date_added -> DateTime)
df['date_added_clean'] = pd.to_datetime(df['date_added'].astype(str).str.strip(), errors='coerce')
df['year_added'] = df['date_added_clean'].dt.year
df['month_added'] = df['date_added_clean'].dt.month_name()

# 2.4 แยก Duration ออกเป็นตัวเลข (duration_num) และหน่วย (duration_unit)
duration_extracted = df['duration'].str.extract(r'(\d+)\s*(\w+)')
df['duration_num'] = pd.to_numeric(duration_extracted[0])
df['duration_unit'] = duration_extracted[1]

print(" คลีนข้อมูลเรียบร้อย! ตัวอย่างผลลัพธ์หลังคลีน:")
print(df[['title', 'type', 'date_added_clean', 'year_added', 'duration_num', 'duration_unit']].head(3))

# =============================================================================
# [STEP 3] เทคนิคแตกข้อมูลหลายค่าด้วย .explode()
# =============================================================================
print("\n" + "=" * 80)
print(" [STEP 3] แตกข้อมูล Genre (listed_in) ออกเป็นรายบรรทัดด้วย .explode()...")

# แตก Genre
genre_df = df[['show_id', 'title', 'type', 'listed_in']].copy()
genre_df['genre'] = genre_df['listed_in'].str.split(', ')
genre_exploded = genre_df.explode('genre')
print(f"จำนวนแถวเดิม: {len(df)} แถว -> แตกเป็น: {len(genre_exploded)} แถว")
print(genre_exploded[['show_id', 'title', 'genre']].head(5))

# =============================================================================
# [STEP 4] ตอบโจทย์วิเคราะห์แนวโน้ม (Data Analysis & Aggregation)
# =============================================================================
print("\n" + "=" * 80)
print(" [STEP 4] ผลการวิเคราะห์แนวโน้มคอนเทนต์ Netflix:")

# 4.1 สัดส่วนประเภทคอนเทนต์
type_counts = df['type'].value_counts()
print("\n--- 1. สัดส่วน Movie vs TV Show ---")
for t, c in type_counts.items():
    print(f"  - {t}: {c:,} เรื่อง ({c/len(df)*100:.1f}%)")

# 4.2 Top 10 แนวหนัง/ซีรีส์ที่เยอะที่สุด
top_10_genres = genre_exploded['genre'].value_counts().head(10)
print("\n--- 2. Top 10 Genres ยอดนิยมบน Netflix ---")
for idx, (g, count) in enumerate(top_10_genres.items(), 1):
    print(f"  {idx:2d}. {g:<30} {count:>5} เรื่อง")

# 4.3 แนวโน้มการเพิ่มคอนเทนต์รายปี (Pivot Table)
pivot_trend = df.dropna(subset=['year_added']).pivot_table(
    index='year_added',
    columns='type',
    values='show_id',
    aggfunc='count',
    fill_value=0
)
pivot_trend['Total'] = pivot_trend.sum(axis=1)
print("\n--- 3. แนวโน้มการนำเข้าคอนเทนต์แต่ละปี (5 ปีย้อนหลังล่าสุด) ---")
print(pivot_trend.tail(5))

# =============================================================================
# [STEP 5] สร้าง Star Schema (Data Warehouse Tables) แบบใน RapidMiner
# =============================================================================
print("\n" + "=" * 80)
print(" [STEP 5] จำลองสร้างตาราง Dimension & Fact Table (Star Schema)...")

# 5.1 สร้าง Genres Dimension
genres_dim = pd.DataFrame({'genre_name': genre_exploded['genre'].dropna().unique()})
genres_dim = genres_dim.sort_values('genre_name').reset_index(drop=True)
genres_dim['genre_key'] = genres_dim.index + 1
print(f"-> สร้าง dim_genres สำเร็จ: มีทั้งหมด {len(genres_dim)} หมวดหมู่")

# 5.2 สร้าง Bridge Table (เชื่อม show_id กับ genre_key)
show_genres_bridge = genre_exploded.merge(genres_dim, left_on='genre', right_on='genre_name')[['show_id', 'genre_key']]
print(f"-> สร้าง show_genres_bridge สำเร็จ: {len(show_genres_bridge)} แถว")

# 5.3 สร้าง Fact Table เบื้องต้น (Content Addition Fact)
fact_additions = df[['show_id', 'type', 'release_year', 'year_added', 'duration_num']].copy()
print(f"-> สร้าง Fact Table สำเร็จ: {len(fact_additions)} แถว")

# =============================================================================
# [STEP 6] สร้างกราฟสรุปแนวโน้ม (Data Visualization)
# =============================================================================
print("\n" + "=" * 80)
print(" [STEP 6] กำลังพล็อตกราฟแนวโน้มและบันทึกไฟล์ภาพ...")

plt.style.use('seaborn-v0_8-whitegrid' if 'seaborn-v0_8-whitegrid' in plt.style.available else 'default')
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 6))

# กราฟที่ 1: แนวโน้ม Movie vs TV Show แต่ละปี
pivot_recent = pivot_trend[pivot_trend.index >= 2010][['Movie', 'TV Show']]
pivot_recent.plot(kind='bar', stacked=True, ax=ax1, color=['#E50914', '#221f1f'], edgecolor='black')
ax1.set_title("Netflix Content Additions Trend (2010 - 2021)", fontsize=14, fontweight='bold')
ax1.set_xlabel("Year Added", fontsize=11)
ax1.set_ylabel("Number of Titles", fontsize=11)
ax1.legend(title="Type")

# กราฟที่ 2: Top 10 Genres
sns.barplot(x=top_10_genres.values, y=top_10_genres.index, ax=ax2, hue=top_10_genres.index, palette='Reds_r', legend=False)
ax2.set_title("Top 10 Most Popular Genres on Netflix", fontsize=14, fontweight='bold')
ax2.set_xlabel("Total Count", fontsize=11)
ax2.set_ylabel("Genre", fontsize=11)

plt.tight_layout()

output_chart = os.path.join(BASE_DIR, "netflix_trends_summary.png")
plt.savefig(output_chart, dpi=200)
print(f" บันทึกภาพกราฟสรุปแนวโน้มแล้วที่: {output_chart}")
print("=" * 80)
print(" ยินดีด้วยครับ! คุณได้รันกระบวนการ Data Analysis + ETL ของ Netflix สำเร็จครบวงจร!")
print("=" * 80)
