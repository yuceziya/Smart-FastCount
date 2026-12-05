"""Android iskeletini olusturur ve Play Store icin ayarlar.

GitHub Actions bu betigi her derlemede calistirir:
  - flutter create ile android/ klasorunu olusturur (uygulama kimligi: com.verimsoft.fastcount)
  - lib/ ve pubspec.yaml dosyalarina dokunmaz (yedekleyip geri koyar)
  - Manifest: kamera ve depolama izinleri, uygulama adi
  - build.gradle.kts: compileSdk/targetSdk 36 (Android 16), release imzasi, R8 kapali
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile

APP_LABEL = "FastCount"
ORG = "com.verimsoft"
PROJECT = "fastcount"
TARGET_SDK = 36


def run(cmd):
    print("+", " ".join(cmd), flush=True)
    subprocess.run(cmd, check=True)


def backup_and_create():
    keep = tempfile.mkdtemp()
    shutil.copytree("lib", os.path.join(keep, "lib"))
    shutil.copy("pubspec.yaml", keep)
    run(["flutter", "create", "--platforms=android", "--org", ORG,
         "--project-name", PROJECT, "."])
    shutil.rmtree("lib")
    shutil.copytree(os.path.join(keep, "lib"), "lib")
    shutil.copy(os.path.join(keep, "pubspec.yaml"), "pubspec.yaml")
    # flutter create'in ekledigi ornek test bizim uygulamaya uymuyor
    shutil.rmtree("test", ignore_errors=True)


def patch_manifest():
    p = "android/app/src/main/AndroidManifest.xml"
    s = open(p, encoding="utf-8").read()
    perms = (
        '<uses-permission android:name="android.permission.CAMERA"/>\n'
        '    <uses-permission android:name="android.permission.WRITE_EXTERNAL_STORAGE" '
        'android:maxSdkVersion="28"/>\n'
        '    <uses-feature android:name="android.hardware.camera" android:required="false"/>\n'
        '    '
    )
    if "android.permission.CAMERA" not in s:
        s = s.replace("<application", perms + "<application", 1)
    s = re.sub(r'android:label="[^"]*"', f'android:label="{APP_LABEL}"', s, count=1)
    open(p, "w", encoding="utf-8").write(s)
    print("Manifest ayarlandi")


# Kotlin betiginde import'lar dosyanin en basinda olmali; android { } icinde
# "java" kelimesi Android eklentisinin java ayarina denk geldigi icin tam ad kullanilamiyor.
IMPORTS = "import java.io.FileInputStream\nimport java.util.Properties\n\n"

KEYSTORE_LOAD = '''val keystoreProperties = Properties()
val keystorePropertiesFile = rootProject.file("key.properties")
if (keystorePropertiesFile.exists()) {
    keystoreProperties.load(FileInputStream(keystorePropertiesFile))
}

android {'''

SIGNING_BLOCK = '''

    signingConfigs {
        create("release") {
            if (keystorePropertiesFile.exists()) {
                keyAlias = keystoreProperties["keyAlias"] as String
                keyPassword = keystoreProperties["keyPassword"] as String
                storeFile = file(keystoreProperties["storeFile"] as String)
                storePassword = keystoreProperties["storePassword"] as String
            }
        }
    }

    buildTypes {'''

RELEASE_SIGNING = '''signingConfig = if (keystorePropertiesFile.exists())
                signingConfigs.getByName("release")
            else
                signingConfigs.getByName("debug")
            isMinifyEnabled = false
            isShrinkResources = false'''


def patch_gradle():
    p = "android/app/build.gradle.kts"
    if not os.path.exists(p):
        sys.exit("HATA: android/app/build.gradle.kts bulunamadi (Flutter surumu beklenenden farkli)")
    s = open(p, encoding="utf-8").read()

    s, n1 = re.subn(r"compileSdk\s*=\s*[^\n]+", f"compileSdk = {TARGET_SDK}", s, count=1)
    s, n2 = re.subn(r"targetSdk\s*=\s*[^\n]+", f"targetSdk = {TARGET_SDK}", s, count=1)
    s, n3 = re.subn(r"\n\s*buildTypes\s*\{", SIGNING_BLOCK, s, count=1)
    s, n4 = re.subn(r'signingConfig\s*=\s*signingConfigs\.getByName\("debug"\)',
                    RELEASE_SIGNING, s, count=1)
    s, n5 = re.subn(r"(?m)^android\s*\{", KEYSTORE_LOAD, s, count=1)
    if not (n1 and n2 and n3 and n4 and n5):
        print(s)
        sys.exit(f"HATA: build.gradle.kts beklenen bicimde degil ({n1},{n2},{n3},{n4},{n5})")
    s = IMPORTS + s
    open(p, "w", encoding="utf-8").write(s)
    print("build.gradle.kts ayarlandi: compileSdk/targetSdk", TARGET_SDK, "+ release imzasi")


if __name__ == "__main__":
    backup_and_create()
    patch_manifest()
    patch_gradle()
