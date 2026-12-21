#!/usr/bin/env python3
"""Stop the build if a known backdoor / factory-test component is back in the image.
usage: check_backdoors.py <signed_target_files.zip> [--boot toc0.fex toc1.fex ...] [--kconfig .config]
       check_backdoors.py --tree DIR...      only the content check, on the prebuilt binaries of a source tree
exit 1 + list of problems if something is found
Checks the signed target files (what the images are made of):
 1. names of components found in the stock firmware or in the Allwinner SDK and removed on purpose
 2. contents: su daemons (Koushik Dutta's "qw"), Adups, strings of known TV box malware. Also inside APK/JAR files
    (compressed classes.dex, nested archives), as UTF-16 and hidden with a single-byte XOR; any DEX file hidden
    in a native library (the Corejava dropper of the T95 A29 stock firmware)
 3. every init service running as root must be in the reviewed list ROOT_OK
 4. setuid/setgid-root files, SELinux rules/types left from qw or systemmix, SELinux permissive, test keys, debuggable build
 5. public keys whose private half is published: Allwinner SDK (vendor/security) and AOSP test keys
 6. --kconfig: CONFIG_DEBUG_FS off (it would make the CVE-2021-38783 code of cedar_ve reachable), STRICT_DEVMEM on
"""
import argparse, io, os, re, sys, zipfile
from concurrent.futures import ProcessPoolExecutor

BAD_FILES = {'qw', 'qw.rc', 'su', 'runin.sh', 'runin.rc', 'preinstall', 'preinstall.rc', 'preinstall.sh', 'preloaddata',
             'preloaddata.rc', 'preloaddata.sh', 'appsdisable', 'appsdisable.rc', 'fix_traceing', 'fix_traceing.rc',
             'vo1d', 'wd', 'debuggerd_real', 'daemonsu', 'libvndxutils.a', 'libexploit.so', 'libseccomp_guard.so',
             'systemmixservice', 'systemmix.rc', 'libsystemmixservice.so', 'libsystemmix_jni.so', 'libadmanager_jni.so'}
BAD_APPS = {'adupsfota', 'adupsfotareboot', 'installapp', 'dragonbox', 'dragonagingtv', 'dragonatt', 'test_ad', 'ftest10v4',
            'awlogsettings', 'packageinstaller1', 'skyrocketfly', 'appstore'}
