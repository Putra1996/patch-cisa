#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Bangun APK CISA ber-hook. Tanpa root, tanpa HP tersambung."""
import glob, json, lzma, math, os, re, shutil, subprocess, sys, urllib.request, zipfile

PKG = "com.dinustek.ecuticilacap"
CODE_SCHOOL, CODE_ALFAMART = "89Q5+4QP", "89P6+2WV"
SWAP = os.environ.get("SWAP", "false").lower() == "true"
OFFSET = float(os.environ.get("OFFSET", "50") or 50)
ACC, TICK = 5.0, 1000
GADGET_VER = "17.32.1"
ALPHA = "23456789CFGHJMPQRVWX"
UA = "Mozilla/5.0 (Linux; Android 13) AppleWebKit/537.36 Chrome/120 Mobile Safari/537.36"

def sh(*a, check=True):
    p = subprocess.run(list(a), capture_output=True, text=True)
    if check and p.returncode:
        print(p.stdout, p.stderr); sys.exit("[!] gagal: " + " ".join(a))
    return p.stdout.strip()

def _pfx(lat, lng):
    a, b = lat + 90.0, lng + 180.0
    return ALPHA[int(a//20)] + ALPHA[int(b//20)] + ALPHA[int(a % 20)] + ALPHA[int(b % 20)]

def decode(code, ref):
    full, lat, lng, res = _pfx(*ref) + code.replace("+", "").upper(), -90.0, -180.0, 20.0
    for i in range(len(full)//2):
        lat += ALPHA.index(full[2*i]) * res
        lng += ALPHA.index(full[2*i+1]) * res
        res /= 20.0
    if len(full) % 2:
        res /= 4.0; lat += ALPHA.index(full[-1]) * res; res *= 4.0
    return lat + res/2.0, lng + res/2.0

def meters(a, b):
    R = 6371000.0
    p1, p2 = math.radians(a[0]), math.radians(b[0])
    h = math.sin((p2-p1)/2)**2 + math.cos(p1)*math.cos(p2)*math.sin(math.radians(b[1]-a[1])/2)**2
    return 2*R*math.asin(math.sqrt(h))

REF = (-7.6618, 109.3594)
school, alfamart = decode(CODE_SCHOOL, REF), decode(CODE_ALFAMART, REF)
if SWAP:
    school, alfamart = alfamart, school
d = meters(school, alfamart) or 1.0
f = min(1.0, OFFSET/d)
LAT = school[0] + (alfamart[0]-school[0])*f
LNG = school[1] + (alfamart[1]-school[1])*f
print(f"[*] titik palsu {LAT:.6f},{LNG:.6f} ({meters((LAT,LNG),school):.0f} m dari sekolah)")

JS = r"""
setTimeout(function(){Java.perform(function(){
  var LAT=%f,LNG=%f,ACC=%f,TICK=%d;
  var C;
  function fake(l){
    try{l.setLatitude(LAT)}catch(e){}
    try{l.setLongitude(LNG)}catch(e){}
    try{l.setAccuracy(ACC)}catch(e){}
    try{l.setTime(Date.now())}catch(e){}
    try{l.setElapsedRealtimeNanos(C.elapsedRealtimeNanos())}catch(e){}
    try{l.setProvider('gps')}catch(e){}
    try{l.setSpeed(0.0)}catch(e){}
    try{l.setBearing(0.0)}catch(e){}
    try{l.setAltitude(14.0)}catch(e){}
  }
  try{
    var L=Java.use('android.location.Location');
    C=Java.use('android.os.SystemClock');
    try{L.$init.overloads.forEach(function(o){
      o.implementation=function(){var r=o.apply(this,arguments);fake(this);return r};
    })}catch(e){}
    var SET={setLatitude:LAT,setLongitude:LNG,setAccuracy:ACC,setProvider:'gps',
             setSpeed:0.0,setBearing:0.0,setAltitude:14.0};
    Object.keys(SET).forEach(function(k){
      try{L[k].overloads.forEach(function(o){
        o.implementation=function(){
          var a=[];for(var i=0;i<arguments.length;i++)a[i]=arguments[i];
          a[0]=SET[k];return o.apply(this,a)};
      })}catch(e){}
    });
    try{L.setTime.overloads.forEach(function(o){
      o.implementation=function(){return o.apply(this,[Date.now()])}})}catch(e){}
    try{L.setElapsedRealtimeNanos.overloads.forEach(function(o){
      o.implementation=function(){return o.apply(this,[C.elapsedRealtimeNanos()])}})}catch(e){}
    var GET={getLatitude:LAT,getLongitude:LNG,getAccuracy:ACC,getSpeed:0.0,
             getBearing:0.0,getAltitude:14.0};
    Object.keys(GET).forEach(function(k){
      try{L[k].overload().implementation=function(){return GET[k]}}catch(e){}
    });
    try{L.getProvider.overload().implementation=function(){return 'gps'}}catch(e){}
    try{L.getTime.overload().implementation=function(){return Date.now()}}catch(e){}
    try{L.getElapsedRealtimeNanos.overload().implementation=function(){return C.elapsedRealtimeNanos()}}catch(e){}
    try{L.isFromMockProvider.overload().implementation=function(){return false}}catch(e){}
    try{L.isMock.overload().implementation=function(){return false}}catch(e){}
    try{L.getExtras.overload().implementation=function(){
      var b=this.getExtras();
      try{if(b!==null)b.putBoolean('mockLocation',false)}catch(e){}
      return b;
    }}catch(e){}
    var M=Java.use('android.location.LocationManager');
    var ls=[];
    try{M.isProviderEnabled.overload('java.lang.String').implementation=function(){return true}}catch(e){}
    try{M.getProviders.overload('boolean').implementation=function(){
      return Java.array('java.lang.String',['gps','network'])}}catch(e){}
    try{M.getLastKnownLocation.overload('java.lang.String').implementation=function(p){
      var l=this.getLastKnownLocation(p);
      if(l===null){var n=L.$new('gps');fake(n);return n}
      fake(l);return l;
    }}catch(e){}
    var LST=['java.lang.String|long|float|android.location.LocationListener|android.os.Looper',
             'java.lang.String|long|float|android.location.LocationListener'];
    LST.forEach(function(s){
      ['requestLocationUpdates','requestSingleUpdate'].forEach(function(meth){
        try{M[meth].overload.apply(M[meth],s.split('|')).implementation=function(){
          var x=arguments[3];
          if(x&&ls.indexOf(x)===-1)ls.push(x);
          return this[meth].apply(this,arguments);
        }}catch(e){}
      });
    });
    setInterval(function(){Java.perform(function(){
      try{
        var l=L.$new('gps');fake(l);
        for(var i=0;i<ls.length;i++){try{ls[i].onLocationChanged(l)}catch(e){}}
      }catch(e){}
    })},TICK);
    try{
      var S=Java.use('android.provider.Settings$Secure');
      S.getString.overload('android.content.ContentResolver','java.lang.String').implementation=function(c,n){
        return n==='mock_location'?'0':this.getString(c,n);
      };
      S.getInt.overload('android.content.ContentResolver','java.lang.String','int').implementation=function(c,n,d){
        return n==='mock_location'?0:this.getInt(c,n,d);
      };
    }catch(e){}
    try{
      var G=Java.use('android.location.GnssStatus');
      try{G.getSatelliteCount.overloads.forEach(function(o){o.implementation=function(){return 11}})}catch(e){}
      try{G.getUsedInFix.overloads.forEach(function(o){o.implementation=function(){return true}})}catch(e){}
      try{G.getCn0DbHz.overloads.forEach(function(o){o.implementation=function(){return 31.0}})}catch(e){}
    }catch(e){}
    try{
      Java.use('android.webkit.WebChromeClient').onGeolocationPermissionsShowPrompt
        .overload('java.lang.String','android.webkit.GeolocationPermissions$Callback')
        .implementation=function(o,cb){cb.invoke(o,true,false)};
    }catch(e){}
    var P='('+function(lat,lng,acc){
      var pos={coords:{latitude:lat,longitude:lng,accuracy:acc,altitude:14,
        altitudeAccuracy:1,heading:0,speed:0},timestamp:Date.now()};
      if(navigator.geolocation){
        navigator.geolocation.getCurrentPosition=function(ok){ok&&ok(pos)};
        navigator.geolocation.watchPosition=function(ok){ok&&ok(pos);return 1};
        navigator.geolocation.clearWatch=function(){};
      }
    }.toString()+')('+LAT+','+LNG+','+ACC+');';
    function inject(w){try{w.evaluateJavascript(P,null)}catch(e){}}
    try{
      var WV=Java.use('android.webkit.WebView');
      WV.loadUrl.overload('java.lang.String').implementation=function(u){
        var r=this.loadUrl(u),s=this;setTimeout(function(){inject(s)},1200);return r};
      WV.loadUrl.overload('java.lang.String','java.util.Map').implementation=function(u,h){
        var r=this.loadUrl(u,h),s=this;setTimeout(function(){inject(s)},1200);return r};
    }catch(e){}
    console.log('[gadget] aktif');
  }catch(e){console.log('gadget err:'+e)}
})},400);
""" % (LAT, LNG, ACC, TICK)

def fetch(url, dest):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "*/*"})
    with urllib.request.urlopen(req, timeout=180) as r, open(dest, "wb") as f:
        shutil.copyfileobj(r, f)
    return os.path.getsize(dest)

def resolve():
    url = os.environ.get("APK_URL", "").strip()
    if url:
        print("[*] unduh dari APK_URL"); fetch(url, "src.apk"); return "src.apk"
    if len(sys.argv) > 1 and sys.argv[1].endswith((".apk", ".xapk")):
        shutil.copy(sys.argv[1], "src.apk"); return "src.apk"
    for m in (f"https://d.apkpure.com/b/APK/{PKG}?version=latest",
              f"https://d.apkpure.com/b/XAPK/{PKG}?version=latest",
              f"https://d.apkpure.com/b/APK/{PKG}?versionCode=latest"):
        try:
            print("[*] coba", m)
            if fetch(m, "src.apk") > 5_000_000:
                return "src.apk"
        except Exception as e:
            print("    gagal:", e)
    sys.exit("[!] semua mirror gagal. Isi input apk_url dengan link langsung.")

def maybe_merge(path):
    if not zipfile.is_zipfile(path):
        return path
    with zipfile.ZipFile(path) as z:
        names = z.namelist()
    if "AndroidManifest.xml" in names:
        return path
    if any(n.endswith(".apk") for n in names):
        print("[*] XAPK terdeteksi, gabungkan split ...")
        sh("java", "-jar", "APKEditor.jar", "m", "-i", path, "-o", "merged.apk")
        return "merged.apk"
    return path

def main():
    src = maybe_merge(resolve())
    shutil.rmtree("work", ignore_errors=True); os.makedirs("work")

    print("[*] decode ...")
    if subprocess.run(["apktool", "d", "-f", "-o", "work/d", src], capture_output=True).returncode:
        sh("apktool", "d", "-f", "-r", "-o", "work/d", src)
    root = "work/d"

    man_path = os.path.join(root, "AndroidManifest.xml")
    man = open(man_path, encoding="utf-8").read()
    m = re.search(r'package="([^"]+)"', man)
    if not m or m.group(1) != PKG:
        sys.exit(f"[!] paket tidak cocok: {m.group(1) if m else '?'}")
    print("[*] paket terverifikasi:", m.group(1))

    with zipfile.ZipFile(src) as z:
        abis = sorted({n.split("/")[1] for n in z.namelist() if n.startswith("lib/") and n.count("/") >= 2})
    abi = "arm64-v8a" if "arm64-v8a" in abis else (abis[0] if abis else "arm64-v8a")
    print("[*] ABI:", abi)

    FRIDA_ABI = {"arm64-v8a": "arm64", "armeabi-v7a": "arm", "armeabi": "arm",
                 "x86_64": "x86_64", "x86": "x86"}
    gabi = FRIDA_ABI.get(abi, abi)
    url = (f"https://github.com/frida/frida/releases/download/{GADGET_VER}/"
           f"frida-gadget-{GADGET_VER}-android-{gabi}.so.xz")
    print(f"[*] unduh gadget ... ({abi} -> {gabi})")
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    gadget = lzma.decompress(urllib.request.urlopen(req, timeout=180).read())

    libdir = os.path.join(root, "lib", abi)
    os.makedirs(libdir, exist_ok=True)
    open(os.path.join(libdir, "libgadget.so"), "wb").write(gadget)
    open(os.path.join(libdir, "libhook.so"), "w").write(JS)
    json.dump({"interaction": {"type": "script", "path": "libhook.so", "on_change": "reload"}},
              open(os.path.join(libdir, "libgadget.config.so"), "w"))

    # extractNativeLibs=true wajib: config & script gadget harus berupa file
    # nyata di /data, bukan hanya terkompresi di dalam APK.
    if "android:extractNativeLibs" in man:
        man = re.sub(r'android:extractNativeLibs="[^"]*"', 'android:extractNativeLibs="true"', man)
    else:
        man = man.replace("<application", '<application android:extractNativeLibs="true"', 1)
    open(man_path, "w", encoding="utf-8").write(man)

    # Titik muat gadget = activity launcher. JANGAN pernah membuat/mengubah kelas
    # framework seperti android.app.Application — kelas itu milik boot classpath.
    lm = re.search(
        r'<activity\b[^>]*android:name="([^"]+)"[^>]*>(?:(?!</activity>).)*?'
        r'android\.intent\.action\.MAIN', man, re.S)
    act = lm.group(1) if lm else PKG + ".MainActivity"
    if act.startswith("."):
        act = PKG + act
    elif "." not in act:
        act = PKG + "." + act
    print(f"[*] titik muat gadget: {act}")

    rel = act.replace(".", "/") + ".smali"
    target = next((os.path.join(d, rel) for d in glob.glob(os.path.join(root, "smali*"))
                   if os.path.exists(os.path.join(d, rel))), None)
    if not target:
        sys.exit(f"[!] smali activity launcher tidak ditemukan: {act}")

    cls = act.replace(".", "/")
    # Method bantu dengan try/catch: gadget gagal memuat TIDAK boleh membuat app crash.
    helper = (
        "\n.method private static loadGadget()V\n"
        "    .locals 3\n"
        "    :try_start\n"
        "    const-string v0, \"gadget\"\n"
        "    invoke-static {v0}, Ljava/lang/System;->loadLibrary(Ljava/lang/String;)V\n"
        "    :try_end\n"
        "    .catch Ljava/lang/Throwable; {:try_start .. :try_end} :catch\n"
        "    return-void\n"
        "    :catch\n"
        "    move-exception v0\n"
        "    const-string v1, \"CISA\"\n"
        "    const-string v2, \"gadget gagal dimuat\"\n"
        "    invoke-static {v1, v2, v0}, Landroid/util/Log;->e(Ljava/lang/String;Ljava/lang/String;Ljava/lang/Throwable;)I\n"
        "    return-void\n"
        ".end method\n"
    )
    call = f"    invoke-static {{}}, L{cls};->loadGadget()V\n"

    sm = open(target, encoding="utf-8").read()
    if "loadGadget" not in sm:
        lines = sm.splitlines(keepends=True)
        out, in_cl, done = [], False, False
        for ln in lines:
            out.append(ln)
            if not in_cl and ln.startswith(".method") and "<clinit>" in ln:
                in_cl = True
            elif in_cl and not done and re.match(r"\s*\.(locals|registers) \d+", ln):
                out.append(call)
                done = True
                in_cl = False
            elif in_cl and ln.startswith(".end method"):
                in_cl = False
        sm = "".join(out)
        if not done:
            sm += (f"\n.method static constructor <clinit>()V\n    .locals 0\n"
                   f"{call}    return-void\n.end method\n")
        sm += helper
        open(target, "w", encoding="utf-8").write(sm)
        print(f"[*] injeksi loadLibrary di <clinit> {act}")

    print("[*] rebuild ...")
    sh("apktool", "b", "--use-aapt2", "-o", "work/u.apk", root)
    # Page-align .so: build-tools 34 memakai -p (16KB), versi lama -P 16, cadangan -f 4.
    # Tanpa ini .so STORED jadi misaligned -> crash native saat app dibuka.
    if subprocess.run(["zipalign", "-P", "16", "-f", "4", "work/u.apk", "work/a.apk"],
                      capture_output=True).returncode:
        if subprocess.run(["zipalign", "-p", "-f", "4", "work/u.apk", "work/a.apk"],
                          capture_output=True).returncode:
            sh("zipalign", "-f", "4", "work/u.apk", "work/a.apk")

    if not os.path.exists("ks.jks"):
        sh("keytool", "-genkeypair", "-keystore", "ks.jks", "-storepass", "android",
           "-alias", "k", "-keypass", "android", "-keyalg", "RSA", "-keysize", "2048",
           "-validity", "10000", "-dname", "CN=CISA")

    signer = glob.glob(os.path.join(os.environ.get("ANDROID_HOME", "/usr/lib/android-sdk"),
                                    "build-tools", "*", "apksigner"))
    signer = sorted(signer)[-1] if signer else shutil.which("apksigner")
    sh(signer, "sign", "--ks", "ks.jks", "--ks-pass", "pass:android",
       "--key-pass", "pass:android", "--out", "CISA_patched.apk", "work/a.apk")
    print("[+] selesai: CISA_patched.apk")

if __name__ == "__main__":
    main()
