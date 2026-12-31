#!/usr/bin/env bash
# iyiPing.exe'yi Linux'ta derler: iyi nesne dosyasını yazar, lld onu MinGW'nin içe aktarma
# kütüphaneleriyle bağlar. Gerekenler: iyi 0.22.0, clang, lld, llvm, mingw-w64-x86-64-dev.
# Kullanım: ./build.sh CIKTI.exe --release -O s
set -euo pipefail
cd "$(dirname "$0")"
out=$(realpath -m "$1"); shift
w=$(mktemp -d); trap 'rm -rf "$w"' EXIT
# std/icmp iyi 0.22.0'da yok, modul/ klasöründen gelir. 0.22.0 onun @[Effect] işaretlerini
# tanımaz; bunlar yalnız açıklamadır, çıkarılır.
[ -f modul/std/icmp.iyi ] || { echo "modul/std/icmp.iyi yok: iyi için ICMP modülünü oraya koyun." >&2; exit 1; }
mkdir -p "$w/lib/std"
sed '/^ *@\[Effect([^]]*)\]$/d' modul/std/icmp.iyi > "$w/lib/std/icmp.iyi"
IYI_PATH="$w/lib:$(dirname "$(dirname "$(realpath "$(command -v iyi)")")")/share/iyi/src" \
iyi build "$@" --cross-compile --target x86_64-pc-windows-msvc main.iyi -o "$w/app" > "$w/log" || { cat "$w/log"; exit 1; }
clang --target=x86_64-pc-windows-msvc -O1 -ffreestanding -fno-stack-protector -c win/start.c -o "$w/start.obj"
# UPDATE_FLAGS: denemede başka bir sunucu (win/update.c).
clang --target=x86_64-pc-windows-msvc -O1 -ffreestanding -fno-stack-protector ${UPDATE_FLAGS:-} -c win/update.c -o "$w/update.obj"
# Exe özelliklerindeki sürüm main.iyi'deki VERSION'dan gelir.
v=$(sed -n 's/^VERSION = "\(.*\)"$/\1/p' main.iyi)
cp -r win "$w/win"
sed -i "s/SURUM_SAYI/${v//./,},0/; s/SURUM_METIN/$v/" "$w/win/app.rc"
(cd "$w/win" && llvm-rc /fo "$w/app.res" app.rc)
# C++ istisna işlevleri, Windows 10 ve 11'in parçası olan C çalışma ortamından.
printf 'LIBRARY ucrtbase.dll\nEXPORTS\n  _CxxThrowException\n  __CxxFrameHandler3\n' > "$w/eh.def"
llvm-dlltool -m i386:x86-64 -d "$w/eh.def" -l "$w/eh.lib"
libs=("$w/eh.lib")
for l in kernel32 user32 gdi32 advapi32 comctl32 comdlg32 shell32 iphlpapi winhttp ws2_32 winmm; do
  libs+=("/usr/x86_64-w64-mingw32/lib/lib$l.a")
done
lld-link /nologo /nodefaultlib /subsystem:windows /entry:mainCRTStartup /stack:0x800000 /opt:ref /opt:icf \
  /dynamicbase /nxcompat /highentropyva "$w/app.obj" "$w/start.obj" "$w/update.obj" "$w/app.res" "${libs[@]}" "/out:$out"