# searched everywhere, also UTF-16 and XORed
BAD_STRINGS = """
com.koushikdutta.superuser com.adups adgomob Corejava
ycxrl.com ycxrldow.com cbphe.com cbpheback.com adc.flyermobi.com com.swe.dgbluancher
xlogd.jar com/jar/app/Main com/jar/data/PluginConfig
catmore88.com ipmoyu.com
/system/xbin/vo1d /system/bin/debuggerd_real
__log_check_tag_count __android_log_check_loggable com.ak.test.Main com/ak/test/Main vndx_10x.jar keepgo123.com gsonx.com
com.n2.systemservice06 com.android.logcatd rpcuniverse.com
com.oemservice com.abc.nexus com.vs.grass com.android.sso.auth.handler com.release.debug.provider com.oem.share.provider
libseccomp_guard.so anyevonline.com szbboys.com yokatvonline.com intermedia-arts.tv
""".split()  # Superuser/Adups/Corejava, BADBOX 2.0, Vo1d, Keenadu, Kimwolf, XCPE
# names too short or generic for a substring search: only as a whole string of an APK manifest
BAD_PACKAGES = 'x.cpe com.hs.app com.android.system.ntp com.ota.service'.split()
# bytes 32-55 of the RSA modulus (same bytes in certificates, AVB keys and TOC0/TOC1)
BAD_KEYS = {
    '23a3ffb4f6d949c33cf2da3a05c23eacaa57d803889b1759': 'AOSP:media',
    'b02d792d8eba440364ca970985441660f0bc00afbc63dd61': 'AOSP:networkstack',
    'b55d009adf7146d6f2202280c7cd4d7bdb26243b8a806c26': 'AOSP:platform',
    '9d191967e158dfd3a2c7f1b3e0e80ce545d79d2848220211': 'AOSP:shared',
    'd3786ea70aa76ce60ebb0f993559ffd93e77a943e7e83d4b': 'AOSP:testkey',
    '341afae1e0902a1a32685bf3dfad0bf9b1d0f7eaab471f76': 'AOSP:testkey_rsa2048',
    'b5162b00bb06ef1307534cf964b9287a1b849888d867a423': 'AOSP:testkey_rsa4096',
    'c62e5484a4041b7f567c4ecf8e338a554473895092f459e6': 'AOSP:testkey_rsa8192',
    '0feba0a0428999b3e2b84e43c1fdb58ac67dba1514bb4750': 'AOSP:verity',
    '4e95446530a1bb9addcedffee515bfefa74276bb2c0cfe75': 'SDK:NOTWORLD_KEY',
    'ec49a0d29a8658058d0b006b61036125581c7e5996b6bac5': 'SDK:NonTrustedFirmwareContentCertPK',
    'b06e9b2cc1d79cb87788f5e0696ab685e869a44d56a98b75': 'SDK:PRIMARY_DEBUG_KEY',
    '4003bd77e2859d94a592c42b41bf0ca95feee1eeb6f534ca': 'SDK:RootKey_Level_0',
    '2c33ca74033994493e89d0e279e986f88ba84f3e52f8a749': 'SDK:SCPFirmwareContentCertPK',
    '8cbac27e10b35ebba247daa29b7f62d1554b51dafa192fd0': 'SDK:SecondaryDebugCertPK',
    '73d5226836cf32c038e5d9719af16dea0ed4b83da17ccb6c': 'SDK:SoCFirmwareContentCert_KEY',
    '9efed21effac01db7c65290a106d11eb9f86661aa6db3cba': 'SDK:TWORLD_KEY',
    'c4aa9e21c4fc332d0887c585af52a1e14c2ea3d3a2f136e2': 'SDK:TrustedFirmwareContentCertPK',
    'f81656613a2df1d137aadfa843ca48f163a892f9b2972a0e': 'SDK:media',
    'c806edd456ae1f8ab390609f3c7ef6031b0b80630abd7a97': 'SDK:platform',
    '8a15e4ef184d656df5cb1cc13808d16a946b22cc67e6c217': 'SDK:product_apex_payload',
    '5c406cb6f2cecac821fd89508006b729d63728018a2e6555': 'SDK:releasekey',
    '771fea0d0bf619f5359aa64f08f29f0d6fa234df8e6147ad': 'SDK:shared',
}
ROOT_OK = set('''
console adbd apexd apexd-bootstrap apexd-snapshotde boottrace awlog_kmsgd bpfloader dumpstate dumpstatez bugreportd gmsopt
gpio gsid boringssl_self_test32 boringssl_self_test64 boringssl_self_test_apex32 boringssl_self_test_apex64 ueventd zygote
zygote_secondary format_device installd isomountservice multi_ir netd odsign start_pppoe stop_pppoe snapuserd storaged
treadahead_process treadahead_trace uncrypt setup-bcb clear-bcb update_engine update_verifier_nonencrypted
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

# AOSP placeholder apps for CTS, signed with the test key on every Android device
KEY_OK = {('AOSP:testkey', f'SYSTEM/{d}/{a}/{a}.apk') for d, a in (('app', 'CtsShimPrebuilt'), ('priv-app', 'CtsShimPrivPrebuilt'))}

def xdiff(b):
    """XOR of neighbouring bytes: it does not change if the whole string is XORed with one byte, whatever the byte"""
    n = int.from_bytes(b, 'big')
    return (n ^ (n >> 8)).to_bytes(len(b), 'big')

STR_PAT = [(s, e, xdiff(s.encode(e))[1:]) for s in BAD_STRINGS for e in ('ascii', 'utf-16-le')]
# a DEX file inside a native library: hidden with XOR (T95 A29 stock, libandroid_runtime.so) or in clear
DEX_PAT = [xdiff(b'dex\n0%d\0' % v)[1:] for v in range(35, 42)]
KEY_PAT = [(n, p) for h, n in BAD_KEYS.items() for p in (bytes.fromhex(h), h.encode(), h.upper().encode())]
PKG_PAT = [(s, p) for s in BAD_PACKAGES for p in (
    bytes([len(s), len(s)]) + s.encode() + b'\0', len(s).to_bytes(2, 'little') + s.encode('utf-16-le') + b'\0\0')]

def scan(name, data, depth=0):
    """-> (problems, number of archive members read)"""
    if not data:
        return [], 0
    bad = []; members = 0
    d = xdiff(data)
    for s, enc, p in STR_PAT:
        if (i := d.find(p)) > 0:
            k = data[i - 1] ^ ord(s[0])
            bad.append(f'content {s}{" (UTF-16)" if enc != "ascii" else ""}{f" (XOR 0x{k:02x})" if k else ""}: {name}')
    for p in DEX_PAT:
        i = d.find(p)
        while i > 0:
            k = data[i - 1] ^ ord('d')
            # endian tag of the DEX header: the bare magic is also in libdexfile.so
            dex = bytes(c ^ k for c in data[i + 39:i + 43]) == b'\x78\x56\x34\x12'
            if dex and (k or (data[:4] == b'\x7fELF' and name.endswith('.so'))):
                bad.append(f'DEX hidden in another file at 0x{i - 1:x} (XOR 0x{k:02x}): {name}')
            i = d.find(p, i + 1)
    bad += [f'published private key {n}: {name}' for n, p in KEY_PAT if p in data and not (n, name.split('!')[0]) in KEY_OK]
    if name.endswith('AndroidManifest.xml'):
        bad += [f'package {s}: {name}' for s, p in PKG_PAT if p in data]
    is_zip = name.lower().endswith(('.apk', '.jar', '.zip', '.apex', '.capex'))
    if is_zip or data[:4] == b'PK\3\4':
        try:
            with zipfile.ZipFile(io.BytesIO(data)) as z:
                if depth > 4:
                    raise ValueError('too many nested archives')
                for i in z.infolist():
                    if not i.is_dir():
                        b, m = scan(f'{name}!{i.filename}', z.read(i), depth + 1)
                        bad += b; members += m + 1
        except Exception as e:      # an archive that cannot be read has not been checked
            bad.append(f'archive not readable ({type(e).__name__}: {e}): {name}')
    return bad, members

_zip = None
def scan_entry(a):
    global _zip
    src, name = a
    if src is None:
        with open(name, 'rb') as f:
            return scan(name, f.read())
    if _zip is None:
        _zip = zipfile.ZipFile(src)
    return scan(name, _zip.read(name))

def scan_all(jobs):
    """jobs: (zip path or None, file name, size), biggest first so that the workers finish together"""
    jobs.sort(key=lambda j: -j[2])
    bad = []; members = 0
    with ProcessPoolExecutor(min(6, os.cpu_count() or 1)) as ex:
        for b, m in ex.map(scan_entry, [j[:2] for j in jobs], chunksize=4):
            bad += b; members += m
    return bad, members

def check_kconfig(path):
    with open(path) as f:
        c = dict(re.findall(r'^(CONFIG_\w+)=(.*)$', f.read(), re.M))
    bad = [f'incomplete kernel config: {path}'] if len(c) < 1000 else []
    if 'CONFIG_DEBUG_FS' in c: bad.append('kernel: CONFIG_DEBUG_FS is on')
    if c.get('CONFIG_STRICT_DEVMEM') != 'y': bad.append('kernel: CONFIG_STRICT_DEVMEM is off')
    return bad

def report(bad):
    print('\n'.join('BAD ' + b for b in bad) or 'BACKDOOR CHECK OK')
    return 1 if bad else 0

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('target_files', nargs='?'); ap.add_argument('--boot', nargs='+', default=[])
    ap.add_argument('--kconfig'); ap.add_argument('--tree', nargs='+')
    a = ap.parse_args()
    if a.tree:
        jobs = [(None, p, os.path.getsize(p)) for t in a.tree for r, _, fs in os.walk(t) for f in fs
                if f.lower().endswith(('.a', '.so', '.o', '.ko', '.apk', '.jar', '.aar', '.bin')) and os.path.isfile(p := os.path.join(r, f))]
        bad, members = scan_all(jobs)
        print(f'files {len(jobs)}, files inside archives {members}')
        return report(bad if jobs else ['no file to check'])
    if not a.target_files:
        ap.error('target files missing')
    z = zipfile.ZipFile(a.target_files); bad = []; nsvc = nfile = npol = 0
    jobs = [(None, p, os.path.getsize(p)) for p in a.boot]
    if a.kconfig:
        bad += check_kconfig(a.kconfig)
    for i in z.infolist():
        n = i.filename
        if re.fullmatch(r'IMAGES/vbmeta\w*\.img', n):
            jobs.append((a.target_files, n, i.file_size))
        if n.endswith('/') or not n.startswith(PARTS):
            continue
        nfile += 1
        jobs.append((a.target_files, n, i.file_size))
        parts = n.lower().split('/'); base = parts[-1]
        if base in BAD_FILES:
            bad.append('file: ' + n)
        if any(p in BAD_APPS or p.removesuffix('.apk') in BAD_APPS for p in parts):
            bad.append('app: ' + n)
        # the contents are searched in scan_all(); here only the small text/policy files are needed
        if not (n.endswith('.rc') or 'selinux/' in n or base.endswith('.cil')
                or base in ('build.prop', 'prop.default', 'cmdline', 'vendor_cmdline')):
            continue
        data = z.read(i)
        if n.endswith('.rc'):
            for name, exe in root_services(data.decode(errors='replace')):
                nsvc += 1
                if name not in ROOT_OK:
                    bad.append(f'root service not reviewed: {name} ({exe}) in {n}')
        if 'selinux/' in n or base.endswith('.cil'):
            npol += 1
            if re.search(rb'\b(qw(_exec|_socket|_daemon_device)?|systemmix(_exec)?)\b', data):
                bad.append('SELinux policy mentions qw/systemmix: ' + n)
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
    b, members = scan_all(jobs)
    bad += b
    if nfile < 1000 or nsvc < 20 or not npol or members < 1000:
        bad.append(f'incomplete check: files={nfile} inside archives={members} root services={nsvc} policy files={npol}')
    print(f'files {nfile}, files inside archives {members}, root services {nsvc}, SELinux files {npol}')
    return report(bad)

if __name__ == '__main__':
    sys.exit(main())
