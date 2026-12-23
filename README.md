# Plavno Desktop

Неофициальный мод Telegram Desktop 7.5.4 для Windows: настраиваемые переходы
между экранами, скорость анимаций, форма аватарок, секунды во времени.

- `plavno-desktop.patch`, `plavno-lib_ui.patch`: правки к исходникам Telegram Desktop.
- `UPSTREAM`: коммит, к которому они применяются.
- `.github/workflows/build.yml`: сборка `Plavno.exe`.
- `installer/`: установщик на Inno Setup, собирается в `.github/workflows/installer.yml`.

Ключ Telegram API в репозиторий и сборку не входит. Свой api_id и api_hash
вводятся в приложении при первом запуске, получить их можно на my.telegram.org.

Мод не связан с Telegram. Исходный код: https://github.com/telegramdesktop/tdesktop,
лицензия GPL v3 с исключением для OpenSSL, на правки действует она же.
