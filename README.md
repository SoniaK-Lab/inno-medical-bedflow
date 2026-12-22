# inno-medical-bedflow

**پیش‌بینی ظرفیت تخت و جریان بیماران**

> وضعیت: **TRL 4** — نمونه‌ی آزمایشگاهی با اعتبارسنجی اجزا روی **داده‌ی مصنوعی** (بدون داده‌ی بیمار). برای ارزیابی بالینی یا میدانی آماده نیست. ← [مستندات TRL](docs/TRL.md)

## نیاز شناسایی‌شده
کمبود تخت عمومی و ICU، تأخیر در ترخیص و پذیرش برنامه‌ریزی‌نشده.

## محصول
پیش‌بینی اشغال تخت بخش‌ها و پیشنهاد زمان‌بندی پذیرش و ترخیص.

## کاربران و ذی‌نفعان
مدیر پرستاری، مدیر بیمارستان، دانشگاه علوم پزشکی

## قابلیت‌های هدف
- پیش‌بینی اشغال هر بخش برای ۷ روز آینده
- پیشنهاد ترخیص‌های قابل‌تسریع
- داشبورد ظرفیت در سطح دانشگاه

## داده
سوابق پذیرش و ترخیص، نوع بخش، طول اقامت. در مراحل اولیه فقط داده‌ی مصنوعی یا بی‌نام‌شده استفاده می‌شود.

## ریسک‌ها و محدودیت‌ها
کیفیت ثبت داده‌ی HIS؛ تفاوت الگوها بین بیمارستان‌ها.

## مسیر پیشنهادی
1. ✅ TRL 1 → 2: تعریف نیاز و معیار موفقیت (جدول معیارها در [docs/TRL.md](docs/TRL.md)).
2. ✅ TRL 3: نمونه‌ی آزمایشگاهی روی داده‌ی مصنوعی همراه با تست.
3. ✅ TRL 4: اعتبارسنجی اجزا در آزمایشگاه با تست‌های خودکار (CI روی هر push).
4. ⬜ TRL 5: اعتبارسنجی در محیط مرتبط با داده‌ی واقعی بی‌نام‌شده — نیازمندی‌ها در [docs/TRL.md](docs/TRL.md).

## یادداشت
این ریپو بخشی از مجموعه‌ی inno-medical-* برای دانشگاه‌های علوم پزشکی و وزارت بهداشت است. هیچ‌یک از خروجی‌ها جایگزین قضاوت بالینی نیست.

## راه‌اندازی سریع
```bash
pip install -r requirements.txt
export PYTHONPATH=src
python -m inno_medical_bedflow generate --out data/sample
python -m inno_medical_bedflow validate
python -m inno_medical_bedflow demo
python -m unittest discover -s tests -v
```

## آنچه پیاده‌سازی شده
پیش‌بینی سرشماری ۷ روزه با بقای تجربی مدت اقامت و نرخ پذیرش روز هفته، هشدار اشغال بالا، فهرست کاندیدای ترخیص (بر پایه‌ی پرچم آمادگی بالینی).

## نتیجه‌ی اعتبارسنجی (داده‌ی مصنوعی)
نتیجه‌ی کامل: [docs/VALIDATION.md](docs/VALIDATION.md) · کارت داده: [docs/DATA_CARD.md](docs/DATA_CARD.md)

> ⚠️ همه‌ی اعداد روی داده‌ی مصنوعی‌اند و ادعای عملکرد بالینی یا میدانی نیستند.

## داده‌ی بیرونی Utah

مبدل مستقل و محافظه‌کار، بازه‌های اشغال اتاق را از فایل Excel دیتاست Utah استخراج می‌کند. این مسیر ظرفیت تخت یا عضویت بخش را حدس نمی‌زند.

```bash
python -m pip install -r requirements.txt
PYTHONPATH=src python -m inno_medical_bedflow prepare-utah
```

خروجی‌های ingestion در data/processed/utah_adt/ نوشته می‌شوند. جزئیات: [مستندات ingestion](docs/UTAH_INGESTION.md).

### آزمایش پیش‌بینی و تحلیل خطا روی داده‌ی Utah

چهار روش (Persistence، میانگین متحرک ۷روزه، lag-7 و Simple Exponential Smoothing) با ارزیابی زمانی expanding-window مقایسه می‌شوند:

```bash
PYTHONPATH=src python -m inno_medical_bedflow backtest-utah
PYTHONPATH=src python -m inno_medical_bedflow sensitivity-utah
```

آزمایش‌ها MAE و RMSE را برای میانگین و اوج اتاق‌های هم‌زمان اشغال‌شده گزارش می‌کنند. lag-7 فقط benchmark با فاصله‌ی هفت StudyDay است، نه الگوی اثبات‌شده‌ی روزهای هفته؛ چون تاریخ تقویمی در داده‌ی در دسترس نیست. تحلیل حساسیت اثر پنجره‌ی آموزش و افق ۳، ۷ و ۱۴روزه را بررسی می‌کند. تحلیل جدید خطا را جداگانه برای هر lead (روز پیش‌بینی ۱ تا ۱۴ در مقیاس StudyDay) با MAE، RMSE و bias گزارش می‌کند. خروجی‌ها در data/processed/utah_adt/ نوشته می‌شوند. مستندات: [UTAH_BASELINE.md](docs/UTAH_BASELINE.md)، [UTAH_SENSITIVITY.md](docs/UTAH_SENSITIVITY.md) و [UTAH_HORIZON_ANALYSIS.md](docs/UTAH_HORIZON_ANALYSIS.md) ? [UTAH_ROBUSTNESS_ANALYSIS.md](docs/UTAH_ROBUSTNESS_ANALYSIS.md).

این نتایج اعتبارسنجی بالینی یا اثبات TRL 5 نیستند؛ داده‌ی Utah فقط اشغال اتاق را نشان می‌دهد و ظرفیت تخت/بخش یا ظرفیت نیروی انسانی را مشخص نمی‌کند.
