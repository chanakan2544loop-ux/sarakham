# Five Chomcheon Sarakham

เว็บไซต์บันทึกข้อมูลลูกค้าด้วย Python (Flask) + Tailwind CSS + SQLite

## ฟีเจอร์
- หน้าเว็บพอร์ตโฟลิโอโทน pastel
- พื้นหลังลายแมวน่ารัก
- Responsive ใช้ได้ทั้งมือถือและคอมพิวเตอร์
- ฟอร์มบันทึกข้อมูลลูกค้า
- ระบบหลังบ้านสำหรับ admin
- ค้นหาและลบข้อมูลลูกค้า
- จุดสำหรับ Facebook Pixel และ Google Analytics

## วิธีรันใน Visual Studio Code

### 1) เปิดโฟลเดอร์โปรเจกต์
เปิดโฟลเดอร์ `five_chomcheon_sarakham` ใน VS Code

### 2) สร้าง virtual environment
```bash
python -m venv venv
```

### 3) เปิดใช้งาน venv
Windows:
```bash
venv\Scripts\activate
```

macOS / Linux:
```bash
source venv/bin/activate
```

### 4) ติดตั้ง dependencies
```bash
pip install -r requirements.txt
```

### 5) ตั้งค่า environment variables (ถ้าต้องการ)
สร้างไฟล์ `.env` แล้วใส่ค่า:
```env
SECRET_KEY=change-this-secret
ADMIN_USER=Homefour1
ADMIN_PASS=love123Pi
FACEBOOK_PIXEL_ID=your_pixel_id
GA_ID=your_google_analytics_id
```

### 6) รันเว็บไซต์
```bash
python app.py
```

เปิดเว็บที่:
- หน้าเว็บหลัก: `http://127.0.0.1:5000`
- หลังบ้าน: `http://127.0.0.1:5000/admin/login`

## หมายเหตุ
- ข้อมูลจะถูกเก็บในไฟล์ `customers.db`
- ถ้าจะขึ้นออนไลน์จริง แนะนำใช้ Render, Railway หรือ Fly.io