# Первый ход — Android (APK)

Нативная оболочка (WebView) для приложения из `../chess-school`. Всё приложение и шрифты лежат внутри APK, интернет не нужен.

- Готовый файл: `release/perviy-hod-1.0.apk` (Android 7.0 и новее).
- Пакет: `app.perviyhod`, версия 1.0.

## Установка на телефон
1. Скопируйте APK на телефон и откройте его.
2. Разрешите установку из этого источника, когда Android спросит.

## Сборка
```bash
./sync-web.sh                 # скопировать свежую веб-версию из ../chess-school
ANDROID_HOME=/path/to/sdk ./gradlew assembleRelease
# результат: app/build/outputs/apk/release/app-release.apk
```
Без переменных `PH_KEYSTORE`, `PH_KEYSTORE_PASSWORD`, `PH_KEY_ALIAS`, `PH_KEY_PASSWORD` APK подписывается отладочным ключом. Для Google Play нужен собственный ключ.
