# Tre-sure

TreOS mağazasında yer alacak bağımsız masaüstü uygulamaları.

## Uygulamaları çalıştırma

Python 3 ve PyQt5 kurduktan sonra uygulamalardan birini kendi dosyasından
başlatın:

```bash
python -m pip install -r requirements.txt
python apps/not-defteri/not-defteri.py
```

Diğer uygulamalar da aynı şekilde çalıştırılabilir:

- `apps/takvim/takvim.py`
- `apps/hesap-makinesi/hesap-makinesi.py`
- `apps/dosya-yoneticisi/dosya-yoneticisi.py`
- `apps/terminal/terminal.py`
- `apps/tarayici/tarayici.py`

Takvim etkinlikleri kullanıcıya ait uygulama verileri dizininde saklanır.
Terminalde çalıştırılan komutlar uygulamayı başlatan kullanıcının izinleriyle
çalışır. Tarayıcı, girilen HTTP(S) adreslerini sistemin varsayılan tarayıcısında
açar.
