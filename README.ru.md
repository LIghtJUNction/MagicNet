# MagicNet

<!-- readmeter:views -->
![README](https://github.com/LIghtJUNction/gh-readmeter/releases/download/portfolio-readmeters/repo-998453022.gif)![README views (estimated)](https://img.shields.io/github/downloads/LIghtJUNction/gh-readmeter/portfolio-readmeters/repo-998453022.gif.svg?label=README+%E6%9F%A5%E7%9C%8B%E6%AC%A1%E6%95%B0%EF%BC%88%E4%BC%B0%E7%AE%97%EF%BC%89&style=flat-square&labelColor=24292f&color=087f70&displayAssetName=false)
<!-- /readmeter:views -->

После установки модуля достаточно добавить одну ссылку на подписку.

[简体中文](README.zh-CN.md) · [English](README.en.md) · [Русский](README.ru.md)

## Спонсоры

<p align="center">
  <a href="https://www.jtti.cc/zh?g=zzChromaOS" target="_blank" rel="sponsored noopener">
    <img src="docs/images/jtti-banner.png" alt="Jtti.cc HK/JP/US/SG CN2 Cloud Servers" width="420" />
  </a>
</p>

Отдельная благодарность **[Jtti.cc](https://www.jtti.cc/zh?g=zzChromaOS)** за спонсорскую поддержку серверной инфраструктуры проекта MagicNet.

- Серверы Jtti.cc CN2 (Гонконг / Япония / США / Сингапур) со скидкой от 40% OFF — премиальные маршруты CN2 GIA / 9929 / CMIN2, без оверселлинга, отличный выбор для хостинга сайтов.
- Собственное оборудование и IP-ресурсы Jtti.cc — стабильность в часы пик, пожизненная повторяющаяся скидка, поддержка USDT / Alipay / PayPal.

По умолчанию используется конфигурация **MagicNet**. При необходимости можно выбрать **полную конфигурацию sing-box от провайдера** и применить [переопределения конфигурации](https://github.com/LIghtJUNction/magicnet-android/blob/main/docs/config-overrides.md).


Режим по умолчанию импортирует узлы подписки в шаблон модуля; готовых подписок и узлов нет. Режим провайдера принимает один источник с полной конфигурацией sing-box JSON. Списки узлов, ссылки и подписки Clash используют режим по умолчанию. DNS, правила и группы провайдера сохраняются с адаптацией Android, защитой DNS от зацикливания и локальным API. После сохранения выбора WebUI запускает обновление существующих подписок; команда CLI только сохраняет выбор и требует последующего обновления. Новая база применяется после успешного обновления.

Переопределения используют JSON Merge Patch: объекты объединяются, массивы заменяются целиком, `null` удаляет поле. Пример: `{"log":{"level":"info"}}`. Сохранение черновика не активирует его; используйте **Save and apply**. Сброс убирает переопределения, сохраняя базовую конфигурацию. Управляемые входы и API меняются отдельными настройками. В режиме провайдера управление политиками MagicNet для приложений, DNS, Wi-Fi и точки доступа ограничено. Используйте переопределения или режим по умолчанию. См. [источники конфигурации](https://github.com/LIghtJUNction/magicnet-android/blob/3192a0f6b03e64a6fc1b0811e9d0c3d5ebce269e/docs/configuration-sources.md).

Сохранённый выбор, применённая конфигурация, работающий процесс и доступность сети — отдельные состояния. Проверка соединения обращается к определённым HTTPS-адресам через выбранный прокси. Успех не доказывает доступность всех приложений и доменов, а ошибка не означает остановку всего трафика. Проверка задержки узла не заменяет проверку реального приложения.

## Другой открытый проект автора MagicNet: SSMCP

Хотите, чтобы ИИ-ассистент работал с несколькими устройствами? **[SSMCP (Secure Sharing MCP)](https://github.com/LIghtJUNction/ssmcp)** — MCP-шлюз с возможностью самостоятельного размещения и интерфейсом командной строки. Он подключает выбранные файлы, команды и локальные MCP-сервисы к ИИ-клиентам через явно разрешённые подключения ресурсов. Это отдельный, необязательный проект.

[SSMCP на GitHub](https://github.com/LIghtJUNction/ssmcp) · [Быстрый старт (англ.)](https://ssmcp.lmm.best/guide/en)

## Установите на телефон

<a href="https://github.com/LIghtJUNction/MagicNet/releases/latest"><img src="https://github.com/LIghtJUNction/MagicNet/releases/download/readme-gifs-v1.0.0/magicnet-install.gif" alt="ZIP-модуль MagicNet устанавливается на Android с root. После перезагрузки модуль включается. Открыть загрузки." width="100%" /></a>

**Для телефонов Android arm64 с root и Magisk, KernelSU или APatch.** Откройте [последний выпуск программы](https://github.com/LIghtJUNction/MagicNet/releases/latest) и выберите архив.

| Файл | Когда выбрать |
| --- | --- |
| `MagicNet.zip` | Телефон может скачать компоненты во время установки |
| `MagicNet-full.zip` | Нужна установка без сети, с компонентами внутри архива |

Установите ZIP через менеджер root, перезагрузите телефон и откройте WebUI модуля. Отключите **Частный DNS / Private DNS** в Android, чтобы DNS обрабатывался по настройкам модуля.

## Добавьте свою подписку

<a href="https://github.com/LIghtJUNction/magicnet-android/blob/main/docs/user-guide.md#url-与本地订阅"><img src="https://github.com/LIghtJUNction/MagicNet/releases/download/readme-gifs-v1.0.0/magicnet-subscription.gif" alt="Подписка проходит проверку и раскрывается в узлы A, B и C. Открыть руководство." width="100%" /></a>

На странице **Подписки** вставьте свой публичный HTTPS-адрес подписки и нажмите **Добавить и включить**. MagicNet подготовит и проверит конфигурацию перед применением. Также доступен импорт локального файла. При ошибке проверки сохраняется предыдущая рабочая конфигурация. Подписки и узлы вы добавляете сами.

[Подробное руководство, на китайском](https://github.com/LIghtJUNction/magicnet-android/blob/main/docs/user-guide.md)

## При необходимости: маршруты приложений

<a href="https://github.com/LIghtJUNction/magicnet-android/blob/main/docs/user-guide.md#应用策略"><img src="https://github.com/LIghtJUNction/MagicNet/releases/download/readme-gifs-v1.0.0/magicnet-routing.gif" alt="После MagicNet браузер переключается с Proxy на Direct. Другие приложения сохраняют маршруты. Открыть настройки приложений." width="100%" /></a>

Для дополнительных настроек откройте **Приложения** и назначьте нужную политику. На схеме меняется маршрут браузера.

| Политика | Как идёт трафик |
| --- | --- |
| **Proxy** | MagicNet направляет приложение через прокси |
| **Direct** | MagicNet обрабатывает трафик и использует прямой выход |
| **Bypass** | Приложение обходит перехват трафика и DNS в MagicNet |

Также можно настроить правила для [Wi-Fi](https://github.com/LIghtJUNction/magicnet-android/blob/main/docs/user-guide.md#wi-fi-ssidbssid-策略) и маршрут устройств в [уже включённой точке доступа](https://github.com/LIghtJUNction/magicnet-android/blob/main/docs/user-guide.md#热点).

## При необходимости: узлы и проверка соединения

<a href="https://github.com/LIghtJUNction/magicnet-android/blob/main/docs/user-guide.md#节点测试与自动组"><img src="https://github.com/LIghtJUNction/MagicNet/releases/download/readme-gifs-v1.0.0/magicnet-nodes.gif" alt="Выбор узла B меняет активный выход. Открыть инструкции по узлам и состоянию." width="100%" /></a>

Если нужно изменить узел, откройте **Узлы**, проверьте задержку и выберите узел вручную или автоматическую группу. Затем проверьте соединение в разделах **Обзор** и **Диагностика**. По умолчанию используется **TUN**. Режим eBPF требует поддержки ядра устройства.

Анимации иллюстрируют управление и маршрутизацию. За подробностями обратитесь к [руководству](https://github.com/LIghtJUNction/magicnet-android/blob/main/docs/user-guide.md). [Сообщить о проблеме](https://github.com/LIghtJUNction/MagicNet/issues).

## Одной ссылки достаточно

<a href="https://github.com/LIghtJUNction/MagicNet/releases/download/promo-2026-12-11-one-link-v1/magicnet-one-link.mp4"><img src="https://github.com/LIghtJUNction/MagicNet/releases/download/promo-2026-12-11-one-link-v1/magicnet-one-link-preview.gif" alt="После установки модуля добавьте ссылку на подписку и нажмите Добавить и включить. Поле превращается в состояние готовности и ноль ручных настроек. Открыть 14-секундный ролик без звука." width="100%" /></a>

Иллюстрация стандартного запуска после установки модуля: ссылка на подписку, **Добавить и включить**, затем автоматическая подготовка конфигурации. Адрес и длительность анимации приведены для иллюстрации.

[Скачать ролик · 14 с, MP4 без звука](https://github.com/LIghtJUNction/MagicNet/releases/download/promo-2026-12-11-one-link-v1/magicnet-one-link.mp4) · [Исходники ролика](docs/promo/one-link/)

<details>
<summary>Для ИИ и разработчиков · исходники, сборки и проверки</summary>

Версия рецепта: 0.3.58; текущий gitlink: `d9736007fe1a1daa82715312f219b7a74380f160`; текущий выпуск Android: [v1.9.51 / 10669](https://github.com/LIghtJUNction/MagicNet/releases/tag/v1.9.51). [Установка и изменения](docs/releases/v1.9.51.md).

Основной репозиторий хранит Markdown-контракты продукта; `generated/magicnet-android/` закрепляет реализацию отдельным Git-подмодулем. Начните с [требований](recipes/magicnet/BUILD_PROMPT.md), [приёмки](recipes/magicnet/ACCEPTANCE.md) и [проверок](recipes/magicnet/VERIFICATION.md). Независимое восстановление начинается в пустом каталоге и использует полный набор рецептов. Исходники, секреты и данные устройства не входят в архив рецептов.

Клонирование: `git clone --recurse-submodules https://github.com/LIghtJUNction/MagicNet.git`. В существующей копии выполните `git submodule update --init --recursive generated/magicnet-android`. Подготовьте инструменты по [руководству сборки](generated/magicnet-android/docs/build.md), затем выполните `kam build -j 2` в подмодуле. Команды проверки рецепта и создания инструкции приведены в [основном руководстве](README.md#rebuild-from-the-recipe).

[Build and release MagicNet](https://github.com/LIghtJUNction/MagicNet/actions/workflows/release.yml) поддерживает `build`, `verify` и `publish`, повышение `patch/minor/major`, точную версию и `source_ref`. Сборка и приёмка Android используют один фиксированный коммит и версию. Стабильный индекс обновляется после проверки опубликованных файлов; предварительный выпуск его сохраняет. См. [публикацию и восстановление](docs/releasing.md).

Локальная сборка-кандидат `v1.9.1 / 10619` из исходников [`5169e071`](https://github.com/LIghtJUNction/magicnet-android/commit/5169e07155a47d16f3c5e610a8aa368cc2d08b02) проверена на одном физическом ARM64-смартфоне: обновление с сохранением настроек, HTTPS-запросы от обычного UID приложения с реальной подпиской, переходы по 14 страницам нажатие на кнопку Zashboard с загрузкой локальных узлов, а также отключение сотовой сети на 10 секунд и последующее наблюдение 180 секунд. HTTPS приложения восстановился; строгая проверка соединения с вышестоящим узлом сохранила endpoint_specific / degraded. Эти результаты относятся к данной сборке; более новый gitlink выше имеет отдельные результаты CI.

Более широкий охват OEM, минимальные версии Android/WebView и длительная нагрузка остаются непроверенными. [Проверки](recipes/magicnet/VERIFICATION.md) отделяют эти ограничения от завершённых тестов исходников, эмулятора и устройства. История импорта v1.8.0 и выпуска v1.8.1 сохранена в [источниках](recipes/magicnet/PROVENANCE.md).

Лицензия MagicNet — [MIT](LICENSE); сторонние компоненты сохраняют свои лицензии.

</details>
