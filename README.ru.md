# Alcairn aports

[English](README.md)

В `alcairn/` находятся рецепты Alpine для Camera, Shell, Settings/Hello, PAM Locker, агента polkit, apk-ostree, его OCI-помощника и публичных ключей Alcard. Приложения собираются в Alpine aarch64 с нативным Rust, alpine-sdk и пакетами разработки, указанными в рецептах. Пакет сеанса Cardputer содержит обработчик XDG FileChooser и зависит от совместимой версии `alcard-files` с графическим диалогом Wayland. Пакет ключей имеет архитектуру noarch.

Рецепт клиента собирает `/usr/libexec/apk-ostree/boot` с libostree и GLib отдельно от консольного приложения. Пакет OCI зависит от Cosign 3. Дистрибутив должен установить свой доверенный открытый ключ Cosign в `/usr/lib/apk-ostree/cosign.pub` и хранить ключ подписи вне образа. Проверка рецептов не проверяет установленные развёртывания.

## Сборка и подпись

Передайте `prepare-sources.py` локальный каталог с Git-репозиториями `alcard-session`, `alcairn-libs`, `alcard-camera`, `alcard-files`, `alcard-store`, `alcard-shell`, `alcard-settings`, `alcard-lock`, `alcard-polkit-agent` и `apk-ostree`. Выполните команды из этого репозитория под пользователем abuild с настроенными ключами подписи. Для подготовки исходников нужны Git и Python 3.11 или новее.

```sh
python3 prepare-sources.py /path/to/source-repositories
out=$(mktemp -d)
for package in alcard-keys alcard-lock alcard-polkit-agent alcard-camera alcard-hello alcard-shell alcard-files alcard-settings-gui alcard-store alcard-desktop-shell apk-ostree apk-ostree-oci; do
    abuild -C "alcairn/$package" -P "$out" || exit 1
done
printf '%s\n' "$out/alcairn/aarch64"
```

Скрипт архивирует закреплённые Git-коммиты, сверяет SHA-512 с APKBUILD и проверяет ревизию подмодуля библиотек у каждого приложения. Во время сборки abuild повторно проверяет исходники. Cargo использует зафиксированный lockfile. OCI-помощник получает точку входа и патчи из закреплённого архива apk-ostree и применяет их к отдельному закреплённому архиву bootc. В пакет включаются исходные лицензии MIT и Apache. Для офлайн-сборки требуются заполненный кэш Cargo, включая Git-зависимости bootc, и проверяемый архив bootc в `SRCDEST`.

После успешной сборки abuild подписывает APK и обновляет подписанный `APKINDEX.tar.gz`. Чтобы подключить готовый репозиторий в тестовой Alpine, установите доверенный открытый ключ RSA через существующий канал доверия. Добавьте в `/etc/apk/repositories` адрес или смонтированный каталог, заканчивающийся на `/alcairn`, рядом с main и community подходящей версии Alpine. Выполните `apk update` и установите пакеты по имени. Закрытый ключ хранится в конфигурации abuild сборочной среды.

## Обновление рецепта

Выберите коммит исходников и проверьте его lockfile. Для приложения с alcairn-libs прочитайте ревизию подмодуля командой `git ls-tree COMMIT vendor/alcairn-libs`. Обновите переменные ревизий, имена архивов и SHA-512 в APKBUILD. Для расчёта хеша подставьте имя проекта и полный Git SHA в команду ниже. При изменении входов пакета поднимите его версию или ревизию.

```sh
git -C "$project" -c tar.umask=0022 archive --format=tar --prefix="$name-$commit/" "$commit" | sha512sum
```

Здесь находятся канонические рецепты apk-ostree. Проверка клиента запускает тесты Rust, проверяет отклонение параметров и статус JSON. Рецепт OCI сверяет контрольные суммы файлов интеграции и проверяет отклонение неверных запросов собранным помощником. Тестовые программы остаются в каталоге сборки. Подписанные транспорты и загрузку проверяйте отдельно в одноразовых системах.
