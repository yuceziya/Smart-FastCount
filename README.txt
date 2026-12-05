SMART & FAST COUNT (FastCount)
Nebim V3 icin offline barkodlu sayim uygulamasi (Flutter, Android).

DERLEME (GitHub Actions)
  - main dalina her yuklemede APK ve AAB otomatik derlenir:
    .github/workflows/android.yml
  - Surum numarasi lib/version.dart icindeki appVersion'dan alinir (YYAA.NN).
    Play Store versionCode = noktasiz hali (2612.01 -> 261201). Her yeni
    Play Store yuklemesinde appVersion artirilmalidir.
  - android/ klasoru depoda tutulmaz; her derlemede tool/prepare_android.py
    ile olusturulur (com.verimsoft.fastcount, Android 16 / API 36 hedefi).

INDIRME
  - Imzali derlemeler: GitHub > Releases (FastCount-XXXX.XX.apk ve .aab)
  - Tum derlemeler: GitHub > Actions > ilgili calisma > Artifacts (7 gun saklanir)

IMZA (Play Store)
  GitHub > Settings > Secrets and variables > Actions altinda tanimli olmali:
    KEYSTORE_BASE64, KEYSTORE_PASSWORD, KEY_ALIAS, KEY_PASSWORD
  Keystore dosyasi ve sifreleri asla depoya konmaz.
