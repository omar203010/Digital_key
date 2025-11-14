# منصة مفتاحي الرقمي (Digital Key Platform)

منصة ويب متكاملة لإدارة حجوزات الشقق الفندقية وتوليد بطاقات دخول ذكية تعمل مع Apple Wallet و Google Wallet، مبنية على Django وواجهات SSR خفيفة بـ HTML/CSS/JS.

## المزايا الرئيسية

- لوحة تحكم إدارية تعرض مؤشرات الأداء اليومية، الحجوزات النشطة، وسجلات الدخول.
- إدارة الوحدات السكنية وربطها بالأقفال الذكية مع مراقبة حالة الاتصال ونسبة البطارية.
- إدارة الحجوزات مع توليد تلقائي لصلاحيات الدخول وتدفق متكامل لإصدار البطاقات الرقمية.
- واجهة REST API مؤمنة للمزامنة مع الأقفال الذكية (إنشاء صلاحيات، تحديث الحالة، تسجيل الأحداث).
- نظام مهام غير متزامن (Celery + Redis) لمعالجة التكامل مع الأقفال وتوليد ملفات المحافظ الرقمية.
- حزم pkpass تجريبية مبنية بخدمات Python قابلة للاستبدال بخدمات PassKit المعتمدة في الإنتاج.

## مكدس التقنية

- **Backend:** Django 5, Django REST Framework, Celery
- **Database:** PostgreSQL (مع دعم SQLite للتطوير)
- **Frontend:** Django Templates + Vanilla JS + CSS خفيف
- **Smart Locks:** تكامل عبر REST API مع مفاتيح API
- **Digital Wallets:** توليد ملفات pkpass (قابلة للتوسعة لتوقيع PassKit) وروابط تحميل آمنة

## الإعداد المحلي

1. إنشاء البيئة الافتراضية وتثبيت الاعتمادات:

    ```powershell
    python -m venv venv
    .\venv\Scripts\Activate.ps1
    pip install -r requirements.txt
    ```

    > **ملاحظة:** الملف `requirements.txt` يمكن توليده عبر `pip freeze > requirements.txt` بعد تثبيت الحزم.

2. نسخ ملف المتغيرات البيئية:

    ```powershell
    copy config\env.example .env
    ```

    قم بتحديث قيم الاتصال بقاعدة البيانات ووسيط Celery وطرفية الأقفال الذكية.

3. تنفيذ الترحيلات وإنشاء مستخدم إداري:

    ```powershell
    python manage.py migrate
    python manage.py createsuperuser
    ```

4. تشغيل الخادم وCelery:

    ```powershell
    # نافذة 1
    python manage.py runserver

    # نافذة 2
    celery -A digital_key_platform worker -l info
    ```

> **تنبيه أمني:** احفظ أي ملفات اعتماد حساسة (مثل `google-service-account.json`) داخل المجلد `config/secrets/`. تم إعداد `.gitignore` لتجاهل هذا المسار وملفات `.env` والقاعدة المحلية حتى لا تُرفع إلى المستودع.

## البنية

- `digital_key_platform/` إعدادات المشروع، تهيئة Celery، وأدوات مساعدة مشتركة.
- `units/` إدارة الوحدات والقفل الذكي.
- `reservations/` نموذج الحجز وتدفق الإصدار.
- `access/` الصلاحيات وسجل الدخول وتكامل الأقفال.
- `wallets/` البطاقات الرقمية والخدمات المساعدة.
- `dashboard/` واجهات SSR للوحة التحكم.
- `api/` طبقة REST API بكل المسارات الأساسية.

## تكامل الأقفال الذكية

يتم استخدام `SmartLockClient` في `access/services.py` للتواصل مع موفّر الأقفال. في بيئات التطوير، عند غياب مفاتيح API، يتم إرجاع استجابة محاكاة لتسهيل العمل بدون تكامل فعلي.

## البطاقات الرقمية

يوفر `DigitalWalletPassBuilder` توليد ملفات pkpass تجريبية بدون توقيع. يمكن استبداله بسهولة بتنفيذ يعتمد على شهادات PassKit الحقيقية وربط Google Wallet API. يتم تخزين الملفات في `media/wallet_passes/` ويُنشأ رابط تنزيل آمن عبر التوكن الفريد.

للتكامل الفعلي مع Google Wallet ستحتاج إلى:

- ملف خدمة Google (`config/secrets/google-service-account.json`).
- ضبط المتغير `GOOGLE_ISSUER_ID` في ملف `.env` إلى المعرف الصادر من Pay & Wallet Console.

## الاختبارات

تشغّل مجموعة اختبارات وحدات بسيطة تغطي:

- توليد كود الحجز
- خصائص نموذج صلاحيات الدخول
- توليد ملفات pkpass التجريبية

لتشغيل الاختبارات:

```powershell
python manage.py test
```

## خطوات مستقبلية مقترحة

- ربط إشعارات SMS/Email لإرسال روابط البطاقات.
- توقيع ملفات Apple Wallet وإدماج Google Wallet API.
- إعداد CI/CD ونشر عبر Docker.
- بناء لوحة تحليلات أوسع وربط بوابة دفع.

