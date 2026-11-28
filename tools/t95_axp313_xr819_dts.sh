#!/bin/bash
# Вариант с Wi-Fi XR819 для папки платы configs/t95-axp313 (H61X-T95MAX-AXP313A-V3). Меняет board.dts и linux-5.4/board.dts.
# (До b24 также для configs/t95-axp806 = b24-xr819; с b25 в t95-axp806 уже есть allwinner,auto-power-mode и device_type
# "btlpm": один образ для UWE5622 и XR819, скрипт для неё не нужен.)
# - банк PG (SDIO Wi-Fi) на 3,3 В, как в стоковой X29 (без sdio-used-1v8): vcc-pg-supply = reg_pio3_3
# - sdc1 без режимов UHS (XR819 = SDIO 2.0)
# - в &btlpm добавлен device_type = "btlpm": wireless_switch.ko ищет узел через of_find_node_by_type(), без него
#   инициализация падает и xr819.ko не загружается (Unknown symbol wlan_reg_enable / wlan_set_reset_pin)
# Только для сборок с XR819: wireless_switch.ko есть в modules.load всех плат, на других платах он выключил бы Wi-Fi.
# использование: t95_axp313_xr819_dts.sh <longan>/device/config/chips/h618/configs/t95-axp313
#                (сохраните оба board.dts до сборки и верните их после)
set -euo pipefail
C=${1:?папка configs/t95-axp313}
# board.dts может быть ссылкой на linux-5.4/board.dts: каждый файл меняется один раз
for f in $(realpath $C/board.dts $C/linux-5.4/board.dts | sort -u); do
  sed -i 's|vcc-pg-supply = <&reg_pio1_8>;|vcc-pg-supply = <\&reg_pio3_3>;|' $f
  sed -i '/^&sdc1 {/,/^};/{/sd-uhs-/d}' $f
  # повторный запуск не добавляет строку второй раз
  sed -n '/^&btlpm {/,/^};/p' $f | grep -q 'device_type = "btlpm";' ||
    sed -i '/^&btlpm {/a\	device_type = "btlpm";' $f
  grep -q 'vcc-pg-supply = <&reg_pio3_3>;' $f
  # «! cmd» не останавливает скрипт при set -e: явная проверка
  if sed -n '/^&sdc1 {/,/^};/p' $f | grep -q sd-uhs; then echo "ОШИБКА $f: в sdc1 остались режимы UHS" >&2; exit 1; fi
  [ "$(sed -n '/^&btlpm {/,/^};/p' $f | grep -c 'device_type = "btlpm";')" = 1 ]
  sed -n '/^&sdc0 {/,/^};/p' $f | grep -q sd-uhs-sdr104
  sed -n '/^&btlpm {/,/^};/p' $f | grep -q 'device_type = "btlpm";'
done
echo "OK $C: PG 3,3 В, sdc1 без UHS, device_type btlpm"
