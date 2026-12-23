[English](README.md) · **Русский** · [Italiano](README.it.md)

# Чистый Android 12 для T95 (Allwinner H616)

Android 12 (TV) для ТВ-приставки T95 H616, собранный из официальных исходников
Orange Pi Zero 3 (`H618-Android12-Src`, BSP Allwinner) и портированный на T95. С b18 ядро обновлено
с 5.4.125 до **5.4.302**.
Без мусора, без вирусов, с патчами безопасности AOSP.

В этом репозитории — **патчи и инструменты** для сборки прошивки из исходников.
Готовый образ для прошивки — в [Releases](../../releases).

## Зачем

Стоковая прошивка T95 заражена (предустановленный софт сам ставит приложения и ходит в сеть).
Поэтому я собрал Android 12 с нуля из открытых исходников.

## Что внутри

- Android 12 (TV), 64 бит, сборка **user / release-keys**
- SELinux в режиме **enforcing** (в стоке и у Allwinner — permissive)
- Патчи безопасности AOSP **android-security-12.0.0_r34 → r69** (январь 2025) на 27 проектах (Bluetooth,
  frameworks/av, frameworks/base, webp, freetype, libxml2, skia и др.). Уровень патча **2025-01-01**
  (фреймворк). С b18 ядро **5.4.302** (исправления LTS до декабря 2025, последний выпуск 5.4); закрытые
  бинарники Allwinner (GPU, видео, Wi-Fi) обновить нельзя
- Все системные приложения и secure boot (toc0/toc1/vbmeta) подписаны **моими собственными ключами**
  (вместо публичных ключей SDK Allwinner, которыми может подписать кто угодно)
- Лаунчер **Arc Launcher** 1.3.0 (с u7b; 1.2.0 в b25; 1.0.10 с b21 по b24; GPL-форк LTvLauncher/FLauncher), пересобран без самообновления и с тёмным
  фоном по умолчанию: 0% CPU в покое, фокус пульта не теряется, если BT-мышь подключается во время загрузки. С b23
  главный экран сразу открывается со списком «All Apps» (нет «Избранного» по умолчанию, из-за которого приложения
  уходили за нижний край экрана), и рамка фокуса рисуется всегда (с некоторыми мышами, например Logitech M590, она
  пропадала, и казалось, что пульт не работает). В 1.2.0 добавлены Watch Next и обои Unsplash/Reddit. До b19
  лаунчером был **FLauncher** (форк osrosal 2025.07.001) с выключенной анимацией подсветки карточек (иначе 60 fps и
  ~95% одного ядра постоянно). Arc пока только на английском.
- Приложения: **F-Droid**, **SmartTube**, **VLC**, **Material Files**, **Downloader** (AFTVnews),
  WebView **Cromite 153** вместо старого AOSP WebView 91. В u7b также **Aurora Store**, **Obtainium** и **LocalSend**
- С b19: системное окно выбора файлов/папок (**DocumentsUI**) — нужно приложениям резервного копирования
  (например Alpha Backup) и для добавления SD-карты в Material Files; приложения видят температуру процессора;
  звук при загрузке на 24 дБ тише
- С b21: анимации окон/переходов 0,5x по умолчанию (на 1x Mali/HWC даёт разорванные кадры при открытии/закрытии
  приложений), тёмный нейтральный системный фон вместо логотипа Orange Pi, **VLC из F-Droid** (теперь обновляется
  через F-Droid), Bluetooth LE privacy только на контроллерах, которые её поддерживают (на чипах BT 4.0 BLE-мыши и
  пульты снова подключаются сами после перезагрузки)
