#!/bin/sh
set -e

# Statik fayllar nginx o'qiydigan named volume'ga yig'iladi, shuning uchun
# har ishga tushganda yangilab turamiz.
python manage.py collectstatic --noinput
python manage.py migrate --noinput

exec "$@"
