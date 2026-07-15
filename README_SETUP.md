# دليل تجهيز السيرفر وتشغيل البوت

## 1. تثبيت المتطلبات الأساسية على السيرفر (Ubuntu/Debian)
```bash
sudo apt update && sudo apt install -y python3 python3-venv python3-pip
```

## 2. تجهيز مجلد المشروع
```bash
cd /opt
sudo mkdir hosting_bot && sudo chown $USER:$USER hosting_bot
# انسخ كل الملفات هنا
cd hosting_bot
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## 3. ضبط متغيرات البيئة
انسخ `.env.example` إلى `.env` واملأ القيم، ثم عدّل `config.py` ليقرأها (أو استخدم `python-dotenv`).
**لا تضع التوكن مباشرة في الكود كما كان في النسخة القديمة.**

## 4. تشغيل دائم عبر systemd (موصى به بدلاً من nohup/screen)
أنشئ `/etc/systemd/system/hosting-bot.service`:
```ini
[Unit]
Description=Telegram Hosting Bot
After=network.target

[Service]
User=hostingbot
WorkingDirectory=/opt/hosting_bot
Environment="HOST_BOT_TOKEN=..."
Environment="HOST_BOT_ADMIN_ID=..."
ExecStart=/opt/hosting_bot/.venv/bin/python bot.py
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
```
ثم:
```bash
sudo useradd -r -s /usr/sbin/nologin hostingbot   # مستخدم نظام محدود الصلاحيات، وليس root
sudo chown -R hostingbot:hostingbot /opt/hosting_bot
sudo systemctl daemon-reload
sudo systemctl enable --now hosting-bot
sudo journalctl -u hosting-bot -f   # لمتابعة السجلات
```

## 5. نقطة مهمة جداً عن العزل الحقيقي
تم بناء العزل هنا عبر `venv` لكل بوت، وهذا يمنع **تعارض المكتبات** فقط.
هو **لا يمنع** كوداً خبيثاً من قراءة ملفات السيرفر، الاتصال بالشبكة، أو استهلاك
الموارد بلا حدود على مستوى نظام التشغيل. بما أنك ستستقبل أكواداً من أطراف لا
تثق بها بالكامل، أنصحك بأحد الخيارين التاليين قبل الإطلاق الفعلي على نطاق واسع:

- **الأسهل:** شغّل كل بوت مستخدم داخل حاوية Docker منفصلة (`--memory`, `--cpus`,
  `--network` مقيّد، `--read-only` عند الإمكان). هذا يعطيك عزل حقيقي على مستوى
  الملفات والشبكة، بينما كودك الحالي بواسطة psutil يبقى مفيداً كطبقة مراقبة
  إضافية فوق الحاوية.
- **الأخف:** استخدم `firejail` أو مستخدم نظام منفصل (`useradd`) لكل عملية بوت
  مع صلاحيات ملفات محدودة (`chmod`/`chown`) بدل تشغيل كل شيء تحت نفس المستخدم.

## 6. حدود القرص
أضف حداً أقصى لحجم الملفات المرفوعة (لم يُضف تلقائياً في هذا الإصدار) عبر فحص
`message.document.file_size` قبل التنزيل في `handlers/user.py`، لتفادي امتلاء
القرص من رفعات متكررة.

## 7. الفحص الأمني للأكواد المرفوعة
`security/scanner.py` يفحص كلمات مفتاحية ومكتبات محظورة قبل تشغيل أي ملف.
هذا خط دفاع أول فقط وليس ضماناً كاملاً — أي مستخدم بخبرة بسيطة يمكنه تجاوزه
بتشفير النص. القائمة قابلة للتوسيع بسهولة داخل الملف نفسه.

## 8. الفروق عن الكود القديم
- التوكن والـ Admin ID أصبحا من متغيرات البيئة، وليس مكتوبين داخل الكود.
- تحويل من `telebot` (pyTelegramBotAPI) إلى `aiogram 3` (متزامن مع أسلوبك الحالي في العمل).
- كل بوت مرفوع له `venv` مستقل بدلاً من تثبيت المتطلبات على بيئة بايثون
  المشتركة للسيرفر (وهو ما كان يسبب تعارض المكتبات في النسخة القديمة).
- إضافة مراقبة موارد حية (RAM/CPU) بدل عدم وجود أي حد أقصى سابقاً.
- تحويل `/my_bots` من مجرد فكرة إلى نظام دائم مرتبط بقاعدة البيانات.
- كل عمليات الأدمن (حظر، ترقية، إذاعة، اشتراكات، إدارة الملفات) أصبحت أزرار
  تفاعلية، لا تحتاج كتابة أوامر يدوية بعد الآن.
