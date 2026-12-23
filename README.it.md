[English](README.md) · [Русский](README.ru.md) · **Italiano**

# Android 12 pulito per il T95 (Allwinner H616)

Android 12 (TV) per il TV box T95 H616, compilato dai sorgenti ufficiali
Orange Pi Zero 3 (`H618-Android12-Src`, BSP Allwinner) e portato sul T95. Dalla b18 il kernel è aggiornato
da 5.4.125 a **5.4.302**.
Niente app inutili, niente malware, con le patch di sicurezza AOSP.

Questo repository contiene **le patch e gli strumenti** per ricompilare il firmware dai sorgenti.
L'immagine pronta da flashare è nelle [Releases](../../releases).

## Perché

Il firmware originale del T95 è infetto: il software preinstallato installa app da solo e si collega a
server remoti. Invece di ripulirlo, ho ricompilato Android 12 da zero partendo da sorgenti
pubblici.

## Cosa contiene

- Android 12 (TV), 64 bit, build **user / release-keys**
- SELinux **enforcing** (il firmware originale e l'SDK Allwinner usano permissive)
- Patch di sicurezza AOSP **android-security-12.0.0_r34 → r69** (gennaio 2025) su 27 progetti (Bluetooth,
  frameworks/av, frameworks/base, webp, freetype, libxml2, skia, …). Livello patch **2025-01-01**: vale
  per il framework. Dalla b18 il kernel è **5.4.302** (correzioni LTS fino a dicembre 2025, l'ultima 5.4);
  i binari chiusi di Allwinner (GPU, video, Wi-Fi) non si possono aggiornare.
- Tutte le app di sistema e il secure boot (toc0/toc1/vbmeta) sono firmati con **le mie chiavi**, non con
  le chiavi pubbliche dell'SDK Allwinner che chiunque può usare
- Launcher **Arc Launcher** 1.3.0 (dalla u7b; 1.2.0 nella b25; 1.0.10 dalla b21 alla b24; fork GPL di LTvLauncher/FLauncher), ricompilato senza
  auto-aggiornamento e con sfondo scuro di default: 0% di CPU a riposo e il focus del telecomando non si perde se un
  mouse Bluetooth si collega durante l'avvio. Dalla b23 la home si apre con *All Apps* già visibile (niente barra
  Preferiti di default, che spingeva le app sotto il bordo dello schermo) e il riquadro del focus si vede sempre (con
  alcuni mouse collegati, per esempio un Logitech M590, spariva e il telecomando sembrava non funzionare). La 1.2.0 aggiunge Watch Next e gli sfondi Unsplash/Reddit. Fino alla b19 il launcher era **FLauncher** (fork osrosal 2025.07.001)
  con l'animazione di evidenziazione delle schede spenta (se accesa ridisegna a 60 fps e tiene un core al ~95%).
  Arc per ora è solo in inglese.
- App: **F-Droid**, **SmartTube**, **VLC**, **Material Files**, **Downloader** (AFTVnews) e
  **Cromite 153** come WebView (al posto del vecchio WebView AOSP 91). Nella u7b anche **Aurora Store**, **Obtainium** e
  **LocalSend**
- Dalla b19: il selettore di file/cartelle di sistema (**DocumentsUI**), che serve alle app di backup come Alpha
  Backup e per aggiungere una scheda SD in Material Files; le app leggono la temperatura della CPU; la musica
  di avvio è 24 dB più bassa
- Dalla b21: animazioni di finestre/transizioni a 0,5x di default (a 1x Mali/HWC mostra fotogrammi spezzati
  all'apertura/chiusura delle app), sfondo di sistema scuro neutro al posto del logo Orange Pi, **VLC da F-Droid**
  (ora si aggiorna da F-Droid), privacy Bluetooth LE solo sui controller che la supportano (sui chip BT 4.0 mouse e
  telecomandi BLE si ricollegano da soli dopo il riavvio)
- Dalla b23: **le app installate dall'utente possono partire all'avvio** (overlay della temperatura, widget meteo,
  opzioni "avvia all'accensione"). Il gestore delle app in background di Allwinner (Awbms, `awbms_config`) bloccava
  `BOOT_COMPLETED` e i servizi in background di tutte le app fuori dalla sua whitelist. La build ora è divisa per
  scheda: il nome dell'immagine, il prodotto Android e il nome del dispositivo dicono per quale scheda sono (vedi
  [Come flashare](#come-flashare))
- Dalla b25: una sola immagine per entrambe le varianti Wi-Fi della H616-T95MAX-V4.0 (UWE5622 e XR819): il kernel
  imposta la modalità di tensione del banco di pin PG (Wi-Fi) dalla tensione rilevata dal SoC (kernel `0006`).
  L'interruttore *Suoni di sistema* è tornato in *Impostazioni → Preferenze dispositivo → Display e audio* (Allwinner
  l'aveva tolto) e i suoni dei clic sono spenti di default. Il salvaschermo predefinito è l'orologio di Arc Launcher
  (prima era un salvaschermo che nel firmware non c'è). Il display frontale mostra `boot` invece di `bOOt`
- Telecomando IR (accende anche il box dalla sospensione), display frontale FD655 (orologio e icone
  LAN/Wi-Fi/USB), nome dispositivo `T95_h616`
- **Spegnimento dal telecomando**: la pressione lunga di power apre il menu *Spegni / Riavvia*, che si
  naviga con le frecce del telecomando. *Spegni* spegne HDMI e display e mette il box in attesa; si riaccende
  col tasto power del telecomando. Con il codice Allwinner originale il T95 si riavviava invece di
  spegnersi; le b13–b15 lo aggiravano nel BL31, la b16 corregge la causa vera (vedi [Spegnimento](#spegnimento)).
- L'RTC conserva l'ora e i flag di riavvio quando si riavvia (prima della b16 ogni reset li azzerava).

Niente servizi Google (GApps). Le app si installano da F-Droid, Aurora Store (preinstallato nella u7b)
o Downloader.

### Cosa è stato tolto

- Falle Allwinner: **adb root in rete senza autorizzazione** (porta 5555 aperta a tutta la rete locale),
  `runin.sh` (eseguiva come root comandi da un file su `/sdcard`), `preinstall` / `preloaddata`
  (installazione silenziosa di APK all'avvio), `appsdisable`, `fix_traceing` e `platform_app` con
  `mlstrustedsubject`
- Dalla u7b: **`qw`**, un demone `su` rinominato dell'SDK Allwinner che gira come root. Mi era sfuggito: **tutte le immagini
  prima della u7b lo contengono**. La policy SELinux lo rende raggiungibile solo dalle app di sistema e platform (letto dalla
  policy, non provato), quindi le app normali dovrebbero essere bloccate, ma una falla in un'app di sistema potrebbe portare al
  root. Segnalato nella [issue #5](../../issues/5). Ora `tools/check_backdoors.py` ferma la mia build se un componente noto di
  questo tipo ricompare
- 26 app: test di fabbrica e demo Allwinner (Test_AD, che cambia logo e animazione di avvio; DragonBox,
  DragonAgingTV, DragonAtt, AwlogSettings, TvdFileManager, VideoPlayer, Update) e app inutili su una TV
  (EasterEgg, Traceur, LiveTv, DeskClock, PhotoTable, WebScreensaver, Contacts, Calendar, Camera2, Music,
  SoundRecorder, ExactCalculator, QuickSearchBox, SimAppDialog, WAPPushManager, NfcNci, SecureElement)

## Hardware provato

T95, scheda **H616-T95MAX-V4.0**, Allwinner H616, 4 GB RAM (8 × Samsung K4B4G0446B), PMIC **AXP806** (sulla mia
scheda il chip è marcato **AXP305**: stesso ID 0x60 e stessi registri, gestito come AXP806), Wi-Fi/BT **UWE5622**
(modulo marcato **AW859A**), controller display FD6551,
Ethernet AC200 (100 Mbit).

**Funziona:** avvio, HDMI 1080p, Ethernet, Wi-Fi 2,4/5 GHz, Bluetooth (cassa A2DP), decodifica video
hardware (SmartTube VP9, VLC H.264 4K), GPU Mali-G31, telecomando IR, sospensione/risveglio e
spegnimento/accensione dal telecomando, display FD655, entrambe le USB.
**Non provato:** audio via HDMI, CEC.

Una seconda scheda, **H616-T95MAX-AXP313A-V2.0** (PMIC **AXP313A**, Wi-Fi/BT **BCM43342**, 2 GB), ha la sua
cartella `configs/t95-axp313`, il suo prodotto `apollo_t95axp313` e la sua **release** (`axp313-b25-final`, prima `axp313-final` e le pre-release di prova `axp313-*`),
provata da un utente 4PDA sulla versione **eMMC**. Dalla axp313-test11 anche lì sospensione e risveglio funzionano:
l'interrupt di risveglio del Wi-Fi (host-wake) bloccava la sospensione leggera s2idle, ora non sveglia più il
sistema (kernel `0005`). Per la versione **NAND** di quella scheda vedi sotto.

**NAND raw** (SpecTek/Micron L85C, sigla "PFC52 -10AL"): build di prova [`t95-h616-u8c-nand2`](https://github.com/well83/t95-h616-android12/releases/tag/t95-h616-u8c-nand2).
Sulla **H616-T95MAX-V4.0** (AXP305) di un utente si flasha, si avvia e funziona: Wi-Fi, Ethernet, Bluetooth, telecomando, riavvio e
spegnimento/accensione ([issue #2](../../issues/2)). **Sulle schede AXP313A-V2.0 con questa NAND, 2 box su 2 non la avviano**: si flasha fino in fondo,
poi il box non dà segni di vita. Uno dei due ha la chiave del produttore bruciata; sull'altro la stessa causa è probabile ma non confermata ([issue #4](../../issues/4)).
**Controlla `sunxi_rotpk` prima di flashare** ([come](#come-flashare)). L'uso prolungato non è provato.

Una terza scheda, **H61X-T95MAX-AXP313A-V3.0** (PMIC **AXP313A**, Wi-Fi **XR819**, solo 2,4 GHz, niente Bluetooth, eMMC), usa la
stessa cartella e lo stesso prodotto della scheda AXP313A con tre modifiche al device tree (`tools/t95_axp313_xr819_dts.sh`):
banco PG dell'SDIO Wi-Fi a 3,3 V come nel firmware stock X29, `sdc1` senza modalità UHS, `device_type = "btlpm"` per
`wireless_switch.ko`. La sua **release** è `axp313-xr819-b25-final` (prima `axp313-xr819-final` e le pre-release di prova
`axp313-xr819-test*`), provata da un utente 4PDA (Wi-Fi e LAN). Dalla b25 la cartella della scheda AXP313A tiene l'eMMC a
3,3 V nel bootloader (`sdc_io_1v8 = 0`, niente HS200/HS400 durante il flash), come il firmware stock iconBIT A32: sul box di
quell'utente `axp313-xr819-final` si fermava al 7% del flash ("fed_nand"); la build di prova `axp313-xr819-io33` con questa
modifica si è flashata. In Android l'eMMC funziona come prima.

Alcune schede **H616-T95MAX-V4.0** (PMIC AXP806/AXP305) hanno il chip **XR819** al posto del modulo UWE5622 (solo 2,4 GHz,
niente Bluetooth). Dalla b25 la stessa immagine `b25-final` copre anche loro: in `configs/t95-axp806` ora non c'è più una
tensione fissa per il banco PG (`allwinner,auto-power-mode` con il kernel `0006`) e c'è `device_type = "btlpm"`. Prima le
tre modifiche per XR819 erano nella pre-release di prova `b24-xr819`. Non ancora confermato da un utente con XR819.

**Immagine unica (release `t95-h616-u8c`; pre-release di prova da `t95-h616-u3` a `u6-cmd11`).** Cartella scheda `configs/t95-h616`, prodotto `apollo_t95h616`:
una sola immagine per la H616-T95MAX-V4.0 e le schede AXP313A con eMMC, come fa il firmware stock iconBIT A32. Il device
tree del kernel è quello dell'AXP313A (AXP1530); se U-Boot trova un AXP806 applica l'overlay `dtbo/p1.dts` al proprio device
tree e, con la patch 16, anche a quello del kernel. U-Boot prende le tensioni del flash dal nodo `axp806_power_sply` /
`axp1530_power_sply` del PMIC che trova. Android legge il risultato in `ro.boot.t95_pmic` e usa la sospensione leggera
(s2idle) solo con AXP1530. Funziona sulla mia V4.0 (u7b), sulla mia T95MAX-AXP313A-V3.0 con LG642 (u8c) e sulla H616-T95MAX-AXP313A-V2.0 di un utente (u3). Con la u3 una
H61X-T95MAX-AXP313A-V3.0 con XR819 non si flashava: si fermava al 7%, e dopo quel tentativo fallito il box accettava solo il
firmware stock iconBIT, poi di nuovo la nostra immagine per la sua scheda. La causa non è nota, quindi le immagini b25 separate
per scheda restano disponibili per quel caso, ma contengono ancora `qw` (vedi [Cosa è stato tolto](#cosa-è-stato-tolto)).

**Wi-Fi SV6256P** (iComm/SSV, ID SDIO `3030:3030`, presente su alcune schede AXP313A): driver e correzioni sono nella u8c, ma il
funzionamento è **ancora da confermare**. Sulla scheda di un utente la `u6-cmd11` ha rilevato il chip, poi il Wi-Fi si spegneva da
solo dopo un attimo; la u7b e la u8c hanno altre due modifiche ciascuna, non ancora provate su quel chip.

Guarda la scritta stampata sulla scheda: **H616-T95MAX-V4.0** (questo box, PMIC AXP806 o AXP305) con eMMC = file `T95-AXP806-…` (NAND: solo build di prova `t95-h616-u8c-nand2`),
**H616-T95MAX-AXP313A-V2.0** con eMMC = file `T95-AXP313-eMMC-…` (NAND: solo build di prova `t95-h616-u8c-nand2`),
**H61X-T95MAX-AXP313A-V3.0** (Wi-Fi XR819) = file `T95-AXP313-eMMC-a12-b25-xr819-final-…`,
**H616-T95MAX-V4.0** con Wi-Fi XR819 al posto di UWE5622 = gli stessi file `T95-AXP806-…` (dalla b25).
L'immagine unica `T95-H616-…` (release `t95-h616-u8c`) è per tutte queste, NAND esclusa.
Nella build le due schede si chiamano **T95-AXP806** e **T95-AXP313** (`-eMMC` / `-NAND`). Non flashare mai
un'immagine fatta per una scheda sull'altra: il nome del file dice per quale scheda è (`T95-AXP806-…`,
`T95-AXP313-eMMC-…`; b23 e build di prova: `update.T95-…`; fino alla b22: `t95axp806` / `t95axp313`).

> [!WARNING]
> I T95 escono con RAM, PMIC e chip Wi-Fi diversi. Su un'altra revisione della scheda questo firmware
> potrebbe non avviarsi. Vedi [Tornare indietro](#tornare-al-firmware-originale-o-a-un-altro).

## Come flashare

> [!IMPORTANT]
> **Controlla prima il fuse della chiave (`sunxi_rotpk`).** Su alcuni box la chiave del produttore è bruciata negli eFuse del SoC.
> Un box così avvia solo firmware firmati con quella chiave: le mie immagini si flashano fino in fondo, ma poi il box non dà
> segni di vita. La chiave non si può togliere. Sul firmware che hai ora, esegui come root (per esempio `su` in Termux):
>
> ```
> cat /sys/class/sunxi_info/sys_info
> ```
>
> - `sunxi_rotpk : 0`: nessuna chiave bruciata, puoi continuare.
> - `sunxi_rotpk : 1`: **non flashare le mie immagini**, resta sul firmware che funziona.
>
> `sunxi_secure : secure` da solo non è un problema. Senza root: se sul tuo box si avviano sia lo stock A27/A29 sia iconBIT A32,
> la chiave non è bruciata, perché sono firmati con chiavi diverse.

1. **Salva il firmware attuale**, se ce l'hai, oppure trova quello originale della tua revisione.
2. Servono un cavo USB A-A (maschio-maschio) e PhoenixSuit (Windows) o OpenixSuit (Linux).
3. Scarica dalle [Releases](../../releases) l'immagine unica `T95-H616-a12-u8c-user.img.xz` (release `t95-h616-u8c`, tutte le
   schede qui sopra con eMMC). Se non si flasha, le vecchie immagini per scheda sono: `T95-AXP806-a12-b25-final-user.img.xz`
   (H616-T95MAX-V4.0 con UWE5622 o XR819, release `b25-final`) o `T95-AXP313-eMMC-a12-b25-final-user.img.xz`
   (H616-T95MAX-AXP313A-V2.0 con eMMC, release `axp313-b25-final`) o `T95-AXP313-eMMC-a12-b25-xr819-final-user.img.xz`
   (H61X-T95MAX-AXP313A-V3.0, release `axp313-xr819-b25-final`), oppure il file `-magisk-`
   della stessa release con root, e decomprimilo (7-Zip su Windows, `xz -d` su Linux),
   poi seleziona il `.img` e scegli il flash completo (Full Erase).
4. A box spento tieni premuto il tasto reset (dentro il jack AV), collega l'USB al PC e rilascia il tasto
   dopo 3–5 s: il flash parte.
5. Il primo avvio richiede circa 1–2 minuti.

Senza cavo si può usare una microSD preparata con PhoenixCard (modalità *Product*).
**Il flash cancella tutti i dati del box.** Il file `.img` è sempre un'immagine di flash completo, non un aggiornamento che conserva i dati.

Dalla b23 il nome del prodotto e del dispositivo Android contiene la scheda (`apollo_t95axp806` / `apollo_t95axp313`,
immagine unica di prova: `apollo_t95h616`; prima `apollo_t95` per entrambe), quindi un pacchetto OTA di una scheda viene rifiutato sull'altra. Se arrivi dalla
b22 o precedenti, flasha una volta l'immagine completa.

### Tornare al firmware originale o a un altro

Questo firmware **non scrive chiavi negli eFuse** (niente rotpk: il bootloader stampa
`don't have rotpk, skip check`), quindi il box non resta legato alle mie chiavi. Puoi flashare in qualsiasi
momento il firmware originale o un altro firmware T95 in formato secure (toc0/toc1) nello stesso modo.
La modalità FEL (tasto reset + USB) sta nella ROM del SoC e non si può cancellare, quindi il box si può
sempre recuperare. Se il tuo box ha già la chiave del produttore bruciata (`sunxi_rotpk : 1`), si avvia solo un
firmware firmato con quella chiave.

> [!IMPORTANT]
> **Secure bit.** L'immagine è in formato secure: durante il flash il bootloader stampa
> `burn sboot ok, set secure bit`. Sul mio box, come sulla maggior parte dei T95 H616 col firmware
> originale, il SoC era già in modalità secure di fabbrica, quindi non cambia nulla. Se però il tuo box è
> stato venduto con un firmware **non secure**, il flash attiva la modalità secure **per sempre**: da quel
> momento il box avvia solo firmware secure (toc0/toc1), firmati con qualsiasi chiave se `sunxi_rotpk` è 0 ([vedi sopra](#come-flashare)). Per verificarlo
> prima del flash: il firmware originale è secure se la sua immagine contiene `toc0.fex`/`toc1.fex` (e non
> solo boot0/u-boot), oppure guarda il log UART.

## Note d'uso

- **adb solo in rete**. Vai in *Impostazioni → Preferenze dispositivo → Info*, premi 7 volte *Build*, poi
  apri *Opzioni sviluppatore* e attiva *Debug USB*. `adbd` ascolta allora sulla porta 5555:
  `adb connect <ip-del-box>:5555`, poi conferma il computer sullo schermo col telecomando. adb è spento
  di default. Via cavo USB adb non funziona perché la porta USB0 del T95 è solo host (manca il pin ID);
  il cavo A-A serve solo per il flash.
- La pressione breve di power mette il box in sospensione, quella lunga apre il menu di spegnimento.
  *Spegni* è uno standby profondo (U-Boot + BL31), non un distacco completo dell'alimentazione: l'alimentatore
  resta sotto tensione e il box si riaccende dal telecomando. Per togliere del tutto la corrente, stacca
  l'alimentatore.
- Al primo avvio il Bluetooth può partire con ~5 s di ritardo; si riprende da solo.
- Downloader (AFTVnews) è un'app gratuita a codice chiuso con pubblicità (AdMob/Meta). Se non la vuoi,
  disinstalla gli aggiornamenti o disattivala.
- Arc Launcher è ricompilato e firmato con la mia chiave, quindi gli aggiornamenti del suo autore non si
  installano sopra. Si aggiorna insieme al firmware.
- Nella b21 VLC è passato dall'APK VideoLAN alla build F-Droid (firma diversa): se avevi aggiornato VLC sulla b20 o
  prima, l'aggiornamento in `/data` sparisce dopo il flash della b21.
- Aurora Store 4.8.6 (u7b) ha la firma del suo sviluppatore, non quella di F-Droid, quindi il repository principale di F-Droid
  non lo aggiorna. Per aggiornarlo aggiungi `https://gitlab.com/AuroraOSS/AuroraStore` a Obtainium (file
  `AuroraStore-<versione>.apk`, non `-hw` né `-preload`) oppure il repository IzzyOnDroid a F-Droid.
- I video VP9 in 4K funzionano fino a 30 fps: il decoder Allwinner rifiuta il 4K a 60 fps. Se SmartTube resta in caricamento su
  un video così, limita il formato video a 1080p 60 fps nelle sue impostazioni.
- È una build user: niente accesso root per l'utente e niente shell sulla UART (le immagini prima della u7b contengono il demone
  root `qw`, vedi [Cosa è stato tolto](#cosa-è-stato-tolto)). Dalla b19 c'è anche una variante **Magisk**
  (`-magisk`): la stessa build con il `boot.img` patchato da Magisk; per gestire il root installa l'app Magisk
  dalla sua pagina GitHub.

## Compilare dai sorgenti

### Base

I sorgenti ufficiali Orange Pi Zero 3 **H618-Android12-Src** (Google Drive di Orange Pi, 13/07/2023,
archivio `H618-Android12-Src.tar.gz{aa..ar}`; l'md5 della cartella Orange Pi coincide).
Nei sorgenti la scheda Zero 3 si chiama **p2** (prodotto `apollo_p2`). Il repository aggiunge le configurazioni di scheda
**t95-axp806** e **t95-axp313** (cartelle longan che descrivono l'hardware: device tree, DRAM, PMIC; basate su p2) e i prodotti **apollo_t95axp806** e **apollo_t95axp313** (Android),
più la scheda di prova dell'immagine unica **t95-h616** / **apollo_t95h616**, che condividono `device/softwinner/apollo/t95-common`. Macchina di compilazione: Ubuntu 22.04.

**Le chiavi di firma non sono incluse.** Generane di tue (`tools/gen_app_keys.sh` per le chiavi delle app,
`dragonsecboot` per le `toc_keys`).

### File

| File | Contenuto |
|---|---|
| `longan/device/config/chips/h618/configs/t95-axp806/` | cartella pronta della scheda `t95-axp806` (da copiare nei sorgenti; fino alla b22 si chiamava `t95`): `configs/p2` (Zero 3) + modifiche: `board.dts` del kernel (AXP806, eMMC DDR52, gmac1 + AC200, LED, VBUS PH8, USB0 host, IR fe02, OPP…), `sys_config.fex` (DRAM dal T95 originale), `uboot-board.dts` |
| `patches/03a-device-apollo-t95-vs-p2.patch` | dispositivo `apollo-t95` = copia di `apollo-p2` + modifiche (diviso nelle due schede dalla patch 14) (BoardConfig, sepolicy, FD655, mappa tasti IR, HDMI 1080p, RRO NetworkStack, overlay WebView, `apps/Android.mk`) |
| `patches/03b-product-apollo_t95-vs-p2.patch` | `apollo_t95.mk` = copia di `apollo_p2.mk` + modifiche |
| `patches/04-aw-fixes-64bit-security.patch` | correzioni Allwinner: build a 64 bit (moduli che dipendono da blob a 32 bit → 32 bit, printf/tipi, dump ABI, HDR10+), sicurezza (adb in rete senza autorizzazione, `platform_app mlstrustedsubject`, `service_contexts`, `/dev/watchdog`), `AndroidProducts.mk`, `pack4dist`, livello patch 2025-01-01 |
| `patches/05-aosp-security-r34-r69.patch` | patch di sicurezza AOSP android-security-12.0.0_r34 → r69 (27 progetti), con i conflitti risolti e `make update-api`. Contiene anche una riga T95 in `system/bt/btif/src/btif_dm.cc` (nome BT da `bluetooth.device.default_name`) |
| `patches/06-flauncher-v2025.07.001-t95.patch` | [FLauncher](https://github.com/osrosal/flauncher) (tag v2025.07.001): animazione di evidenziazione spenta di default. Build: Flutter 3.24.5, JDK 17, `flutter build apk --release --split-per-abi --target-platform android-arm64` |
| `patches/08-poweroff-menu-t95.patch` | spegnimento e menu: pressione lunga di power = menu Spegni/Riavvia (overlay `apollo-t95` `config.xml`); pulsanti di SystemUI `GlobalActionsDialogLite` selezionabili con le frecce del telecomando (focus, bordo bianco); FD655 spento allo spegnimento (`fd655.rc` on shutdown); SELinux: audio.routing, dontaudit installd |
| `patches/09-rtc-axp806-offctl-t95.patch` | correzione dell'azzeramento dell'RTC (b16): U-Boot (`pmu_axp806.c`) e il kernel (`axp2101.c`) spengono il bit 4 del registro 0x32 (OFF_CTL) dell'AXP806, che lo sboot binario accende. Con quel bit acceso ogni reset del SoC azzerava tutto il dominio RTC. Vedi [Spegnimento](#spegnimento) |
| `patches/10-b19-t95-axp313.patch` | b19: DocumentsUI (lo toglieva l'override di `TvdFileManager`), SELinux: le app leggono la temperatura della CPU (`sysfs_thermal`, `sysfs_temp`). Per la scheda AXP313A: `PRODUCT_BOARD` da `T95_BOARD` (sostituito dai due prodotti della patch 14), sospensione leggera s2idle (`axp313-s2idle.rc`, `/sys/power/mem_sleep` → `sysfs_power`), BCM43342 in `libhwinfo.c`, `config.txt` AP6334 con ccode XZ/11. Solo build di prova (`T95_LOGGER=1`): raccoglitore di log `t95log` (dmesg/logcat in `/sdcard/T95_LOG`) |
| `patches/11-b21-t95.patch` | b20/b21: animazioni 0,5x di default (overlay SettingsProvider `defaults.xml`), privacy locale Bluetooth LE solo se il controller ha la LL privacy (`btif_dm.cc`), Arc Launcher al posto di FLauncher (`apps/Android.mk`, `apollo_t95.mk`), VLC da F-Droid. Lo sfondo lo crea `tools/t95_wallpaper.py` |
| `patches/12-arclauncher-1.0.10-t95.patch` | [Arc Launcher](https://github.com/meddouribadis/arclauncher) (tag 1.0.10): sfondo scuro di default; dalla b23 (1.0.10-t95.4) niente Preferiti di default (la home si apre su All Apps) ed evidenziazione del focus sempre attiva (`FocusHighlightStrategy.alwaysTraditional`). Build: Flutter 3.41.9, `flutter build apk --release --flavor play --split-per-abi --target-platform android-arm64` (il flavor `play` non ha l'auto-aggiornamento) |
| `patches/07-kernel-5.4.302/` | kernel 5.4.125 → 5.4.302 (dalla b18): script di merge ACK, conflitti risolti, 0001–0003 (0003 = correzione del blocco dopo la sospensione), solo scheda AXP313A: 0004 = BCM43342 nel bcmdhd, 0005 = l'host-wake del Wi-Fi non sveglia più il sistema (`oob_wake=0`, corregge s2idle); dalla b25 (t95-axp806, t95-h616): 0006 = modalità di tensione dei banchi di pin senza `vcc-pX` da `PIO_POW_VAL`; dalla u4 (t95-h616): 0007 = ripristinato il controllo `CAP_SYS_RAWIO` per `/dev/mem` e `/dev/port`, 0008 = driver `ssv6x5x` (Wi-Fi iComm SV6256P); dalla u4-iec3: 0009 = `bcmdhd` senza `MFP` (il firmware LG642/BCM43342 non ha PMF); dalla u5: 0010 = `CRYPTO_LZ4` (zram comprime con lz4; prima la scrittura di `lz4` in `comp_algorithm` falliva e zram ripiegava su lzo-rle); dalla u6-nand1: 0011 = NAND SpecTek/Micron L85C («PFC52 -10AL») a 40 MHz come lo stock e iconBIT A32 (prima 75 MHz); dalla u8c: 0012 = `ssv6x5x` dichiara `MFP_CAPABLE` (PMF, WPA3; non provata su quel chip). Vedi [Kernel](#kernel) |
| `patches/13-b23-t95.patch` | b23: gestore Allwinner delle app in background senza blocchi (`device/softwinner/common/config/awbms_config`: `blockBroadcast`, `skipService` a false), così le app dell'utente ricevono `BOOT_COMPLETED` e possono avviare servizi; commento di Arc in `apps/Android.mk` |
| `patches/14-split-boards-t95axp806-t95axp313.patch` | b23: un prodotto per scheda. `apollo_t95.mk` → `t95-common/t95_product.mk` (comune), nuovi `apollo_t95axp806.mk` / `apollo_t95axp313.mk`, cartelle dispositivo `apollo-t95axp806` / `apollo-t95axp313` (BoardConfig, `system/`, camera); apps, overlay, sepolicy, `t95/`, `t95log/` spostati in `t95-common`. Contiene rinomine: va applicata con `git apply` |
| `patches/15-b24-fd655-boot.patch` | b24: il display frontale mostra `boot` pochi secondi dopo l'accensione, come il firmware stock (`fd655.rc`: `on early-init`); prima restava spento finché non partiva il servizio orologio (10–15 s) |
| `longan/device/config/chips/h618/configs/t95-axp313/` | cartella della scheda H616-T95MAX-AXP313A-V2.0: AXP313A (come lo Zero 3), DRAM dal firmware stock A29, clock 32 kHz per l'AP6334, pin NAND; dalla b25 eMMC a 3,3 V nel bootloader (`sdc_io_1v8 = 0`, `pc_bias` 3300, come iconBIT A32); generata dai due strumenti `t95_axp313_*` |
| `patches/16-t95h616-unica.patch` | immagine unica di prova (pre-release `t95-h616-u3`): prodotto `apollo_t95h616` / dispositivo `apollo-t95h616` (`dragon_toc.cfg` con la voce `dtbo` nel toc1, perché il box si avvia in modalità secure), `axp1530-s2idle.rc` (s2idle solo con `ro.boot.t95_pmic` = `axp1530`), U-Boot: l'overlay del PMIC del boot_package si applica a una copia del device tree (in caso di errore il device tree resta com'era) e anche al device tree del kernel (`sunxi_replace_fdt.c`). Sulle immagini per scheda la modifica a U-Boot non fa nulla (niente `dtbo`, oppure PMIC = `pmu0`) |
| `longan/device/config/chips/h618/configs/t95-h616/` | cartella della scheda dell'immagine unica: `sys_config.fex` = t95-axp806 (DRAM `select_mode` 0 come iconBIT A32) + `[axp1530_power_sply]`; `board.dts` del kernel = t95-axp313 (AXP1530) + banco PG automatico, `device_type = "btlpm"`, `/firmware/android/t95_pmic`; `dtbo/p1.dts` = overlay AXP806 (regolatori di t95-axp806); `uboot-board.dts` con `axp806_power_sply` / `axp1530_power_sply` |
| `patches/16a-b25-system-sounds.patch` | b25: interruttore *Suoni di sistema* di nuovo in *Display e audio* (`DisplaySoundFragment.java`: Allwinner aveva tolto la voce), suoni dei clic spenti di default (overlay SettingsProvider `def_sound_effects_enabled`) |
| `patches/17-b25-t95.patch` | b25: salvaschermo predefinito = orologio di Arc Launcher (`config_dreamsDefaultComponent`; Allwinner mette `com.android.dreams.web`, che nel firmware non c'è), display frontale `boot` con la `o` minuscola (`fd655.sh`), commenti di `apps/Android.mk` per Arc 1.2.0, SmartTube 32.68, F-Droid 2.0.2 |
| `patches/17a-arclauncher-1.2.0-t95.patch` | [Arc Launcher](https://github.com/meddouribadis/arclauncher) (tag 1.2.0), dalla b25 (1.2.0-t95.1): le modifiche della patch 12 + `screensaver.xml` con `settingsActivity` `com.omeda.arc/.MainActivity` (upstream punta ancora a `me.efesser.flauncher`). Build come per la patch 12 |
| `patches/18-u4-iec1-hdmi-passthrough.patch` | u4-iec1 (pre-release di prova `t95-h616-u4-iec1`): passthrough audio HDMI. HAL audio `homlet/h618`: il formato raw va al controllo del mixer `audio data format` del kernel sunxi_v2 (il HAL cercava solo `hdmi audio format Function`, che qui non esiste); gli stream DIRECT compressi vengono rifiutati, così AudioFlinger li riapre con il suo involucro SPDIF (IEC61937), riconosciuto in `out_write`; corretti E-AC3, TrueHD (`MAT`) e l'azzeramento del riconoscimento IEC61937 dopo lo standby. Policy audio: profilo `AUDIO_FORMAT_IEC61937` (stereo / 7.1, 32–192 kHz). `vendor.mediasw.sft.rawdata=HDMI_RAW` |
| `patches/19-u4-iec2-audio-getaudioport-null.patch` | u4-iec2 (pre-release di prova `t95-h616-u4-iec2`): u4-iec1 + correzione di un crash del HAL audio. `audio.primary.apollo` dichiara l'API 7.0 ma non imposta né `get_audio_port` né `get_audio_port_v7`; il wrapper HIDL (`hardware/interfaces/audio/core/all-versions/default/Device.cpp`) chiamava il puntatore NULL a ogni connessione di un dispositivo (`getAudioPort` da AudioPolicyManager) e il HAL audio andava in crash (pc=0). Ora restituisce `NOT_SUPPORTED`, come in LineageOS (segnalato da waploga) |
| `patches/20-u4-iec3-iec61937-direct.patch` | u4-iec3 (pre-release di prova `t95-h616-u4-iec3`): u4-iec2 + correzioni del passthrough HDMI trovate da waploga. Allwinner ha cambiato `audio_is_linear_pcm()` (`system/media`, `audio.h`) e IEC61937 conta come PCM lineare: `AudioTrack::set()` non forzava `DIRECT` e le tracce IEC61937 finivano nel mixer PCM (`isTrackAllowed_l: invalid format`). Ora `AudioTrack.cpp` forza `DIRECT` (e toglie `FAST`) per `AUDIO_FORMAT_IEC61937`; `audio.h` non è cambiato. `audio_policy_configuration.xml`: `HDMI Out` in `attachedDevices` del modulo primary |
| `patches/21-u4-iec3-wpa-supplicant-no-sha256-akm-without-pmf.patch` | u4-iec3: Wi-Fi LG642 (BCM43342) con router che hanno 802.11w "facoltativo". `setKeyMgmt()` dell'HIDL del supplicant aggiunge PSK-SHA256 a ogni rete WPA-PSK e `wpa_supplicant` lo sceglieva; il vecchio firmware Broadcom non riesce ad associarsi (`ASSOC-REJECT status_code=1`). Ora, se il driver non ha BIP (PMF impossibile), `wpa_supplicant.c` non sceglie PSK-SHA256 / 802.1X-SHA256 quando c'è anche PSK / 802.1X normale. I chip con PMF non cambiano. Va insieme al kernel 0009 |
| `patches/17b-arclauncher-1.2.2-t95.patch` | [Arc Launcher](https://github.com/meddouribadis/arclauncher) (tag 1.2.2), dalla u5 (1.2.2-t95.1): le stesse modifiche della patch 17a sulla 1.2.2 (app disattivate nascoste, HOME torna in cima, niente livello di sfocatura se la sfocatura è spenta, correzioni a focus e griglia). Dalla 1.2.2 la variante `play` sceglie il file dello sfondo con il selettore di sistema (DocumentsUI) e non chiede più i permessi su foto e video. Build come per la patch 12 |
| `patches/22-u6-no-aw-zram-flush-at-boot.patch` | u6: niente flush zram di Allwinner all'avvio (`ActivityManagerService.java`). Sui box sotto i 2 GB segnava come inattive tutte le pagine di zram subito dopo l'avvio e le scriveva nel file di backing sulla eMMC (~200 MB a ogni avvio su un box da 1 GiB), quindi le prime aperture delle app dopo l'avvio le rileggevano dalla flash (prova A/B sul box da 1 GiB: prima apertura, mediana 3285 contro 2895 ms, picchi di 7–9 s). Sui box da 2 GB (senza backing device) il thread controllava `backing_dev` ogni 30 s per sempre. Il writeback AOSP delle pagine inattive resta attivo. Il firmware stock A29 non ha nessun writeback |
| `patches/23-u6-uboot-bootdelay1-ctrlc.patch` | u6: U-Boot aspetta 1 s (`bootdelay=1` in `device/softwinner/apollo/common/system/env.cfg`, l'env usato dal `pack` di Android) e si ferma solo con Ctrl+C (`AUTOBOOT_KEYED`; in U-Boot 2018.07 `AUTOBOOT_KEYED_CTRLC` non ferma l'autoboot, quindi `common/autoboot.c` riceve il controllo di upstream, più una protezione contro un overflow quando non ci sono stringhe di stop). Gli altri caratteri, per esempio i disturbi su una linea RX della UART scollegata, non fermano l'avvio |
| `patches/24-u5-apps-obtainium-aurora-localsend.patch` | u5: `apps/Android.mk` e `t95_product.mk`: Obtainium 1.7.4, Aurora Store 4.8.4 e LocalSend 1.18.2 (build F-Droid, si aggiornano da F-Droid), SmartTube 32.80 stable (build GitHub: si aggiorna dall'interno dell'app), F-Droid 2.0.3, commenti per Arc 1.2.2-t95.1 |
| `patches/25-u6-nand1-uboot-nand-l85c-40mhz.patch` | u6-nand1: driver NAND di U-Boot, SpecTek/Micron L85C (`FxxL85C71KSBAB`, `MT29F128G08CBEBB3W`, ID `2C 84 64 3C A9 04`) a 40 MHz invece di 75 MHz, come lo stock A29 e iconBIT A32 (stessa modifica del kernel `0011`). L'immagine di prova `u6-nand1` inoltre impostava `eraseflag = 0x11` (cancellazione completa della NAND al flash; dalla u8c-nand2 vedi patch 37). Le immagini di prova per NAND aggiungono anche una voce `TOC0_NAND0000000` (= `toc0.fex`) per OpenixSuit; le immagini eMMC restano con `eraseflag = 1` |
| `patches/17c-arclauncher-1.3.0-t95.patch` | [Arc Launcher](https://github.com/meddouribadis/arclauncher) (tag 1.3.0), dalla u7b (1.3.0-t95.1): le modifiche della patch 17b sulla 1.3.0 (lo sfondo scuro ora è il default anche upstream). Build come per la patch 12 |
| `patches/26-remove-qw-root-daemon.patch` | u7b: toglie `qw`, il demone `su` rinominato dell'SDK Allwinner che girava come root (`homlet.mk`), e tutte le sue regole SELinux. Lo usavano solo i test di fabbrica DragonBox/DragonAging |
| `patches/27-u7-ssv-wifi-raw-audio.patch` | u7b: Wi-Fi SV6256P (`wifi.direct.interface` = `p2p0` come in un firmware stock con questo chip, `online_reset = 0`: niente reset automatico del chip; da confermare); policy audio senza i profili AC3/E-AC3/DTS non impacchettati in IEC61937 (finivano nel mixer PCM o su HDMI senza impacchettamento: in Kodi usa l'IEC packer). La parte SDIO (`ctl-spec-caps = <0x408>` su `sdc1`: timeout per il passaggio a 1,8 V) è nelle cartelle delle schede |
| `patches/28-u7-apps.patch` | u7b: `apps/Android.mk`: Arc Launcher 1.3.0-t95.1, SmartTube 32.99, LocalSend 1.19.1, Aurora Store 4.8.6 (release GitLab; la 4.8.4 andava in crash scorrendo la pagina iniziale) |
| `patches/29-remove-systemmix-root-service.patch` | u8c: toglie `systemmix`, un servizio Allwinner che gira come root ed esegue richieste (proprietà, mount, operazioni sui file) senza controllare chi le manda, e le sue regole SELinux |
| `patches/30-cec-volume-fixes-ignore-tv-standby.patch` | u8c: HDMI-CEC: correzioni del volume da AOSP (dopo un solo messaggio fallito il box non rinuncia più); con *Device auto power off* spento il box ignora il comando di standby della TV (default invariato). Non ancora provata su una TV con CEC |
| `patches/31-ssv6x5x-cfg-drop-flash-bin-path.patch` | u8c: Wi-Fi SV6256P: toglie `flash_bin_path` dalla configurazione del driver (troppo lungo per il suo parser, non usato dallo stock). Non provata su quel chip |
| `patches/32-u8b-tvsettings-all-files-access.patch` | u8c: TvSettings: la pagina «Accesso a tutti i file», che manca in Android 12 TV. Serve ai file manager come Material Files per mostrare le chiavette USB |
| `patches/33-u8b-systemui-bouncer-null-on-sleep.patch` | u8c: crash di SystemUI andando in standby (`mBouncer` nullo) |
| `patches/34-u8b-settingslib-suggestions-detached-fragment.patch` | u8c: crash delle Impostazioni uscendone in fretta |
| `patches/35-u8b-audio-no-clicks-when-system-sounds-off.patch` | u8c: niente più click del telecomando con i suoni di sistema spenti |
| `patches/36-u8c-wifi-bcm-hal-stale-command.patch` | u8c: HAL Wi-Fi Broadcom (bcmdhd): crash del servizio Wi-Fi a ogni spegnimento del Wi-Fi |
| `patches/37-u8c-nand2-uboot-full-erase-only-on-nand.patch` | u8c-nand2: U-Boot cancella tutta la memoria al flash solo se è NAND (`0x11`, segni dei blocchi difettosi di fabbrica conservati, anche al posto dello `0x12` inviato da OpenixSuit con "Full Erase"); eMMC invariata. Nella stessa build `model` nei device tree t95-h616 (U-Boot e kernel) è `sun50iw9 T95 H616`: il codice NAND precompilato di Allwinner si ferma con 0 blocchi se non inizia con `sun` (issue #2) |
| `tools/bl31_t95_patch.py` | crea `bin/bl31_<scheda>.bin` (`bl31_t95-axp806.bin`, `bl31_t95-axp313.bin`; `pack` lo sceglie in base al nome della scheda) da `bl31.bin`: salta il "hardware check" che accetta solo H618 (0x1F4C). Con `--fakeoff` aggiunge anche il vecchio aggiramento dello spegnimento delle b13–b15 (PSCI SYSTEM_OFF, 0x1CF0..0x1D00), non più necessario dalla b16 |
| `tools/t95_board_dts.py` | genera il `board.dts` t95-axp806 da quello p2 (il risultato è già in `configs/t95-axp806`) |
| `tools/t95_sys_config.py` | genera il `sys_config.fex` t95-axp806 da quello p2 + il `sys_config.fex` del T95 originale |
| `tools/gen_app_keys.sh` | genera le tue chiavi delle app (platform/media/shared/networkstack/releasekey) |
| `tools/t95_bootsound.py` | regola il volume della musica di avvio in `bootanimation.zip` (b19: `-24` dB) |
| `tools/t95_wallpaper.py` | crea lo sfondo di sistema di default (gradiente scuro, b20+) nell'overlay `t95-common` (serve Pillow) |
| `tools/magisk-boot.sh` | variante root: patcha con Magisk il `boot.img` dei signed target files e rifirma vbmeta con la tua chiave AVB; poi `pack -v` |
| `tools/check_backdoors.py` | controlla i signed target files dopo `pack4dist` ed esce con errore se trova una backdoor nota o un componente dei test di fabbrica, un servizio root fuori dall'elenco verificato, file setuid, chiavi di test o una build debuggable |
| `tools/t95_axp313_board_dts.py`, `tools/t95_axp313_sys_config.py` | generano `board.dts` e `sys_config.fex` di `configs/t95-axp313` da p2 (+ il `sys_config.fex` stock di quella scheda) |
| `tools/t95_axp313_xr819_dts.sh` | variante Wi-Fi XR819 di `configs/t95-axp313` (H61X-T95MAX-AXP313A-V3.0; fino alla b24 anche `configs/t95-axp806` per b24-xr819): banco PG a 3,3 V, `sdc1` senza UHS, `device_type = "btlpm"` (serve a `wireless_switch.ko`) |

I commenti dentro patch e strumenti sono in russo (il progetto è stato pubblicato prima su 4PDA).

### Procedura

Clona il repository accanto alla cartella estratta `H618-Android12-Src`:

```sh
git clone https://github.com/well83/t95-h616-android12.git
cd H618-Android12-Src
cp -a ../t95-h616-android12/longan .                         # cartelle delle schede configs/t95-axp806, t95-axp313, t95-h616
cp -a device/softwinner/apollo/apollo-p2 device/softwinner/apollo/apollo-t95
cp    device/softwinner/apollo/apollo_p2.mk device/softwinner/apollo/apollo_t95.mk
bash ../t95-h616-android12/patches/07-kernel-5.4.302/merge-ack-5.4.302.sh longan/kernel/linux-5.4 ~/k302   # kernel 5.4.302
git -C ~/k302/linux-5.4 am $PWD/../t95-h616-android12/patches/07-kernel-5.4.302/{000[4-9],001[012]}-*.patch   # dalla b25: 0004-0006, dalla u4: 0007-0008, dalla u4-iec3: 0009, dalla u5: 0010, dalla u6-nand1: 0011, dalla u8c: 0012
rsync -a --delete --exclude=.git ~/k302/linux-5.4/ longan/kernel/linux-5.4/
for p in 03a 03b 04 05 08 09 10 11 13 14 15 16 16a 17 18 19 20 21 22 23 24 25 26 27 28 29 30 31 32 33 34 35 36 37; do git apply -p1 ../t95-h616-android12/patches/$p-*.patch; done   # 14: solo git apply (rinomine)
B=device/softwinner/apollo/common/media/bootanimation/bootanimation.zip
python3 ../t95-h616-android12/tools/t95_bootsound.py $B $B.new -24 && mv $B.new $B   # musica di avvio -24 dB
python3 ../t95-h616-android12/tools/t95_wallpaper.py device/softwinner/apollo/t95-common/overlay/frameworks/base/core/res/res
python3 ../t95-h616-android12/tools/bl31_t95_patch.py longan/device/config/chips/h618/bin/bl31.bin \
        longan/device/config/chips/h618/bin/bl31_t95-axp806.bin
```

Gli APK delle app vanno in `device/softwinner/apollo/t95-common/apps/<Nome>/`. Estrai le librerie native
di ogni APK in `apps/<Nome>/lib/arm64/`; vedi `apps/Android.mk`, che riporta anche lo SHA-256 di ogni APK:
ArcLauncher (compilato con la patch 17c dalla u7b; patch 17b per la 1.2.2 nelle u5/u6; fino alla u4 la patch 17a per la 1.2.0; fino alla b24 la patch 12 per la 1.0.10; fino alla b19 FLauncher con la patch 06),
MaterialFiles 1.7.5 (F-Droid), CromiteWebView 153.0.8010.37 (arm64 SystemWebView), SmartTube 32.99 stable (build GitHub), VLC 3.7.2 arm64
(build F-Droid), Downloader 2.0.4 (+ `split_config.*`), F-Droid 2.0.3, Obtainium 1.7.4 arm64, LocalSend 1.19.1 arm64 (build F-Droid), AuroraStore 4.8.6 (release GitLab).

Chiavi: metti le tue `toc_keys` in `vendor/security/toc_keys` (secure boot, vbmeta) e genera le tue chiavi
delle app:

```sh
bash ../t95-h616-android12/tools/gen_app_keys.sh $PWD /un/posto/sicuro
```

Compilazione:

```sh
cd longan && ./build.sh autoconfig -o android -i h618 -b t95-axp806 -n default -k linux-5.4 -a arm64 && ./build.sh && cd ..
source build/envsetup.sh && lunch apollo_t95axp806-user && make -j10 && pack4dist -v
# immagine: longan/out/h618_android12_t95-axp806_uart0_secure_v0.img
```

> [!NOTE]
> Non mandare l'output di `./build.sh` in una pipe (`| grep`, `| head`): la compilazione si blocca.

Variante root (dopo la build qui sopra): `bash ../t95-h616-android12/tools/magisk-boot.sh Magisk-v30.7.apk && pack -v`.

Scheda AXP313A: le release b25 usano il kernel con 0001-0005 (la 0006 lì non fa nulla: nel suo device tree non c'è
`allwinner,auto-power-mode`). Copia i firmware Wi-Fi/BT di
quella scheda dal suo `/vendor/etc/firmware` stock (`fw_bcm43342_ag*.bin`, `nvram_ap6334.txt`, `bcm43342a1.hcd`;
non inclusi, licenza Broadcom) in `hardware/aw/wireless/partner/ampak/firmware/ap6334/`, crea
`bin/bl31_t95-axp313.bin` con `tools/bl31_t95_patch.py` (come per t95-axp806), poi compila con `-b t95-axp313` e
`lunch apollo_t95axp313-user`. Immagine: `longan/out/h618_android12_t95-axp313_uart0_secure_v0.img`.
Per H61X-T95MAX-AXP313A-V3.0 (XR819) esegui `tools/t95_axp313_xr819_dts.sh` su `configs/t95-axp313` prima di quella build
(tieni una copia dei due `board.dts` e rimettili dopo).
Dalla b25 la build t95-axp806 copre anche la H616-T95MAX-V4.0 con XR819 (niente script).

Immagine unica: kernel con 0001-0006 (dalla u4: 0001-0008, dalla u4-iec3: 0001-0009, dalla u5: 0001-0010, dalla u6-nand1: 0001-0011, dalla u8c: 0001-0012), i firmware Wi-Fi/BT della scheda AXP313A come sopra, `bin/bl31_t95-h616.bin`
(stesso strumento), poi compila con `-b t95-h616` e `lunch apollo_t95h616-user`. Immagine: `longan/out/h618_android12_t95-h616_uart0_secure_v0.img`.
Controllo nel log UART all'avvio: `sunxi overlay merged ok` e `kernel fdt: sunxi overlay merged ok` sulle schede con AXP806,
`not need merged sunxi overlay` sulle schede con AXP313A.

### Kernel

La build di rilascio (dalla b18) usa il kernel **5.4.302**. Il kernel Allwinner di H618-Android12-Src
(5.4.125) è Android Common Kernel (ACK) android12-5.4 + il BSP Allwinner, quindi l'aggiornamento si fa con
`git merge` del ramo ACK, non con delle patch (`patches/07-kernel-5.4.302/`):

- `merge-ack-5.4.302.sh` scarica ACK (~3–4 GB, storia da 05/2021), crea il ramo `aw-base` (commit ACK
  73e6d86c3, il più vicino al kernel AW, + albero AW), fa il merge di android12-5.4.302_r00 (250657e3e),
  risolve 11 conflitti (`resolved/` contiene i file risolti) e applica:
  - 0001: `sun50i-cpufreq-nvmem.c` = versione AW intera (il file unito non compila);
  - 0002: `drivers/mmc/core` = versione AW;
  - 0003: **correzione del blocco dopo la sospensione** (vedi sotto);
  - solo scheda AXP313A: 0004 (nome del firmware BCM43342) e 0005 (parametro `oob_wake` del `bcmdhd`, default 0:
    l'interrupt host-wake del Wi-Fi, a livello, scattava appena iniziava s2idle e teneva bloccata la CPU0 per minuti).
  - dalla b25 (t95-axp806, t95-h616): 0006 (`pinctrl-sunxi`): i banchi elencati nella proprietà `allwinner,auto-power-mode`
    del nodo `pio` e senza una vera alimentazione `vcc-pX` prendono la modalità di tensione dalla tensione rilevata dal SoC
    (`PIO_POW_VAL`). Il banco PG (SDIO Wi-Fi) è a 1,8 V con UWE5622/LG642 e a 3,3 V con XR819, così una sola immagine va con entrambi.
  - dalla u4 (t95-h616): 0007 (`drivers/char/mem.c`): il BSP aveva commentato il controllo `CAP_SYS_RAWIO` per
    `/dev/mem` e `/dev/port`; 0008: driver `ssv6x5x` per il Wi-Fi SDIO iComm SV6256P (SSV6006C) (`CONFIG_SSV6X5X=m`),
    basato su cdhigh/armbian_sv6256p (kernel 6.x) e portato all'indietro sulla 5.4, con il codice Allwinner per
    alimentazione/rescan. La parte Android (libhwinfo, `libwifi-hal-ssv`, firmware e `ssv6x5x-wifi.cfg`) era già nel BSP.
- L'albero AW deve essere pulito (appena estratto, mai compilato). La patch 09 va applicata **dopo** aver
  copiato l'albero in `longan/kernel/linux-5.4`. Quando si cambia versione del kernel, cancellare prima
  `longan/out/kernel/{build,staging}`, altrimenti clang va in crash sulla vecchia configurazione.

**Il blocco dopo la sospensione (0003).** Col 5.4.302 il box usciva dalla sospensione e pochi secondi dopo
si bloccava del tutto (tutte le CPU, interrupt spenti, in un punto casuale). Una bisezione sulla storia ACK
l'ha trovato: 5.4.288 buono, 5.4.290 cattivo. Il 5.4.290 ha portato l'upstream 2f8dea1692ee "hrtimers:
Handle CPU state correctly on hotplug", che sposta l'azzeramento dello stato hrtimer di ogni CPU in una
callback della fase di hotplug `CPUHP_AP_HRTIMERS_DYING`. ACK android12-5.4 però aveva annullato il commit
che aggiunge quella fase (5c0930ccaad5, per l'ABI), quindi la callback non viene mai chiamata: dopo la
sospensione le CPU secondarie ripartono con lo stato dei timer vecchio e il sistema si blocca. 0003 rimette
l'azzeramento in `hrtimers_prepare_cpu()`. È un errore di ACK: riguarda ogni dispositivo android12-5.4 con
kernel ≥ 5.4.290 che va in sospensione spegnendo le CPU.

Il kernel si adatta al T95 con la configurazione della scheda in longan
(`longan/device/config/chips/h618/configs/t95-axp806`):

- `linux-5.4/board.dts` (generato da `tools/t95_board_dts.py`): AXP806 al posto di AXP1530, eMMC DDR52,
  gmac1/AC200 (twi3, PA10/11), LED PH6/7, VBUS PH8, USB0 host, IR fe02/0x40, OPP, rilevamento SD su PI16.
  Dalla b25 (aggiunto a mano): banco PG senza `vcc-pg-supply`, con `allwinner,auto-power-mode = <0x40>` (kernel 0006),
  e `device_type = "btlpm"` in `&btlpm` (serve a `wireless_switch.ko` per XR819).
  Il dtb compilato è stato confrontato con il `sunxi_t95.dtb` originale del box.
- `sys_config.fex` (`tools/t95_sys_config.py`): DRAM/twi/gpio_bias dall'originale, alimentazione AXP806.
- `uboot-board.dts`: boot_clock 1008, AXP806, `sdc_io_1v8=0`. `pack` **non** unisce `sys_config` nel DT di
  U-Boot, quindi i valori per U-Boot vanno scritti direttamente in `uboot-board.dts`.
- BL31: il `bl31.bin` dell'SDK non parte su H616 per un controllo che accetta solo H618, quindi
  `tools/bl31_t95_patch.py` lo modifica (solo il "hardware check"; `--fakeoff` è il vecchio aggiramento
  dello spegnimento, vedi sotto).

Per compilare invece col kernel originale 5.4.125 (come nella b16), salta le due righe del kernel nella
[Procedura](#procedura).

### Spegnimento

Lo schema *fake poweroff* di Allwinner funziona così:

1. Il kernel (`CONFIG_SUNXI_FAKE_POWEROFF`) scrive 0xe in RTC GPR[2].
2. BL31 SYSTEM_OFF lo cambia in 2 e resetta il SoC.
3. U-Boot (`CONFIG_ATF_BOX_STANDBY`) chiama SMC 0x8000ff14.
4. BL31 legge GPR[2]==2 e `/box_start_os0` dal DT, poi entra in standby con risveglio da IR.

Fino alla b15 sul T95 questo **non funzionava**: ogni reset azzerava tutto il dominio RTC (tutti i GPR,
l'ora, ALARM0_DAY), il flag si perdeva e il box si riavviava. Con il firmware originale lo stesso box
conserva i GPR al reset, quindi non era colpa dell'hardware.

**Causa (trovata l'11.10.2026):** il bit 4 del registro **0x32 (OFF_CTL)** dell'AXP806. Lo accende a ogni
avvio lo sboot compilato dall'SDK (il suo codice PMIC sta nella libreria binaria
`spl-pub/board/h616/libsun50iw9p1_sboot.a`); il firmware originale lo lascia a 0 (OFF_CTL = 0x26). Con il
bit 4 acceso un reset del SoC azzera il dominio RTC. Il PMIC conserva il valore finché non si stacca
l'alimentatore, per questo dopo il nostro firmware i GPR si perdevano anche con la catena di avvio originale.
Verificato per bisezione sul box, da U-Boot (`sunxi_axp pmu write 0x32 …`, `mw 0x0700010c …`, `reset`):
con 0x26 e 0x24 i GPR restano, con 0x36 e 0x34 si azzerano. Kernel, BL31, U-Boot e modo di reset sono stati
esclusi sostituendo uno alla volta sboot, BL31 e U-Boot con quelli originali.

**Correzione (b16, `patches/09`):** U-Boot spegne il bit 4 appena riconosce l'AXP806 (prima di qualsiasi
reset) e il driver del kernel lo spegne di nuovo. Lo schema standard Allwinner qui sopra ora funziona senza
modifiche, e ora e flag di riavvio sopravvivono al riavvio.

**Vecchio aggiramento (b13–b15):** `tools/bl31_t95_patch.py --fakeoff` modifica PSCI SYSTEM_OFF: con
GPR[2]==0xe BL31 chiama subito il box standby (funzione 0x1B2C con il DT salvato), senza reset. Funziona
ancora, ma è una patch a un binario chiuso e non serve più.

Non c'è un SCP separato, nemmeno nel firmware originale: lo standby gira tutto dentro BL31 (codice in SRAM A2
a 0x20000).

## Altre revisioni della scheda

Esistono T95 con altri PMIC (per esempio AXP313A/AXP1530), altra RAM e altro Wi-Fi. La scheda AXP313A ora ha la
sua cartella, `configs/t95-axp313`, e `configs/t95-h616` prova una sola immagine per entrambi i PMIC (vedi [Hardware provato](#hardware-provato)). Una revisione si descrive
con la sua cartella della scheda, come fanno Orange Pi e Radxa: `longan/device/config/chips/h618/configs/<scheda>/` con `sys_config.fex`
(DRAM, tensioni del PMIC, GPIO), `linux-5.4/board.dts` (DT del kernel) e `uboot-board.dts`, più un piccolo
prodotto Android (`apollo_t95<nome>.mk` e una cartella dispositivo come `apollo-t95axp806`; tutto il resto è in comune
in `t95-common`). La cartella `p2` dello Zero 3 descrive già un AXP1530/AXP313A, quindi è un buon
punto di partenza per quei box.

Per aggiungere una revisione, apri una pull request con una nuova cartella `longan/device/config/chips/h618/configs/t95-<nome>/` e, se puoi,
il `sys_config.fex`/DTB originale di quel box, foto della scheda e un log UART del primo avvio. Io posso
provare solo la scheda con AXP806, quindi una nuova cartella viene accettata dopo che il suo autore ha
confermato che la build si avvia.

## Sicurezza e chiavi

**Non pubblico e non condivido le mie chiavi di firma.** In questo modo nessun altro può distribuire un
"aggiornamento" per i box che usano questo firmware. Se compili una tua immagine, genera chiavi tue.

## Licenze

- Le cartelle delle schede `longan/device/config/chips/h618/configs/t95-axp806/`, `t95-axp313/` e `t95-h616/` derivano dalla configurazione del
  BSP Orange Pi / Allwinner (`configs/p2`) e mantengono la licenza di quei file.
- Le patch ad AOSP, al BSP Allwinner e ai device tree seguono la licenza dei file che modificano
  (soprattutto Apache-2.0; il kernel e i file in `patches/07-kernel-5.4.302/resolved/` sono
  GPL-2.0).
- `patches/06-flauncher-v2025.07.001-t95.patch` è una modifica a FLauncher, `patches/12-arclauncher-1.0.10-t95.patch`,
  `patches/17a-arclauncher-1.2.0-t95.patch`, `patches/17b-arclauncher-1.2.2-t95.patch` e `patches/17c-arclauncher-1.3.0-t95.patch` sono modifiche ad Arc Launcher, tutte GPL-3.0.
- Gli strumenti in `tools/` e la documentazione sono sotto Apache-2.0 (vedi [LICENSE](LICENSE)).
- Le app preinstallate nell'immagine non sono modificate (tranne FLauncher / Arc Launcher) e mantengono licenze e firme
  dei loro autori.

## Ringraziamenti

Orange Pi (sorgenti H618 Android 12), BSP Allwinner, osrosal (FLauncher), meddouribadis (Arc Launcher) e gli autori di SmartTube, VLC,
F-Droid, Material Files e Cromite.