- С b23: **установленные пользователем приложения могут запускаться при загрузке** (оверлеи температуры, виджеты
  погоды, опции «запуск при старте»). Менеджер фоновых процессов Allwinner (Awbms, `awbms_config`) блокировал
  `BOOT_COMPLETED` и фоновые сервисы всех приложений не из своего белого списка. Сборка теперь разделена по платам:
  имя образа, продукт Android и имя устройства указывают плату (см. [Как прошить](#как-прошить))
- С b25: один образ для обоих вариантов Wi-Fi платы H616-T95MAX-V4.0 (UWE5622 и XR819): ядро выставляет режим
  напряжения банка выводов PG (Wi-Fi) по напряжению, которое определяет процессор (ядро, `0006`). Переключатель
  «Системные звуки» снова в *Настройки → Настройки устройства → Экран и звук* (его убрал Allwinner), звуки нажатий
  выключены по умолчанию. Заставка по умолчанию — часы Arc Launcher (раньше была заставка, которой нет в прошивке).
  На переднем дисплее `boot` вместо `bOOt`
- ИК-пульт (включение из сна тоже), передний дисплей FD655 (часы + значки LAN/WiFi/USB),
  имя устройства `T95_h616`
- **Выключение с пульта**: долгое нажатие power → меню «Выключить / Перезагрузить» (управляется стрелками
  пульта). «Выключить» — приставка гасит HDMI и дисплей и ждёт, включение кнопкой power на пульте
  (с исходным кодом Allwinner приставка вместо выключения перезагружалась; в b13–b15 был обход в BL31, в b16
  исправлена настоящая причина, см. [Выключение](#выключение))
- RTC сохраняет время и флаги перезагрузки при перезагрузке (до b16 каждый сброс их обнулял)

Google-сервисов (GApps) нет. Приложения — через F-Droid, Aurora Store (в u7b предустановлен) или Downloader.

### Что убрано

- Уязвимости Allwinner: ADB по сети с root **без авторизации** (порт 5555 открыт для всей локальной сети),
  `runin.sh` (выполнял команды из файла на `/sdcard` от root), `preinstall` / `preloaddata` (тихая
  установка APK при запуске), `appsdisable`, `fix_traceing`, `platform_app` с `mlstrustedsubject`
- С u7b: **`qw`** — переименованный демон `su` из SDK Allwinner, который работает от root. Я его пропустил: **он есть во всех
  образах до u7b**. Политика SELinux допускает к нему только системные и platform-приложения (это видно из политики, на практике
  не проверено), поэтому обычные приложения должны блокироваться, но уязвимость в системном приложении могла бы дать root.
  Сообщено в [issue #5](../../issues/5). Теперь `tools/check_backdoors.py` останавливает мою сборку, если известный компонент
  такого рода появится снова
- 26 приложений: заводские тесты и демо Allwinner (Test_AD — меняет лого/анимацию загрузки, DragonBox,
  DragonAgingTV, DragonAtt, AwlogSettings, TvdFileManager, VideoPlayer, Update) и ненужное на ТВ
  (EasterEgg, Traceur, LiveTv, DeskClock, PhotoTable, WebScreensaver, Contacts, Calendar, Camera2, Music,
  SoundRecorder, ExactCalculator, QuickSearchBox, SimAppDialog, WAPPushManager, NfcNci, SecureElement)

## Проверено на

T95, плата **H616-T95MAX-V4.0**, Allwinner H616, 4 ГБ ОЗУ (8 × Samsung K4B4G0446B), PMIC **AXP806** (на моей
плате микросхема подписана **AXP305**: тот же ID 0x60 и те же регистры, работает как AXP806), Wi-Fi/BT **UWE5622**
(модуль подписан **AW859A**), контроллер дисплея FD6551,
Ethernet AC200 (100 Мбит).

**Работает:** загрузка, HDMI 1080p, Ethernet, Wi-Fi 2,4/5 ГГц, Bluetooth (колонка A2DP), аппаратное
декодирование видео (SmartTube VP9, VLC H.264 4K), GPU Mali-G31, ИК-пульт, сон/пробуждение и
выключение/включение пультом, дисплей FD655, обе USB.
**Не проверено:** звук через HDMI, CEC.

Вторая плата, **H616-T95MAX-AXP313A-V2.0** (PMIC **AXP313A**, Wi-Fi/BT **BCM43342**, 2 ГБ), имеет свою папку
`configs/t95-axp313`, свой продукт `apollo_t95axp313` и свой **релиз** (`axp313-b25-final`, раньше `axp313-final` и тестовые pre-release `axp313-*`), его проверил
пользователь 4PDA на версии с **eMMC**. С axp313-test11 там тоже работают сон и пробуждение: прерывание
пробуждения Wi-Fi (host-wake) блокировало лёгкий сон s2idle, теперь оно не будит систему (ядро, `0005`). О версии
этой платы с **NAND** см. ниже.

**Raw NAND** (SpecTek/Micron L85C, маркировка «PFC52 -10AL»): тестовая сборка [`t95-h616-u8c-nand2`](https://github.com/well83/t95-h616-android12/releases/tag/t95-h616-u8c-nand2).
На плате **H616-T95MAX-V4.0** (AXP305) одного пользователя она прошивается, загружается и работает: Wi-Fi, Ethernet, Bluetooth, пульт, перезагрузка и
выключение/включение ([issue #2](../../issues/2)). **На платах AXP313A-V2.0 с этой NAND она не запускается на 2 приставках из 2**: прошивается до конца,
но потом приставка не подаёт признаков жизни. На одной из них прошит ключ производителя; на другой причина, вероятно, та же, но это не подтверждено ([issue #4](../../issues/4)).
**Перед прошивкой проверьте `sunxi_rotpk`** ([как](#как-прошить)). Длительная работа не проверена.

Третья плата, **H61X-T95MAX-AXP313A-V3.0** (PMIC **AXP313A**, Wi-Fi **XR819**, только 2,4 ГГц, без Bluetooth, eMMC), использует
ту же папку и тот же продукт, что плата AXP313A, с тремя изменениями в device tree (`tools/t95_axp313_xr819_dts.sh`):
банк PG (SDIO Wi-Fi) на 3,3 В, как в стоковой прошивке X29, `sdc1` без режимов UHS, `device_type = "btlpm"` для `wireless_switch.ko`.
Её **релиз** — `axp313-xr819-b25-final` (раньше `axp313-xr819-final` и тестовые pre-release `axp313-xr819-test*`), проверил
пользователь 4PDA (Wi-Fi и LAN). С b25 в папке платы AXP313A eMMC в загрузчике работает на 3,3 В (`sdc_io_1v8 = 0`, без
HS200/HS400 при прошивке), как в стоковой прошивке iconBIT A32: на приставке этого пользователя прошивка `axp313-xr819-final`
останавливалась на 7% («fed_nand»), тестовая сборка `axp313-xr819-io33` с этим изменением прошилась. В Android eMMC работает как раньше.

На некоторых платах **H616-T95MAX-V4.0** (PMIC AXP806/AXP305) вместо модуля UWE5622 стоит микросхема **XR819** (только
2,4 ГГц, без Bluetooth). С b25 их покрывает тот же образ `b25-final`: в `configs/t95-axp806` теперь нет фиксированного
напряжения банка PG (`allwinner,auto-power-mode` с ядром `0006`) и есть `device_type = "btlpm"`. Раньше три изменения
для XR819 были в тестовом pre-release `b24-xr819`. Пользователями с XR819 пока не подтверждено.

**Единый образ (релиз `t95-h616-u8c`; тестовые pre-release от `t95-h616-u3` до `u6-cmd11`).** Папка платы `configs/t95-h616`, продукт `apollo_t95h616`: один образ
для H616-T95MAX-V4.0 и плат AXP313A с eMMC, как стоковая прошивка iconBIT A32. Device tree ядра — от AXP313A (AXP1530);
если U-Boot находит AXP806, он применяет overlay `dtbo/p1.dts` к своему device tree и, с патчем 16, к device tree ядра.
Напряжения для прошивки U-Boot берёт из узла `axp806_power_sply` / `axp1530_power_sply` найденного PMIC. Android видит
результат в `ro.boot.t95_pmic` и включает лёгкий сон (s2idle) только с AXP1530. Работает на моей V4.0 (u7b), на моей T95MAX-AXP313A-V3.0 с LG642 (u8c) и на
H616-T95MAX-AXP313A-V2.0 пользователя (u3). С u3 одна H61X-T95MAX-AXP313A-V3.0 с XR819 не прошивалась: останавливалась на 7%,
и после этой неудачной попытки приставка принимала только стоковую прошивку iconBIT, а после неё снова наш образ для
своей платы. Причина неизвестна, поэтому отдельные образы b25 остаются доступны для такого случая, но в них ещё есть `qw`
(см. [Что убрано](#что-убрано)).

**Wi-Fi SV6256P** (iComm/SSV, SDIO ID `3030:3030`, встречается на некоторых платах AXP313A): драйвер и исправления есть в u8c, но
**работа ещё не подтверждена**. На плате пользователя `u6-cmd11` обнаружила чип, но Wi-Fi через мгновение сам выключался; в u7b
и u8c есть ещё по два изменения, на этом чипе пока не проверенные.

Смотрите надпись на плате: **H616-T95MAX-V4.0** (эта приставка, PMIC AXP806 или AXP305) с eMMC = файлы `T95-AXP806-…` (NAND: только тестовая сборка `t95-h616-u8c-nand2`),
**H616-T95MAX-AXP313A-V2.0** с eMMC = файлы `T95-AXP313-eMMC-…` (NAND: только тестовая сборка `t95-h616-u8c-nand2`),
**H61X-T95MAX-AXP313A-V3.0** (Wi-Fi XR819) = файлы `T95-AXP313-eMMC-a12-b25-xr819-final-…`,
**H616-T95MAX-V4.0** с Wi-Fi XR819 вместо UWE5622 = те же файлы `T95-AXP806-…` (с b25).
Единый образ `T95-H616-…` (релиз `t95-h616-u8c`) — для всех них, кроме NAND.
Внутри сборки эти платы называются **T95-AXP806** и **T95-AXP313** (`-eMMC` / `-NAND`). Не прошивайте образ для одной
платы на другую: в имени файла указано, для какой он платы (`T95-AXP806-…`, `T95-AXP313-eMMC-…`;
b23 и тестовые сборки: `update.T95-…`; до b22: `t95axp806` / `t95axp313`).

> [!WARNING]
> T95 бывают с разной памятью, PMIC и Wi-Fi. На другой ревизии платы прошивка может не загрузиться —
> см. [Как вернуться](#как-вернуться-на-сток-или-другую-прошивку).

## Как прошить

> [!IMPORTANT]
> **Сначала проверьте, прошит ли ключ (`sunxi_rotpk`).** На некоторых приставках ключ производителя прошит в eFuse процессора.
> Такая приставка запускает только прошивки, подписанные этим ключом: мои образы прошиваются до конца, но потом приставка не
> подаёт признаков жизни. Удалить ключ нельзя. На той прошивке, которая стоит сейчас, выполните с правами root (например, `su` в Termux):
>
> ```
> cat /sys/class/sunxi_info/sys_info
> ```
>
> - `sunxi_rotpk : 0`: ключ не прошит, можно продолжать.
> - `sunxi_rotpk : 1`: **не прошивайте мои образы**, оставайтесь на прошивке, которая работает.
>
> Само по себе `sunxi_secure : secure` не мешает. Без root: если на вашей приставке запускаются и сток A27/A29, и iconBIT A32,
> ключ не прошит, потому что они подписаны разными ключами.

1. **Сохраните свою текущую прошивку**, если она у вас есть (или найдите сток для своей ревизии).
2. Нужен кабель USB A-A (папа-папа) и PhoenixSuit (Windows) или OpenixSuit (Linux).
3. Скачайте из [Releases](../../releases) единый образ `T95-H616-a12-u8c-user.img.xz` (релиз `t95-h616-u8c`, все платы выше
   с eMMC). Если он не прошивается, есть старые отдельные образы: `T95-AXP806-a12-b25-final-user.img.xz`
   (H616-T95MAX-V4.0 с UWE5622 или XR819, релиз `b25-final`) или `T95-AXP313-eMMC-a12-b25-final-user.img.xz`
   (H616-T95MAX-AXP313A-V2.0 с eMMC, релиз `axp313-b25-final`) или `T95-AXP313-eMMC-a12-b25-xr819-final-user.img.xz`
   (H61X-T95MAX-AXP313A-V3.0, релиз `axp313-xr819-b25-final`), для root — файл `-magisk-`
   того же релиза, и распакуйте (7-Zip в Windows, `xz -d` в Linux), затем
   выберите `.img`, режим полной прошивки (Full Erase).
4. На выключенной приставке зажмите кнопку reset (в отверстии AV), подключите USB к ПК, отпустите кнопку
   через 3–5 с — начнётся прошивка.
5. Первая загрузка ~1–2 минуты.

Альтернатива без кабеля: microSD, подготовленная в PhoenixCard (режим «Product»).
**Все данные на приставке будут стёрты.** Файл `.img` — это всегда полная прошивка, а не обновление с сохранением данных.

С b23 в имени продукта и устройства Android есть плата (`apollo_t95axp806` / `apollo_t95axp313`, единый
образ: `apollo_t95h616`; раньше `apollo_t95` для обеих), поэтому OTA-пакет одной платы не установится на другую. При переходе с b22 и более ранних версий один раз
прошейте полный образ.

### Как вернуться на сток или другую прошивку

Прошивка **не записывает ключи в eFuse** (rotpk не прожигается — загрузчик пишет
`don't have rotpk, skip check`). Приставка не привязывается к моим ключам: можно в любой момент прошить
сток или любую другую прошивку для T95 в формате secure (toc0/toc1) тем же способом. Режим FEL (reset +
USB) находится в ПЗУ процессора, стереть его нельзя — приставка всегда восстанавливается. Если в вашей приставке уже прошит
ключ производителя (`sunxi_rotpk : 1`), запустится только прошивка, подписанная этим ключом.

> [!IMPORTANT]
> **Secure bit.** Образ в формате secure: при прошивке загрузчик пишет `burn sboot ok, set secure bit`.
> На моей приставке (как и обычно на T95 H616 со стоковой прошивкой) процессор уже в режиме secure
> с завода — ничего не меняется. Но если ваша приставка продавалась с **не-secure** прошивкой, режим
> secure включится **навсегда**: дальше будут загружаться только прошивки secure (toc0/toc1), подписанные
> любым ключом, если `sunxi_rotpk` равен 0 ([см. выше](#как-прошить)). Проверить до прошивки: сток secure, если в образе есть `toc0.fex`/`toc1.fex` (а не только
> boot0/u-boot), или по логу UART.

## Особенности

- **ADB только по сети**: «Настройки → Настройки устройства → Об устройстве», 7 нажатий на «Сборка» →
  «Для разработчиков» → включить «Отладка по USB». После этого adbd слушает порт 5555:
  `adb connect IP-приставки:5555` и подтвердите компьютер на экране пультом. По умолчанию ADB выключен.
  По кабелю USB ADB не работает: USB0 у T95 только host (нет пина ID), кабель A-A — только для прошивки.
- Короткое нажатие power — сон, долгое — меню выключения. «Выключить» — глубокий standby (U-Boot + BL31),
  а не полное отключение питания: блок питания под напряжением, включение — с пульта. Обесточить
  полностью — только вынуть блок питания.
- При первом запуске Bluetooth может запуститься на ~5 с позже (восстанавливается сам).
- Downloader (AFTVnews) — бесплатное закрытое приложение с рекламой (AdMob/Meta); при желании удалите
  обновления/отключите.
- Arc Launcher пересобран и подписан моим ключом: обновления от автора поверх не встанут, он обновляется
  вместе с прошивкой.
- В b21 VLC заменён с APK VideoLAN на сборку F-Droid (другая подпись): если вы обновляли VLC на b20 или раньше,
  это обновление в `/data` после прошивки b21 пропадёт.
- Aurora Store 4.8.6 (u7b) подписан ключом разработчика, а не F-Droid, поэтому основной репозиторий F-Droid его не обновляет.
  Чтобы обновлять, добавьте `https://gitlab.com/AuroraOSS/AuroraStore` в Obtainium (файл `AuroraStore-<версия>.apk`, не `-hw` и не
  `-preload`) или репозиторий IzzyOnDroid в F-Droid.
- Видео VP9 в 4K работает до 30 fps: декодер Allwinner отказывается от 4K при 60 fps. Если SmartTube на таком видео бесконечно
  загружается, ограничьте формат видео до 1080p 60 fps в его настройках.
- Сборка user: у пользователя нет доступа к root, нет shell на UART (в образах до u7b есть root-демон `qw`, см.
  [Что убрано](#что-убрано)). С b19 есть и вариант **Magisk** (`-magisk`): та же сборка
  с `boot.img`, пропатченным Magisk; для управления root установите приложение Magisk с его страницы на GitHub.

## Сборка из исходников

### База

Официальные исходники Orange Pi Zero 3 **H618-Android12-Src** (Google Drive Orange Pi, 13.07.2023, архив
`H618-Android12-Src.tar.gz{aa..ar}`, md5 из папки Orange Pi совпадает). Плата Zero 3 в исходниках
называется **p2** (продукт `apollo_p2`); для T95 добавлены конфигурации плат **t95-axp806** и **t95-axp313**
(папки longan с описанием железа: device tree, DRAM, PMIC; на основе p2) и продукты
**apollo_t95axp806** и **apollo_t95axp313** (Android), а также тестовая плата единого образа **t95-h616** / **apollo_t95h616**,
с общей частью `device/softwinner/apollo/t95-common`.
Система для сборки: Ubuntu 22.04.

**Ключей подписи в репозитории нет**: генерируйте свои (`tools/gen_app_keys.sh` для ключей приложений,
`dragonsecboot` для `toc_keys`).

### Файлы

| Файл | Содержание |
|---|---|
| `longan/device/config/chips/h618/configs/t95-axp806/` | готовая папка платы `t95-axp806` (скопировать в исходники; до b22 называлась `t95`): `configs/p2` (Zero 3) + изменения: `board.dts` ядра (AXP806, eMMC DDR52, gmac1+AC200, LED, VBUS PH8, USB0 host, ИК fe02, OPP…), `sys_config.fex` (DRAM из стока T95), `uboot-board.dts` |
| `patches/03a-device-apollo-t95-vs-p2.patch` | устройство `apollo-t95` = копия `apollo-p2` + изменения (патч 14 делит его на две платы) (BoardConfig, sepolicy, FD655, ИК-раскладка, HDMI 1080p, RRO NetworkStack, WebView overlay, `apps/Android.mk`) |
| `patches/03b-product-apollo_t95-vs-p2.patch` | `apollo_t95.mk` = копия `apollo_p2.mk` + изменения |
| `patches/04-aw-fixes-64bit-security.patch` | исправления Allwinner: сборка 64 бит (модули с 32-битными блобами → 32 бит, printf/типы, ABI-дампы, HDR10+), безопасность (ADB по сети без авторизации, `platform_app mlstrustedsubject`, `service_contexts`, `/dev/watchdog`), `AndroidProducts.mk`, `pack4dist`, уровень патча 2025-01-01 |
| `patches/05-aosp-security-r34-r69.patch` | патчи безопасности AOSP android-security-12.0.0_r34 → r69 (27 проектов), включая разрешённые конфликты и `make update-api`. Сюда же входит одна строка T95 в `system/bt/btif/src/btif_dm.cc` (имя BT из `bluetooth.device.default_name`) |
| `patches/06-flauncher-v2025.07.001-t95.patch` | [FLauncher](https://github.com/osrosal/flauncher) (тег v2025.07.001): анимация подсветки выключена по умолчанию. Сборка: Flutter 3.24.5, JDK 17, `flutter build apk --release --split-per-abi --target-platform android-arm64` |
| `patches/08-poweroff-menu-t95.patch` | выключение и меню: долгое нажатие power = меню Выключить/Перезагрузить (overlay `apollo-t95` `config.xml`), SystemUI `GlobalActionsDialogLite`: кнопки выбираются стрелками пульта (фокус, белая рамка), FD655 гаснет при выключении (`fd655.rc` on shutdown), SELinux: audio.routing, dontaudit installd |
| `patches/09-rtc-axp806-offctl-t95.patch` | исправление сброса RTC (b16): U-Boot (`pmu_axp806.c`) и ядро (`axp2101.c`) сбрасывают бит 4 регистра AXP806 0x32 (OFF_CTL), который включает бинарный sboot. С ним каждый сброс SoC обнулял весь домен RTC. См. [Выключение](#выключение) |
| `patches/10-b19-t95-axp313.patch` | b19: DocumentsUI (его убирал override `TvdFileManager`), SELinux: приложения читают температуру процессора (`sysfs_thermal`, `sysfs_temp`). Для платы AXP313A: `PRODUCT_BOARD` из `T95_BOARD` (заменено двумя продуктами патча 14), лёгкий сон s2idle (`axp313-s2idle.rc`, `/sys/power/mem_sleep` → `sysfs_power`), BCM43342 в `libhwinfo.c`, `config.txt` AP6334 с ccode XZ/11. Только для тестовых сборок (`T95_LOGGER=1`): сборщик логов `t95log` (dmesg/logcat в `/sdcard/T95_LOG`) |
| `patches/11-b21-t95.patch` | b20/b21: анимации 0,5x по умолчанию (overlay SettingsProvider `defaults.xml`), Bluetooth LE local privacy только если контроллер умеет LL privacy (`btif_dm.cc`), Arc Launcher вместо FLauncher (`apps/Android.mk`, `apollo_t95.mk`), VLC из F-Droid. Фон создаёт `tools/t95_wallpaper.py` |
| `patches/12-arclauncher-1.0.10-t95.patch` | [Arc Launcher](https://github.com/meddouribadis/arclauncher) (тег 1.0.10): тёмный фон по умолчанию; с b23 (1.0.10-t95.4) нет «Избранного» по умолчанию (главный экран открывается на All Apps) и подсветка фокуса всегда включена (`FocusHighlightStrategy.alwaysTraditional`). Сборка: Flutter 3.41.9, `flutter build apk --release --flavor play --split-per-abi --target-platform android-arm64` (во flavor `play` нет самообновления) |
| `patches/07-kernel-5.4.302/` | ядро 5.4.125 → 5.4.302 (с b18): скрипт merge ACK, разрешённые конфликты, 0001–0003 (0003 — исправление зависания после сна), только плата AXP313A: 0004 — BCM43342 в bcmdhd, 0005 — host-wake Wi-Fi больше не будит систему (`oob_wake=0`, исправляет s2idle); с b25 (t95-axp806, t95-h616): 0006 — режим напряжения банков выводов без `vcc-pX` по `PIO_POW_VAL`; с u4 (t95-h616): 0007 — возвращена проверка `CAP_SYS_RAWIO` для `/dev/mem` и `/dev/port`, 0008 — драйвер `ssv6x5x` (Wi-Fi iComm SV6256P); с u4-iec3: 0009 = `bcmdhd` без `MFP` (прошивка LG642/BCM43342 не умеет PMF); с u5: 0010 = `CRYPTO_LZ4` (zram сжимает lz4; раньше запись `lz4` в `comp_algorithm` не проходила, и zram откатывался на lzo-rle); с u6-nand1: 0011 = NAND SpecTek/Micron L85C («PFC52 -10AL») на 40 МГц, как в стоке и iconBIT A32 (было 75 МГц); с u8c: 0012 = `ssv6x5x` объявляет `MFP_CAPABLE` (PMF, WPA3; на этом чипе не проверено). См. [Ядро](#ядро) |
| `patches/13-b23-t95.patch` | b23: менеджер фоновых процессов Allwinner без блокировок (`device/softwinner/common/config/awbms_config`: `blockBroadcast`, `skipService` = false) — приложения пользователя получают `BOOT_COMPLETED` и могут запускать сервисы; комментарий Arc в `apps/Android.mk` |
| `patches/14-split-boards-t95axp806-t95axp313.patch` | b23: по продукту на плату. `apollo_t95.mk` → `t95-common/t95_product.mk` (общий), новые `apollo_t95axp806.mk` / `apollo_t95axp313.mk`, папки устройств `apollo-t95axp806` / `apollo-t95axp313` (BoardConfig, `system/`, camera); apps, overlay, sepolicy, `t95/`, `t95log/` перенесены в `t95-common`. Содержит переименования: применять через `git apply` |
| `patches/15-b24-fd655-boot.patch` | b24: передний дисплей показывает `boot` через несколько секунд после включения, как стоковая прошивка (`fd655.rc`: `on early-init`); раньше он был тёмным до запуска службы часов (10–15 с) |
| `longan/device/config/chips/h618/configs/t95-axp313/` | папка платы H616-T95MAX-AXP313A-V2.0: AXP313A (как у Zero 3), DRAM из стоковой прошивки A29, тактовая 32 кГц для AP6334, выводы NAND; с b25 eMMC на 3,3 В в загрузчике (`sdc_io_1v8 = 0`, `pc_bias` 3300, как в iconBIT A32); создаётся двумя инструментами `t95_axp313_*` |
| `patches/16-t95h616-unica.patch` | единый тестовый образ (pre-release `t95-h616-u3`): продукт `apollo_t95h616` / устройство `apollo-t95h616` (`dragon_toc.cfg` с элементом `dtbo` в toc1, потому что приставка загружается в режиме secure), `axp1530-s2idle.rc` (s2idle только при `ro.boot.t95_pmic` = `axp1530`), U-Boot: overlay PMIC из boot_package применяется к копии device tree (при ошибке device tree остаётся прежним) и также к device tree ядра (`sunxi_replace_fdt.c`). В отдельных образах для каждой платы изменение U-Boot ничего не делает (нет `dtbo` или PMIC = `pmu0`) |
| `longan/device/config/chips/h618/configs/t95-h616/` | папка платы единого образа: `sys_config.fex` = t95-axp806 (DRAM `select_mode` 0, как в iconBIT A32) + `[axp1530_power_sply]`; `board.dts` ядра = t95-axp313 (AXP1530) + авто-режим банка PG, `device_type = "btlpm"`, `/firmware/android/t95_pmic`; `dtbo/p1.dts` = overlay AXP806 (регуляторы t95-axp806); `uboot-board.dts` с `axp806_power_sply` / `axp1530_power_sply` |
| `patches/16a-b25-system-sounds.patch` | b25: переключатель «Системные звуки» снова в «Экран и звук» (`DisplaySoundFragment.java`: Allwinner убрал этот пункт), звуки нажатий выключены по умолчанию (оверлей SettingsProvider `def_sound_effects_enabled`) |
| `patches/17-b25-t95.patch` | b25: заставка по умолчанию = часы Arc Launcher (`config_dreamsDefaultComponent`; Allwinner ставит `com.android.dreams.web`, которого нет в прошивке), передний дисплей `boot` со строчной `o` (`fd655.sh`), комментарии `apps/Android.mk` для Arc 1.2.0, SmartTube 32.68, F-Droid 2.0.2 |
| `patches/17a-arclauncher-1.2.0-t95.patch` | [Arc Launcher](https://github.com/meddouribadis/arclauncher) (тег 1.2.0), с b25 (1.2.0-t95.1): изменения патча 12 + `screensaver.xml` с `settingsActivity` `com.omeda.arc/.MainActivity` (в upstream до сих пор `me.efesser.flauncher`). Сборка как для патча 12 |
| `patches/18-u4-iec1-hdmi-passthrough.patch` | u4-iec1 (тестовый pre-release `t95-h616-u4-iec1`): передача звука по HDMI без декодирования (passthrough). Аудио-HAL `homlet/h618`: формат raw передаётся в элемент управления микшера `audio data format` ядра sunxi_v2 (HAL искал только `hdmi audio format Function`, которого здесь нет); сжатые потоки DIRECT отклоняются, и AudioFlinger переоткрывает их через свою обёртку SPDIF (IEC61937), которую распознаёт `out_write`; исправлены E-AC3, TrueHD (`MAT`) и сброс распознавания IEC61937 после standby. Аудио-политика: профиль `AUDIO_FORMAT_IEC61937` (стерео / 7.1, 32–192 кГц). `vendor.mediasw.sft.rawdata=HDMI_RAW` |
| `patches/19-u4-iec2-audio-getaudioport-null.patch` | u4-iec2 (тестовый pre-release `t95-h616-u4-iec2`): u4-iec1 + исправление падения аудио-HAL. `audio.primary.apollo` объявляет API 7.0, но не задаёт ни `get_audio_port`, ни `get_audio_port_v7`; HIDL-обёртка (`hardware/interfaces/audio/core/all-versions/default/Device.cpp`) вызывала нулевой указатель при каждом подключении устройства (`getAudioPort` из AudioPolicyManager), и аудио-HAL падал (pc=0). Теперь она возвращает `NOT_SUPPORTED`, как в LineageOS (сообщил waploga) |
| `patches/20-u4-iec3-iec61937-direct.patch` | u4-iec3 (тестовый pre-release `t95-h616-u4-iec3`): u4-iec2 + исправления HDMI passthrough, найденные waploga. Allwinner изменил `audio_is_linear_pcm()` (`system/media`, `audio.h`): IEC61937 считается линейным PCM, поэтому `AudioTrack::set()` не выставлял `DIRECT`, и треки IEC61937 попадали в PCM-микшер (`isTrackAllowed_l: invalid format`). Теперь `AudioTrack.cpp` для `AUDIO_FORMAT_IEC61937` выставляет `DIRECT` (и снимает `FAST`); `audio.h` не изменён. `audio_policy_configuration.xml`: `HDMI Out` в `attachedDevices` модуля primary |
| `patches/21-u4-iec3-wpa-supplicant-no-sha256-akm-without-pmf.patch` | u4-iec3: Wi-Fi LG642 (BCM43342) с роутерами, где 802.11w «optional». HIDL `setKeyMgmt()` супликанта добавляет PSK-SHA256 к каждой сети WPA-PSK, и `wpa_supplicant` выбирал его; старая прошивка Broadcom с ним не ассоциируется (`ASSOC-REJECT status_code=1`). Теперь, если драйвер не умеет BIP (PMF невозможен), `wpa_supplicant.c` не выбирает PSK-SHA256 / 802.1X-SHA256, когда предлагается и обычный PSK / 802.1X. Чипы с поддержкой PMF не затронуты. Вместе с ядром 0009 |
| `patches/17b-arclauncher-1.2.2-t95.patch` | [Arc Launcher](https://github.com/meddouribadis/arclauncher) (тег 1.2.2), с u5 (1.2.2-t95.1): те же изменения, что в патче 17a, на 1.2.2 (отключённые приложения скрыты, HOME возвращает наверх, нет слоя размытия, если размытие выключено, исправления фокуса и сетки). С 1.2.2 вариант `play` выбирает файл обоев системным окном выбора (DocumentsUI) и больше не просит разрешения на фото и видео. Сборка как для патча 12 |
| `patches/22-u6-no-aw-zram-flush-at-boot.patch` | u6: нет сброса zram от Allwinner при загрузке (`ActivityManagerService.java`). На приставках меньше 2 ГБ он сразу после загрузки помечал все страницы zram неактивными и записывал их в файл подкачки на eMMC (~200 МБ при каждой загрузке на приставке с 1 ГиБ), и первые запуски приложений после загрузки читали их обратно с флеш-памяти (тест A/B на приставке с 1 ГиБ: первый запуск, медиана 3285 против 2895 мс, пики 7–9 с). На приставках с 2 ГБ (без backing device) поток проверял `backing_dev` каждые 30 с бесконечно. Writeback неактивных страниц из AOSP остаётся. В стоковой прошивке A29 writeback нет вообще |
| `patches/23-u6-uboot-bootdelay1-ctrlc.patch` | u6: U-Boot ждёт 1 с (`bootdelay=1` в `device/softwinner/apollo/common/system/env.cfg`, env, который использует `pack` Android) и останавливается только по Ctrl+C (`AUTOBOOT_KEYED`; в U-Boot 2018.07 `AUTOBOOT_KEYED_CTRLC` не останавливает автозагрузку, поэтому в `common/autoboot.c` добавлена проверка из upstream и защита от переполнения, когда строк остановки нет). Другие символы, например помехи на неподключённой линии RX UART, загрузку не останавливают |
| `patches/24-u5-apps-obtainium-aurora-localsend.patch` | u5: `apps/Android.mk` и `t95_product.mk`: Obtainium 1.7.4, Aurora Store 4.8.4 и LocalSend 1.18.2 (сборки F-Droid, обновляются из F-Droid), SmartTube 32.80 stable (сборка с GitHub: обновляется изнутри приложения), F-Droid 2.0.3, комментарии для Arc 1.2.2-t95.1 |
| `patches/25-u6-nand1-uboot-nand-l85c-40mhz.patch` | u6-nand1: драйвер NAND в U-Boot, SpecTek/Micron L85C (`FxxL85C71KSBAB`, `MT29F128G08CBEBB3W`, ID `2C 84 64 3C A9 04`) на 40 МГц вместо 75 МГц, как в стоке A29 и iconBIT A32 (то же изменение, что в ядре `0011`). Тестовый образ `u6-nand1`, кроме того, ставил `eraseflag = 0x11` (полное стирание NAND при прошивке; с u8c-nand2 см. патч 37). Тестовые образы для NAND также добавляют элемент `TOC0_NAND0000000` (= `toc0.fex`) для OpenixSuit; образы для eMMC остаются с `eraseflag = 1` |
| `patches/17c-arclauncher-1.3.0-t95.patch` | [Arc Launcher](https://github.com/meddouribadis/arclauncher) (тег 1.3.0), с u7b (1.3.0-t95.1): изменения патча 17b на 1.3.0 (тёмный фон теперь и у автора по умолчанию). Сборка как для патча 12 |
| `patches/26-remove-qw-root-daemon.patch` | u7b: убирает `qw` — переименованный демон `su` из SDK Allwinner, работавший от root (`homlet.mk`), и все его правила SELinux. Его использовали только заводские тесты DragonBox/DragonAging |
| `patches/27-u7-ssv-wifi-raw-audio.patch` | u7b: Wi-Fi SV6256P (`wifi.direct.interface` = `p2p0`, как в стоковой прошивке с этим чипом, `online_reset = 0`: без автоматического сброса чипа; нужно подтверждение); политика звука без профилей AC3/E-AC3/DTS, не упакованных в IEC61937 (они уходили в PCM-микшер или в HDMI без упаковки: в Kodi используйте IEC packer). Часть для SDIO (`ctl-spec-caps = <0x408>` для `sdc1`: тайм-аут переключения на 1,8 В) находится в папках плат |
| `patches/28-u7-apps.patch` | u7b: `apps/Android.mk`: Arc Launcher 1.3.0-t95.1, SmartTube 32.99, LocalSend 1.19.1, Aurora Store 4.8.6 (релиз с GitLab; 4.8.4 падал при прокрутке главной страницы) |
| `patches/29-remove-systemmix-root-service.patch` | u8c: удаляет `systemmix` — сервис Allwinner, который работает от root и выполняет запросы (свойства, монтирование, операции с файлами), не проверяя, кто их отправил, — и его правила SELinux |
| `patches/30-cec-volume-fixes-ignore-tv-standby.patch` | u8c: HDMI-CEC: исправления громкости из AOSP (после одного неудачного сообщения приставка больше не прекращает попытки); если *Device auto power off* выключено, приставка игнорирует команду сна от телевизора (по умолчанию без изменений). На телевизоре с CEC ещё не проверено |
| `patches/31-ssv6x5x-cfg-drop-flash-bin-path.patch` | u8c: Wi-Fi SV6256P: из конфигурации драйвера убран `flash_bin_path` (слишком длинный для её парсера, в стоковой прошивке не используется). На этом чипе не проверено |
| `patches/32-u8b-tvsettings-all-files-access.patch` | u8c: TvSettings: страница «Доступ ко всем файлам», которой нет в Android 12 TV. Она нужна файловым менеджерам, например Material Files, чтобы показывать USB-накопители |
| `patches/33-u8b-systemui-bouncer-null-on-sleep.patch` | u8c: падение SystemUI при переходе в сон (`mBouncer` равен null) |
| `patches/34-u8b-settingslib-suggestions-detached-fragment.patch` | u8c: падение настроек при быстром выходе из них |
| `patches/35-u8b-audio-no-clicks-when-system-sounds-off.patch` | u8c: пульт больше не щёлкает, когда системные звуки выключены |
| `patches/36-u8c-wifi-bcm-hal-stale-command.patch` | u8c: HAL Wi-Fi Broadcom (bcmdhd): падение сервиса Wi-Fi при каждом выключении Wi-Fi |
| `patches/37-u8c-nand2-uboot-full-erase-only-on-nand.patch` | u8c-nand2: U-Boot стирает всю память при прошивке, только если это NAND (`0x11`, заводские отметки плохих блоков сохраняются, в том числе вместо `0x12`, который отправляет OpenixSuit в режиме «Full Erase»); для eMMC без изменений. В этой же сборке `model` в device tree платы t95-h616 (U-Boot и ядро) — `sun50iw9 T95 H616`: готовый код Allwinner для NAND останавливается с 0 блоков, если имя не начинается с `sun` (issue #2) |
| `tools/bl31_t95_patch.py` | создаёт `bin/bl31_<плата>.bin` (`bl31_t95-axp806.bin`, `bl31_t95-axp313.bin`; `pack` выбирает его по имени платы) из `bl31.bin`: пропуск «hardware check» только для H618 (0x1F4C). С `--fakeoff` — ещё старый обход выключения из b13–b15 (PSCI SYSTEM_OFF, 0x1CF0..0x1D00), с b16 не нужен |
| `tools/t95_board_dts.py` | генератор `board.dts` t95-axp806 из p2 (результат уже в `configs/t95-axp806`) |
| `tools/t95_sys_config.py` | генератор `sys_config.fex` t95-axp806 из p2 + стокового `sys_config.fex` T95 |
| `tools/gen_app_keys.sh` | генерация своих ключей приложений (platform/media/shared/networkstack/releasekey) |
| `tools/t95_bootsound.py` | громкость звука загрузки в `bootanimation.zip` (b19: `-24` дБ) |
| `tools/t95_wallpaper.py` | создаёт системный фон по умолчанию (тёмный градиент, b20+) в overlay `t95-common` (нужен Pillow) |
| `tools/magisk-boot.sh` | вариант с root: патчит Magisk-ом `boot.img` из signed target files, переподписывает vbmeta своим ключом AVB; затем `pack -v` |
| `tools/check_backdoors.py` | проверяет signed target files после `pack4dist` и завершается с ошибкой, если находит известный бэкдор или компонент заводских тестов, root-сервис не из проверенного списка, setuid-файлы, тестовые ключи или debuggable-сборку |
| `tools/t95_axp313_board_dts.py`, `tools/t95_axp313_sys_config.py` | создают `board.dts` и `sys_config.fex` для `configs/t95-axp313` из p2 (+ стоковый `sys_config.fex` этой платы) |
| `tools/t95_axp313_xr819_dts.sh` | вариант с Wi-Fi XR819 для `configs/t95-axp313` (H61X-T95MAX-AXP313A-V3.0; до b24 также `configs/t95-axp806` для b24-xr819): банк PG на 3,3 В, `sdc1` без UHS, `device_type = "btlpm"` (нужен `wireless_switch.ko`) |

### Порядок сборки

Клонируйте репозиторий рядом с распакованной папкой `H618-Android12-Src`:

```sh
git clone https://github.com/well83/t95-h616-android12.git
cd H618-Android12-Src
cp -a ../t95-h616-android12/longan .                         # папки плат configs/t95-axp806, t95-axp313, t95-h616
cp -a device/softwinner/apollo/apollo-p2 device/softwinner/apollo/apollo-t95
cp    device/softwinner/apollo/apollo_p2.mk device/softwinner/apollo/apollo_t95.mk
bash ../t95-h616-android12/patches/07-kernel-5.4.302/merge-ack-5.4.302.sh longan/kernel/linux-5.4 ~/k302   # ядро 5.4.302
git -C ~/k302/linux-5.4 am $PWD/../t95-h616-android12/patches/07-kernel-5.4.302/{000[4-9],001[012]}-*.patch   # с b25: 0004-0006, с u4: 0007-0008, с u4-iec3: 0009, с u5: 0010, с u6-nand1: 0011, с u8c: 0012
rsync -a --delete --exclude=.git ~/k302/linux-5.4/ longan/kernel/linux-5.4/
for p in 03a 03b 04 05 08 09 10 11 13 14 15 16 16a 17 18 19 20 21 22 23 24 25 26 27 28 29 30 31 32 33 34 35 36 37; do git apply -p1 ../t95-h616-android12/patches/$p-*.patch; done   # 14: только git apply (переименования)
B=device/softwinner/apollo/common/media/bootanimation/bootanimation.zip
python3 ../t95-h616-android12/tools/t95_bootsound.py $B $B.new -24 && mv $B.new $B   # звук загрузки -24 дБ
python3 ../t95-h616-android12/tools/t95_wallpaper.py device/softwinner/apollo/t95-common/overlay/frameworks/base/core/res/res
python3 ../t95-h616-android12/tools/bl31_t95_patch.py longan/device/config/chips/h618/bin/bl31.bin \
        longan/device/config/chips/h618/bin/bl31_t95-axp806.bin
```

APK приложений кладутся в `device/softwinner/apollo/t95-common/apps/<Имя>/`, нативные библиотеки из APK
распаковать в `apps/<Имя>/lib/arm64/` (см. `apps/Android.mk`, там же SHA-256 каждого APK): ArcLauncher
(собранный с патчем 17c с u7b; патч 17b для 1.2.2 в u5/u6; до u4 патч 17a для 1.2.0; до b24 патч 12 для 1.0.10; до b19 FLauncher с патчем 06), MaterialFiles 1.7.5 (F-Droid),
CromiteWebView 153.0.8010.37 (arm64 SystemWebView), SmartTube 32.99 stable (сборка с GitHub), VLC 3.7.2 arm64 (сборка F-Droid), Downloader 2.0.4
(+ `split_config.*`), F-Droid 2.0.3, Obtainium 1.7.4 arm64, LocalSend 1.19.1 arm64 (сборки F-Droid), AuroraStore 4.8.6 (релиз с GitLab).

Комментарии в патчах и инструментах — на русском (проект сначала публиковался на 4PDA).

Ключи: свои `toc_keys` в `vendor/security/toc_keys` (secure boot, vbmeta), свои ключи приложений:

```sh
bash ../t95-h616-android12/tools/gen_app_keys.sh $PWD /надёжное/место
```

Сборка:

```sh
cd longan && ./build.sh autoconfig -o android -i h618 -b t95-axp806 -n default -k linux-5.4 -a arm64 && ./build.sh && cd ..
source build/envsetup.sh && lunch apollo_t95axp806-user && make -j10 && pack4dist -v
# образ: longan/out/h618_android12_t95-axp806_uart0_secure_v0.img
```

> [!NOTE]
> Не пускайте вывод `./build.sh` через пайп (`| grep`, `| head`): сборка зависает.

Вариант с root (после сборки выше): `bash ../t95-h616-android12/tools/magisk-boot.sh Magisk-v30.7.apk && pack -v`.

Плата AXP313A: релизы b25 собраны с ядром 0001-0005 (0006 там ничего не делает: в её device tree нет
`allwinner,auto-power-mode`). Скопируйте прошивки
Wi-Fi/BT этой платы из её стокового `/vendor/etc/firmware` (`fw_bcm43342_ag*.bin`, `nvram_ap6334.txt`,
`bcm43342a1.hcd`; не включены, лицензия Broadcom) в `hardware/aw/wireless/partner/ampak/firmware/ap6334/`,
создайте `bin/bl31_t95-axp313.bin` через `tools/bl31_t95_patch.py` (как для t95-axp806), затем собирайте с
`-b t95-axp313` и `lunch apollo_t95axp313-user`. Образ: `longan/out/h618_android12_t95-axp313_uart0_secure_v0.img`.
Для H61X-T95MAX-AXP313A-V3.0 (XR819) перед этой сборкой запустите `tools/t95_axp313_xr819_dts.sh` для `configs/t95-axp313`
(сохраните копию двух `board.dts` и верните их после сборки).
С b25 сборка t95-axp806 покрывает и H616-T95MAX-V4.0 с XR819 (скрипт не нужен).

Единый образ: ядро с 0001-0006 (с u4: 0001-0008, с u4-iec3: 0001-0009, с u5: 0001-0010, с u6-nand1: 0001-0011, с u8c: 0001-0012), прошивки Wi-Fi/BT платы AXP313A как выше, `bin/bl31_t95-h616.bin` (тот же
инструмент), затем собирайте с `-b t95-h616` и `lunch apollo_t95h616-user`. Образ: `longan/out/h618_android12_t95-h616_uart0_secure_v0.img`.
Проверка по логу UART при загрузке: `sunxi overlay merged ok` и `kernel fdt: sunxi overlay merged ok` на платах с AXP806,
`not need merged sunxi overlay` на платах с AXP313A.

### Ядро

В релизной сборке (с b18) ядро **5.4.302**. Ядро Allwinner из H618-Android12-Src (5.4.125) = Android
Common Kernel (ACK) android12-5.4 + BSP Allwinner, поэтому обновление делается через `git merge` с веткой
ACK, а не патчами (`patches/07-kernel-5.4.302/`):

- `merge-ack-5.4.302.sh` скачивает ACK (~3–4 ГБ, история с 05.2021), создаёт ветку `aw-base` (коммит
  ACK 73e6d86c3, ближайший к ядру AW, + исходники ядра AW), делает merge android12-5.4.302_r00 (250657e3e),
  разрешает 11 конфликтов (`resolved/` — файлы после разрешения) и применяет:
  - 0001: `sun50i-cpufreq-nvmem.c` = версия AW целиком (после merge не собирается);
  - 0002: `drivers/mmc/core` = версия AW;
  - 0003: **исправление зависания после сна** (см. ниже);
  - только плата AXP313A: 0004 (имя прошивки BCM43342) и 0005 (параметр `bcmdhd` `oob_wake`, по умолчанию 0:
    прерывание host-wake Wi-Fi по уровню срабатывало сразу при входе в s2idle и на минуты занимало CPU0).
  - с b25 (t95-axp806, t95-h616): 0006 (`pinctrl-sunxi`): банки, перечисленные в свойстве `allwinner,auto-power-mode`
    узла `pio` и без настоящего питания `vcc-pX`, получают режим напряжения по напряжению, которое определяет процессор
    (`PIO_POW_VAL`). Банк PG (SDIO Wi-Fi) — 1,8 В с UWE5622/LG642 и 3,3 В с XR819, поэтому один образ работает с обоими.
  - с u4 (t95-h616): 0007 (`drivers/char/mem.c`): в BSP была закомментирована проверка `CAP_SYS_RAWIO` для
    `/dev/mem` и `/dev/port`; 0008: драйвер `ssv6x5x` для SDIO Wi-Fi iComm SV6256P (SSV6006C) (`CONFIG_SSV6X5X=m`),
    на основе cdhigh/armbian_sv6256p (ядро 6.x), перенесён на 5.4, с кодом Allwinner для питания/rescan. Android-часть
    (libhwinfo, `libwifi-hal-ssv`, прошивка и `ssv6x5x-wifi.cfg`) уже была в BSP.
- Исходники ядра AW должны быть чистыми (только что распакованными, ни разу не собранными). Патч 09 накладывать
  **после** копирования исходников в `longan/kernel/linux-5.4`. При смене версии ядра сначала удалить
  `longan/out/kernel/{build,staging}`, иначе clang падает на старом конфиге.

**Зависание после сна (0003).** С 5.4.302 приставка выходила из сна и через несколько секунд намертво зависала
(все CPU, прерывания выключены, в случайном месте). Бисекция по истории ACK: 5.4.288 — хорошо, 5.4.290 —
плохо. В 5.4.290 пришёл upstream 2f8dea1692ee «hrtimers: Handle CPU state correctly on hotplug»: сброс
состояния hrtimer каждого CPU перенесён в callback шага hotplug `CPUHP_AP_HRTIMERS_DYING`. Но в ACK
android12-5.4 коммит, который добавляет этот шаг (5c0930ccaad5), откатили (ради ABI), и callback никогда
не вызывается: после сна вторичные CPU возвращаются со старым состоянием таймеров, и система зависает.
0003 возвращает сброс в `hrtimers_prepare_cpu()`. Это ошибка ACK: она касается любого устройства на
android12-5.4 с ядром ≥ 5.4.290, которое засыпает с отключением CPU.

Под T95 ядро адаптируется конфигурацией платы в longan (`longan/device/config/chips/h618/configs/t95-axp806`):

- `linux-5.4/board.dts` (генератор `tools/t95_board_dts.py`): AXP806 вместо AXP1530, eMMC DDR52,
  gmac1/AC200 (twi3, PA10/11), LED PH6/7, VBUS PH8, USB0 host, ИК fe02/0x40, OPP, card detect SD PI16.
  С b25 (добавлено вручную): банк PG без `vcc-pg-supply`, с `allwinner,auto-power-mode = <0x40>` (ядро 0006),
  и `device_type = "btlpm"` в `&btlpm` (нужен `wireless_switch.ko` для XR819).
  Скомпилированный dtb сверен со стоковым `sunxi_t95.dtb` приставки.
- `sys_config.fex` (`tools/t95_sys_config.py`): DRAM/twi/gpio_bias из стока, питание AXP806.
- `uboot-board.dts`: boot_clock 1008, AXP806, `sdc_io_1v8=0`. `pack` **не** сливает `sys_config` в DT
  U-Boot, поэтому значения для U-Boot надо писать прямо в `uboot-board.dts`.
- BL31: `bl31.bin` из SDK на H616 не стартует (проверка «только H618») → `tools/bl31_t95_patch.py`
  (только «hardware check»; `--fakeoff` — старый обход выключения, см. ниже).

Чтобы собрать с исходным ядром 5.4.125 (как в b16), пропустите две строки про ядро в разделе [Порядок сборки](#порядок-сборки).

### Выключение

Схема Allwinner «fake poweroff»:

1. Ядро (`CONFIG_SUNXI_FAKE_POWEROFF`) пишет 0xe в RTC GPR[2].
2. BL31 SYSTEM_OFF меняет его на 2 и делает сброс.
3. U-Boot (`CONFIG_ATF_BOX_STANDBY`) вызывает SMC 0x8000ff14.
4. BL31 читает GPR[2]==2 и `/box_start_os0` из DT → standby с пробуждением по ИК.

До b15 на T95 это **не работало**: каждый сброс обнулял весь домен RTC (все GPR, время, ALARM0_DAY),
флаг терялся, и приставка просто перезагружалась. Со стоковой прошивкой та же приставка сохраняет GPR при сбросе —
значит, дело не в железе.

**Причина (найдена 11.10.2026):** бит 4 регистра AXP806 **0x32 (OFF_CTL)**. Его при каждой загрузке
включает sboot, собранный из SDK (код PMIC — в бинарной `spl-pub/board/h616/libsun50iw9p1_sboot.a`);
сток оставляет 0 (OFF_CTL = 0x26). С включённым битом 4 сброс SoC обнуляет домен RTC. PMIC хранит значение,
пока не отключить блок питания, поэтому после нашей прошивки GPR терялись даже со стоковой цепочкой
загрузки. Проверено бисекцией на приставке из U-Boot (`sunxi_axp pmu write 0x32 …`, `mw 0x0700010c …`,
`reset`): 0x26 и 0x24 — GPR сохраняются, 0x36 и 0x34 — обнуляются. Ядро, BL31, U-Boot и способ сброса
исключены поочерёдной заменой на стоковые sboot/BL31/U-Boot.

**Исправление (b16, `patches/09`):** U-Boot сбрасывает бит 4 сразу после определения AXP806 (до любого
возможного сброса), драйвер ядра сбрасывает его ещё раз. Штатная схема Allwinner выше работает без
изменений, время и флаги перезагрузки переживают перезагрузку.

**Старый обход (b13–b15):** `tools/bl31_t95_patch.py --fakeoff` патчит PSCI SYSTEM_OFF: при GPR[2]==0xe
BL31 сразу вызывает box standby (функция 0x1B2C с сохранённым DT) без сброса. Работает, но это патч
закрытого бинарника и больше не нужен.

Отдельного SCP нет и в стоке: standby целиком внутри BL31 (код в SRAM A2 0x20000).

## Другие ревизии платы

T95 бывают с другим PMIC (например AXP313A/AXP1530), памятью и Wi-Fi. У платы AXP313A теперь есть своя папка
`configs/t95-axp313`, а `configs/t95-h616` проверяет один образ для обоих PMIC (см. [Проверено на](#проверено-на)). Ревизия описывается своей папкой платы,
как у Orange Pi и Radxa: `longan/device/config/chips/h618/configs/<плата>/` с `sys_config.fex` (DRAM, напряжения PMIC, GPIO),
`linux-5.4/board.dts` (DT ядра) и `uboot-board.dts`, плюс небольшой продукт Android (`apollo_t95<имя>.mk` и папка
устройства, как `apollo-t95axp806`; всё остальное общее в `t95-common`). Папка Zero 3 `p2` уже
описывает AXP1530/AXP313A — хорошая отправная точка для таких приставок.

Чтобы добавить ревизию, присылайте pull request с новой папкой `longan/device/config/chips/h618/configs/t95-<имя>/` и, если можно, стоковым
`sys_config.fex`/DTB этой приставки, фото платы и логом UART первой загрузки. Сам я могу проверить только плату
с AXP806, поэтому новая папка принимается после того, как автор подтвердит, что сборка загружается.

## Безопасность и ключи

Ключи подписи я **не публикую и никому не передаю** — это гарантия, что никто другой не сможет выпустить
«обновление» для ваших приставок. Если собираете свой образ — генерируйте свои ключи.

## Лицензии

- Папки плат `longan/device/config/chips/h618/configs/t95-axp806/`, `t95-axp313/` и `t95-h616/` сделаны из конфигурации BSP Orange Pi /
  Allwinner (`configs/p2`) и остаются под лицензией этих файлов.
- Патчи к AOSP, BSP Allwinner и device tree — под лицензией изменяемых файлов (в основном Apache-2.0;
  ядро и файлы в `patches/07-kernel-5.4.302/resolved/` — GPL-2.0).
- `patches/06-flauncher-v2025.07.001-t95.patch` — изменение FLauncher, `patches/12-arclauncher-1.0.10-t95.patch`,
  `patches/17a-arclauncher-1.2.0-t95.patch`, `patches/17b-arclauncher-1.2.2-t95.patch` и `patches/17c-arclauncher-1.3.0-t95.patch` — изменения Arc Launcher, все GPL-3.0.
- Инструменты в `tools/` и документация — Apache-2.0 (см. [LICENSE](LICENSE)).
- Предустановленные приложения не изменены (кроме FLauncher / Arc Launcher), лицензии и подписи — авторов.

## Благодарности

Orange Pi (исходники H618 Android 12), Allwinner BSP, osrosal (FLauncher), meddouribadis (Arc Launcher), авторы SmartTube, VLC,
F-Droid, Material Files, Cromite.
