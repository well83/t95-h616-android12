#!/usr/bin/env python3
"""Stop the build if a known backdoor / factory-test component is back in the image.
usage: check_backdoors.py <signed_target_files.zip>          exit 1 + list of problems if something is found
Checks the signed target files (what the images are made of):
 1. names of components found in the stock firmware or in the Allwinner SDK and removed on purpose
 2. contents: su daemons (Koushik Dutta's "qw"), Adups, the Corejava trojan
 3. every init service running as root must be in the reviewed list ROOT_OK
 4. setuid/setgid-root files, SELinux rules/types left from qw, SELinux permissive, test keys, debuggable build
"""
import re, sys, zipfile

BAD_FILES = {'qw', 'qw.rc', 'su', 'runin.sh', 'runin.rc', 'preinstall', 'preinstall.rc', 'preinstall.sh', 'preloaddata',
             'preloaddata.rc', 'preloaddata.sh', 'appsdisable', 'appsdisable.rc', 'fix_traceing', 'fix_traceing.rc'}
BAD_APPS = {'adupsfota', 'adupsfotareboot', 'installapp', 'dragonbox', 'dragonagingtv', 'dragonatt', 'test_ad', 'ftest10v4',
            'awlogsettings', 'packageinstaller1', 'skyrocketfly', 'appstore'}
BAD_BYTES = [b'com.koushikdutta.superuser', b'com.adups', b'adgomob', b'Corejava']
ROOT_OK = set('''
console adbd apexd apexd-bootstrap apexd-snapshotde boottrace awlog_kmsgd bpfloader dumpstate dumpstatez bugreportd gmsopt
gpio gsid boringssl_self_test32 boringssl_self_test64 boringssl_self_test_apex32 boringssl_self_test_apex64 ueventd zygote
zygote_secondary format_device installd isomountservice multi_ir netd odsign start_pppoe stop_pppoe snapuserd storaged
systemmix treadahead_process treadahead_trace uncrypt setup-bcb clear-bcb update_engine update_verifier_nonencrypted
update_verifier usbd vold wait_for_keymaster vendor.boot-hal-1-2 vendor.power-default vendor.usb-hal-1-0 optee
boringssl_self_test32_vendor boringssl_self_test64_vendor dom2reg fd655 vendor.charger bugreport watchdogd wl_info hdcptool
pqd wpa_supplicant radio_monitor-daemon vendor_flash_recovery vohci recovery charger fastbootd
'''.split())
PARTS = ('SYSTEM/', 'VENDOR/', 'PRODUCT/', 'SYSTEM_EXT/', 'ODM/', 'VENDOR_DLKM/', 'BOOT/', 'VENDOR_BOOT/', 'ROOT/', 'RECOVERY/')

def root_services(text):
    cur = user = None
    for line in text.splitlines() + ['on end']:
        m = re.match(r'\s*service\s+(\S+)\s+(\S+)', line)
        if m or re.match(r'\s*(on|import)\s', line):
            if cur and user in (None, 'root', '0'):
                yield cur
            cur, user = (m.groups() if m else None), None
        elif cur and (u := re.match(r'\s+user\s+(\S+)', line)):
            user = u[1]

def main():
    z = zipfile.ZipFile(sys.argv[1]); bad = []; nsvc = nfile = npol = 0
    for i in z.infolist():
        n = i.filename
        if n.endswith('/') or not n.startswith(PARTS):
            continue
        nfile += 1
        parts = n.lower().split('/'); base = parts[-1]
        if base in BAD_FILES:
            bad.append('file: ' + n)
        if any(p in BAD_APPS or p.removesuffix('.apk') in BAD_APPS for p in parts):
            bad.append('app: ' + n)
        data = z.read(i)
        for s in BAD_BYTES:
            if s in data:
                bad.append(f'content {s.decode()}: {n}')
        if n.endswith('.rc'):
            for name, exe in root_services(data.decode(errors='replace')):
                nsvc += 1
                if name not in ROOT_OK:
                    bad.append(f'root service not reviewed: {name} ({exe}) in {n}')
        if 'selinux/' in n or base.endswith('.cil'):
            npol += 1
            if re.search(rb'\bqw(_exec|_socket|_daemon_device)?\b', data):
                bad.append('SELinux policy mentions qw: ' + n)
        if base == 'build.prop' or base == 'prop.default':
            t = data.decode(errors='replace')
            if re.search(r'^ro\.debuggable=1', t, re.M): bad.append('ro.debuggable=1: ' + n)
            if re.search(r'^ro\.(system\.)?build\.tags=.*test-keys', t, re.M): bad.append('test-keys: ' + n)
            if re.search(r'^ro\.adb\.secure=0', t, re.M): bad.append('ro.adb.secure=0: ' + n)
        if base in ('cmdline', 'vendor_cmdline') and b'selinux=permissive' in data:
            bad.append('SELinux permissive: ' + n)
    for n in z.namelist():
        if n.startswith('META/') and n.endswith('filesystem_config.txt'):
            for line in z.read(n).decode(errors='replace').splitlines():
                f = line.split()
                if len(f) >= 4 and re.fullmatch(r'0?[0-7]{4,5}', f[3]) and int(f[3], 8) & 0o6000 and not f[0].endswith('/') \
                   and ('/bin/' in f[0] or '/xbin/' in f[0]):
                    bad.append(f'setuid/setgid: {f[0]} {f[3]} ({n})')
    if nfile < 1000 or nsvc < 20 or not npol:
        bad.append(f'incomplete check: files={nfile} root services={nsvc} policy files={npol}')
    print(f'files {nfile}, root services {nsvc}, SELinux files {npol}')
    print('\n'.join('BAD ' + b for b in bad) or 'BACKDOOR CHECK OK')
    return 1 if bad else 0

sys.exit(main())
