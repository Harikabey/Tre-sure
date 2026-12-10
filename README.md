# Tre-sure

TreOS mağazasında yer alacak bağımsız masaüstü uygulamaları.

## Uygulamaları çalıştırma

Python 3 ve PyQt5 gereklidir. Bağımlılığı proje kökünde kurun:

```bash
python3 -m pip install -r requirements.txt
```

Ardından istediğiniz uygulamanın betiğini çalıştırın:

```bash
python3 apps/not-defteri/not-defteri.py
python3 apps/takvim/takvim.py
python3 apps/hesap-makinesi/hesap-makinesi.py
python3 apps/dosya-yoneticisi/dosya-yoneticisi.py
python3 apps/terminal/terminal.py
python3 apps/tarayici/tarayici.py
```

Takvim etkinlikleri `~/.tre-sure/takvim-etkinlikleri.json` dosyasında saklanır.
Terminal, yalnızca kendi içindeki temel komutları çalıştırır. Tarayıcı bağlantıları
sistemin varsayılan web tarayıcısında açılır.
