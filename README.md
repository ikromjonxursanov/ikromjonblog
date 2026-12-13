# Ikromjon blog

Django asosidagi blog: foydalanuvchilar ro'yxatdan o'tadi, maqola yozadi va
izoh qoldiradi. Maqola matni Markdown formatida yoziladi.

## Imkoniyatlar

- Ro'yxatdan o'tish, kirish/chiqish, parolni o'zgartirish va tiklash
- Maqolalarni yaratish, tahrirlash, o'chirish (faqat muallifi o'zgartira oladi)
- Qoralama / e'lon qilingan holati — qoralamani faqat muallifi ko'radi
- Sarlavha va qisqacha mazmun bo'yicha qidiruv, sahifalash
- Izohlar (faqat tizimga kirgan foydalanuvchilar uchun)
- Admin panelda maqola va izohlarni boshqarish

## Texnologiyalar

| Qatlam | Nima ishlatilgan |
| --- | --- |
| Backend | Django 5.2, PostgreSQL |
| Frontend | Django templates, Bootstrap 5, crispy-forms |
| Matn | Markdown + bleach (HTML tozalash) |
| Deploy | Docker Compose, Nginx, Gunicorn, WhiteNoise |

## Lokal ishga tushirish

```bash
git clone https://github.com/ikromjonxursanov/ikromjonblog.git
cd ikromjonblog

python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements-dev.txt

cp .env.example .env              # SECRET_KEY va DEBUG=True ni yozing
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

`DATABASE_URL` ko'rsatilmasa, lokalda SQLite ishlatiladi — Postgres o'rnatish shart emas.

## Docker bilan ishga tushirish

```bash
cp .env.example .env              # SECRET_KEY, POSTGRES_* va DATABASE_URL ni to'ldiring
docker compose up --build
```

Konteyner ishga tushganda `entrypoint.sh` statik fayllarni yig'adi va
migratsiyalarni qo'llaydi. Sayt `http://localhost` manzilida ochiladi.

## Testlar va lint

```bash
python manage.py test
ruff check .
```

Har bir push va pull requestda GitHub Actions lint, migratsiya tekshiruvi va
testlarni ishga tushiradi (`.github/workflows/ci.yml`).

## Loyiha tuzilishi

```
config/     — settings, urls, wsgi/asgi
accounts/   — CustomUser modeli, ro'yxatdan o'tish
article/    — Article va Comment modellari, CRUD view'lar
pages/      — bosh sahifa va "Sayt haqida"
templates/  — umumiy shablonlar
nginx/      — reverse proxy konfiguratsiyasi
```

## Eslatmalar

- Maxfiy ma'lumotlar (`SECRET_KEY`, baza paroli) `.env` faylida saqlanadi va
  repoga qo'shilmaydi. Namuna sifatida `.env.example` bor.
- `DEBUG=False` bo'lganda qo'shimcha xavfsizlik sozlamalari yoqiladi. HTTPS
  sozlangan serverda `SECURE_SSL_REDIRECT=True` qilinadi.
- Maqola matni Markdown'dan HTML'ga aylantirilib, `bleach` bilan tozalanadi —
  shuning uchun foydalanuvchi kiritgan `<script>` kabi teglar saqlanmaydi.
