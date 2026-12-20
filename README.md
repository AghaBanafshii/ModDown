# 📦 Modrinth Auto Downloader

یک مخزن GitHub که به‌صورت خودکار بسته‌های منابع (Resource Pack)، ماد‌ها، دیتاپک‌ها و شیدرها را از [Modrinth](https://modrinth.com) بر اساس نسخه‌ی ماینکرفت مشخص‌شده دانلود می‌کند.

---

## ✨ ویژگی‌ها

- 🔗 **دانلود خودکار**: با تغییر لینک در `modrinth_link.txt`، ورک‌فلو به‌صورت خودکار اجرا می‌شود
- 🎯 **انتخاب نسخه**: نسخه‌ی ماینکرفت را در `version.txt` تعیین می‌کنید و ابزار مناسب‌ترین نسخه را پیدا می‌کند
- 📁 **ذخیره‌سازی مرتب**: فایل‌های دانلود شده در پوشه‌ی `downloads/` قرار می‌گیرند
- 📦 **پشتیبانی از مودپک**: فایل `.mrpack` و ZIP کامل شامل مودها و تنظیمات، در Release با تگ `v1.0.0` منتشر می‌شوند
- ⚙️ **بدون نیاز به سرور**: تمام پردازش‌ها روی GitHub Actions اجرا می‌شوند
- 🆓 **رایگان**: استفاده از سهمیه‌ی رایگان GitHub Actions

---

## 🚀 شروع سریع

### ۱. Fork یا Clone کردن مخزن

```bash
git clone https://github.com/YOUR_USERNAME/modrinth-downloader.git
cd modrinth-downloader
```

یا از دکمه‌ی **Fork** در بالای صفحه استفاده کنید.

### ۲. تنظیم لینک Modrinth

فایل `modrinth_link.txt` را باز کرده و لینک پروژه‌ی مورد نظر را قرار دهید:

```
https://modrinth.com/resourcepack/better-boats
```

فرمت‌های پشتیبانی‌شده:

| نوع پروژه | نمونه لینک |
|-----------|------------|
| Resource Pack | `https://modrinth.com/resourcepack/better-boats` |
| Mod | `https://modrinth.com/mod/sodium` |
| Modpack | `https://modrinth.com/modpack/example` |
| Datapack | `https://modrinth.com/datapack/example` |
| Shader | `https://modrinth.com/shader/complementary-reimagined` |
| Plugin | `https://modrinth.com/plugin/example` |

### ۳. تنظیم نسخه‌ی ماینکرفت

فایل `version.txt` را باز کرده و نسخه‌ی مورد نظر را وارد کنید:

```
1.21.5
```

نمونه‌های معتبر:

```
1.21.5
1.21.4
1.20.6
1.20.1
1.19.4
```

### ۴. Commit و Push

```bash
git add modrinth_link.txt version.txt
git commit -m "تنظیم دانلود بسته"
git push
```

پس از push، ورک‌فلو به‌صورت خودکار اجرا می‌شود و فایل دانلود شده در پوشه‌ی `downloads/` قرار می‌گیرد.
برای مودپک، Release شامل فایل `.mrpack` برای نصب با لانچر و فایل `-full.zip` شامل مودها و تنظیمات است. ZIP را در پوشه‌ی یک نمونه‌ی Minecraft با نسخه و loader مطابق استخراج کنید.

---

## 📂 ساختار مخزن

```
modrinth-downloader/
├── .github/
│   └── workflows/
│       └── download-modrinth.yml    # ورک‌فلو GitHub Actions
├── downloads/                        # فایل‌های دانلود شده
│   └── .gitkeep
├── modrinth_link.txt                 # لینک پروژه‌ی Modrinth
├── version.txt                       # نسخه‌ی ماینکرفت
├── LICENSE
└── README.md
```

---

## ⚙️ نحوه‌ی کار

```
┌─────────────────────┐
│  تغییر در فایل      │
│  modrinth_link.txt  │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│  GitHub Actions     │
│  Trigger می‌شود     │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│  خواندن لینک و      │
│  نسخه از فایل‌ها     │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│  فراخوانی API       │
│  Modrinth           │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│  فیلتر نسخه‌های      │
│  مطابق version.txt  │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│  دانلود فایل اصلی   │
│  به downloads/      │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│  Commit با هویت     │
│  TheAghaBanafshi    │
└─────────────────────┘
```

---

## 🔧 پیکربندی

### فعال‌سازی اجرا با تغییر نسخه

به‌صورت پیش‌فرض، ورک‌فلو فقط با تغییر `modrinth_link.txt` اجرا می‌شود. برای اینکه تغییر `version.txt` هم آن را فعال کند، فایل `.github/workflows/download-modrinth.yml` را ویرایش کنید:

```yaml
on:
  push:
    paths:
      - 'modrinth_link.txt'
      - 'version.txt'
```

### اجرای دستی

برای اجرای دستی ورک‌فلو (بدون نیاز به تغییر فایل):

```yaml
on:
  push:
    paths:
      - 'modrinth_link.txt'
  workflow_dispatch:
```

سپس از تب **Actions** در GitHub، ورک‌فلو را انتخاب کرده و روی **Run workflow** کلیک کنید.

### تغییر هویت Commit

برای تغییر نام یا ایمیل نویسنده‌ی کامیت، این بخش را در `download-modrinth.yml` ویرایش کنید:

```yaml
- name: Commit and push with TheAghaBanafshi identity
  uses: stefanzweifel/git-auto-commit-action@v5
  with:
    commit_message: "دانلود بسته منابع Modrinth"
    commit_user_name: "TheAghaBanafshi"
    commit_user_email: "TheAghaBanafshi@users.noreply.github.com"
    file_pattern: "downloads/*"
```

---

## 📝 نمونه‌ها

### مثال ۱: دانلود Resource Pack

`modrinth_link.txt`:
```
https://modrinth.com/resourcepack/better-boats
```

`version.txt`:
```
1.21.5
```

**نتیجه**: فایل `downloads/Better-Boats-1.21.5.zip` (یا مشابه) دانلود و کامیت می‌شود.

### مثال ۲: دانلود Mod

`modrinth_link.txt`:
```
https://modrinth.com/mod/sodium
```

`version.txt`:
```
1.21.4
```

**نتیجه**: آخرین نسخه‌ی سازگار با `1.21.4` دانلود می‌شود.

---

## ❓ سوالات متداول

### ❓ چرا فایل دانلود نمی‌شود؟

**دلایل احتمالی**:
1. لینک Modrinth نامعتبر است
2. نسخه‌ی ماینکرفت در `version.txt` با هیچ نسخه‌ای از پروژه مطابقت ندارد
3. پروژه در Modrinth حذف یا خصوصی شده است
4. محدودیت نرخ API مادرینث (به‌ندرت پیش می‌آید)

**راه‌حل**: تب **Actions** در GitHub را بررسی کنید و لاگ‌های ورک‌فلو را بخوانید.

### ❓ آیا می‌توانم چندین پروژه را همزمان دانلود کنم؟

**در حال حاضر خیر**، هر بار یک پروژه. برای پشتیبانی از چندین لینک، اسکریپت را می‌توان به حلقه تبدیل کرد. در صورت نیاز issue باز کنید.

### ❓ هویت TheAghaBanafshi در Modrinth ثبت می‌شود؟

**خیر**. هویت `TheAghaBanafshi` فقط در **تاریخچه‌ی commit‌های GitHub** ثبت می‌شود. API مادرینث برای دانلود عمومی نیازی به احراز هویت ندارد و هویت کاربر را ثبت نمی‌کند.

### ❓ آیا می‌توانم از این مخزن به‌صورت خصوصی استفاده کنم؟

**بله**. کافی است مخزن را Private کنید. GitHub Actions در مخازن خصوصی هم رایگان است (تا سقف مشخصی در ماه).

### ❓ محدودیت GitHub Actions چقدر است؟

- مخازن عمومی: **نامحدود** (رایگان)
- مخازن خصوصی: **۲۰۰۰ دقیقه در ماه** (رایگان)

از آنجا که هر اجرا فقط چند ثانیه طول می‌کشد، محدودیت عملاً نگران‌کننده نیست.

### ❓ آیا فایل‌ها با نسخه‌ی جدید جایگزین می‌شوند؟

**بله**، اگر فایل با همان نام وجود داشته باشد، `git-auto-commit-action` آن را به‌روزرسانی می‌کند. اگر نام فایل متفاوت باشد، فایل جدید اضافه می‌شود.

---

## 🛠️ عیب‌یابی

### خطای `لینک قابل شناسایی نیست`

فرمت لینک را بررسی کنید. باید شامل یکی از الگوهای زیر باشد:

```
https://modrinth.com/resourcepack/<slug>
https://modrinth.com/mod/<slug>
https://modrinth.com/datapack/<slug>
https://modrinth.com/shader/<slug>
https://modrinth.com/plugin/<slug>
```

### خطای `نسخه‌ای مطابق با X پیدا نشد`

نسخه‌ی موجود در `version.txt` را با لیست نسخه‌های پشتیبانی‌شده در صفحه‌ی Modrinth پروژه مقایسه کنید.

### خطای `Permission denied` هنگام Push

بررسی کنید که در فایل workflow این خط وجود دارد:

```yaml
permissions:
  contents: write
```

و اینکه در **Settings → Actions → General** گزینه‌ی **Read and write permissions** فعال باشد.

---

## 🤝 مشارکت

اگر ایده یا بهبودی دارید:

1. مخزن را Fork کنید
2. یک شاخه‌ی جدید بسازید (`git checkout -b feature/improvement`)
3. تغییرات را Commit کنید (`git commit -m 'افزودن ویژگی جدید'`)
4. Push کنید (`git push origin feature/improvement`)
5. یک Pull Request باز کنید

---

## 📄 مجوز

این پروژه تحت مجوز MIT منتشر شده است. برای جزئیات فایل [LICENSE](LICENSE) را ببینید.

---

## 🙏 تقدیر

- [Modrinth](https://modrinth.com) برای API عالی و رایگان
- [GitHub Actions](https://github.com/features/actions) برای زیرساخت رایگان
- [stefanzweifel/git-auto-commit-action](https://github.com/stefanzweifel/git-auto-commit-action) برای اکشن کامیت خودکار

---

<div align="center">

**ساخته شده با ❤️ توسط TheAghaBanafshi**

</div>
