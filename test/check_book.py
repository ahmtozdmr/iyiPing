# Farklı düzenlerde Excel dosyaları üretir, boyatır ve karşılaştırır: yalnız IP hücrelerinin
# zemini değişmiş olmalı.   python3 test/check_book.py DERLENMIS_book_test   (openpyxl ister)
import datetime, os, re, subprocess, sys, tempfile, zipfile
import openpyxl
from openpyxl.comments import Comment
from openpyxl.formatting.rule import CellIsRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Protection, Side
from openpyxl.worksheet.table import Table

GREEN, RED = "FF92D050", "FFFF7C80"
UP, DOWN = "10.0.0.1,10.0.0.2,192.168.1.5", "10.0.0.3,172.16.4.9"
folder = tempfile.mkdtemp()

def path(name): return os.path.join(folder, name)

def run(source, expect, picked="", clear="", amber=""):
    done = path("boyali-" + os.path.basename(source))
    said = subprocess.run([sys.argv[1], source, done, UP, DOWN, picked, clear, amber], capture_output=True, text=True).stdout.strip().split("\n")
    assert not said[0].startswith("HATA"), (source, said)
    a, b = openpyxl.load_workbook(source, rich_text=True), openpyxl.load_workbook(done, rich_text=True)
    assert a.sheetnames == b.sheetnames
    got = {}
    for one, two in zip(a, b):
        assert one.dimensions == two.dimensions and one.merged_cells == two.merged_cells
        assert {k: (v.width, v.hidden) for k, v in one.column_dimensions.items()} == {k: (v.width, v.hidden) for k, v in two.column_dimensions.items()}
        for row in one.iter_rows():
            for x in row:
                y = two[x.coordinate]
                assert x.value == y.value, (x.coordinate, x.value, y.value)
                for what in ("font", "border", "alignment", "protection", "number_format"):
                    assert repr(getattr(x, what)) == repr(getattr(y, what)), (x.coordinate, what)
                if repr(x.fill) != repr(y.fill):
                    got[f"{one.title}!{x.coordinate}"] = {GREEN: "yeşil", RED: "kırmızı", "FFFFC000": "turuncu", "00000000": "silindi"}[y.fill.fgColor.rgb]
    assert got == expect, (source, got)
    # Boyanan sayfalar ve styles.xml dışındaki her parça bayt bayt aynı.
    p, q = zipfile.ZipFile(source), zipfile.ZipFile(done)
    assert q.testzip() is None and p.namelist() == q.namelist()
    for name in p.namelist():
        if "worksheets/sheet" not in name and not name.endswith("styles.xml"):
            assert p.read(name) == q.read(name), name
    return said

# 1: biçimli, dağınık, iki sayfalı, yan yana IP'ler.
w = openpyxl.Workbook()
s = w.active
s.title = "Şube listesi"
s["A1"] = "Rapor"; s.merge_cells("A1:D1")
s.append(["Sıra", "Birincil", "Şehir", "Yedek", "Hostname", "Tarih"])
s.append([1, "10.0.0.1", "Ankara", "10.0.0.3", "ank-1", datetime.date(2026, 1, 2)])
s.append([2, "10.0.0.2", "İzmir", "172.16.4.9", "izm-1", None])
s.append([3, "gw: 192.168.1.5/24", "Van", "10.0.0.1 / 10.0.0.3", "van-1", None])
s.append([4, "10.9.9.9", "Muş", "10.0.0.0/24", "mus-1", "=1+1"])
s["B3"].font = Font(bold=True, color="FF0000FF"); s["B3"].alignment = Alignment(horizontal="center", wrap_text=True)
s["B3"].border = Border(left=Side(style="thin")); s["B3"].protection = Protection(locked=False)
s["D3"].fill = PatternFill("solid", fgColor="FFFFFF00"); s["C3"].fill = PatternFill("solid", fgColor="FFFFFF00")
s["B4"].comment = Comment("not", "x"); s.freeze_panes = "A3"; s.column_dimensions["B"].width = 33
s.auto_filter.ref = "A2:F6"; s.conditional_formatting.add("A3:A6", CellIsRule(operator="greaterThan", formula=["2"], font=Font(bold=True)))
t = w.create_sheet("İkinci")
t["C7"] = "10.0.0.2"; t["A1"] = "boş"
w.create_sheet("IPsiz")["A1"] = "yok"
w.save(path("bicimli.xlsx"))
said = run(path("bicimli.xlsx"), {
    "Şube listesi!B3": "yeşil", "Şube listesi!B4": "yeşil", "Şube listesi!B5": "yeşil",
    "Şube listesi!D3": "kırmızı", "Şube listesi!D4": "kırmızı", "Şube listesi!D5": "kırmızı", "İkinci!C7": "yeşil"})
assert said == ["Şube listesi / B: Birincil: 4 4 +", "Şube listesi / D: Yedek: 3 3 +", "İkinci / C: 1 1 +", "ank-1|10.0.0.1", "ank-1|10.0.0.3", "izm-1|10.0.0.2", "izm-1|172.16.4.9", "van-1|192.168.1.5", "mus-1|10.9.9.9", "= 4 3 1"], said

# 2: tablo (Ctrl+T), başlıksız ad.
w = openpyxl.Workbook(); s = w.active
for r in (["Ürün", "Adres"], ["Kapı & kasa", "10.0.0.1"], ["Depo", "10.0.0.3"]): s.append(r)
s.add_table(Table(displayName="T1", ref="A1:B3")); w.save(path("tablo.xlsx"))
assert run(path("tablo.xlsx"), {"Sheet!B2": "yeşil", "Sheet!B3": "kırmızı"})[1] == "Kapı & kasa|10.0.0.1"

# Eski renkler: IP'li satırlarda silinir, başlıkta kalır.
s0 = {"Şube listesi!B3": "yeşil", "Şube listesi!B4": "yeşil", "Şube listesi!B5": "yeşil", "Şube listesi!C3": "silindi", "Şube listesi!D3": "silindi"}
w = openpyxl.load_workbook(path("bicimli.xlsx")); w.active["B2"].fill = PatternFill("solid", fgColor="FF1F4E78"); w.save(path("renkli.xlsx"))
run(path("renkli.xlsx"), s0, "100", "sil")

# Tekrar eden sütunlar: gateway ve maske dışarıda, iki kez geçen cihaz içeride.
w = openpyxl.Workbook(); s = w.active
rows = [["Bina", "Merkez", f"10.0.0.{k}", "255.255.255.0", "10.0.0.2"] for k in (1, 3, 9, 1)]
for k, r in enumerate(rows): r[0] = f"cihaz {k}"; s.append([r[1], r[0]] + r[2:])
w.save(path("gateway.xlsx"))
said = run(path("gateway.xlsx"), {"Sheet!C1": "yeşil", "Sheet!C2": "kırmızı", "Sheet!C4": "yeşil"})
assert said == ["C: 4 3 +", "E: 4 1 -", "cihaz 0|10.0.0.1", "cihaz 1|10.0.0.3", "cihaz 2|10.0.0.9", "= 2 1 1"], said
run(path("gateway.xlsx"), {f"Sheet!E{k}": "yeşil" for k in (1, 2, 3, 4)}, "01")

# Olası sorunlu: turuncu; aynı hücrede erişilemeyen varsa kırmızı.
w = openpyxl.Workbook(); s = w.active
for r in ("10.0.0.1", "10.0.0.7", "10.0.0.7 / 10.0.0.1", "10.0.0.7 / 10.0.0.3"): s.append([r])
w.save(path("turuncu.xlsx"))
run(path("turuncu.xlsx"), {"Sheet!A1": "yeşil", "Sheet!A2": "turuncu", "Sheet!A3": "turuncu", "Sheet!A4": "kırmızı"}, amber="10.0.0.7")

# 3: xlsxwriter: hücre içi yazı, formülün sonucu, biçimli yazı, resim yerine başka parça.
try:
    import xlsxwriter
    for inline in (False, True):
        name = path(f"yazar-{inline}.xlsx")
        w = xlsxwriter.Workbook(name, {"constant_memory": inline}); s = w.add_worksheet("A")
        bold = w.add_format({"bold": True})
        s.write_rich_string(0, 1, "10.0.", bold, "0.1"); s.write_formula(1, 1, '="10.0.0."&3', None, "10.0.0.3")
        s.write_string(2, 1, "a<b> 10.0.0.2"); s.write_url(3, 1, "http://192.168.1.5/x")
        c = w.add_chart({"type": "line"}); c.add_series({"values": "=A!$A$1:$A$3"})
        if not inline: s.insert_chart("F2", c)
        w.close()
        run(name, {"A!B1": "yeşil", "A!B2": "kırmızı", "A!B3": "yeşil", "A!B4": "yeşil"})
except ImportError:
    print("xlsxwriter yok, atlandı")

# 4: etiketleri ön ekli dosya (bazı raporlama programları böyle yazar).
p = zipfile.ZipFile(path("tablo.xlsx")); q = zipfile.ZipFile(path("onekli.xlsx"), "w")
for name in p.namelist():
    body = p.read(name).decode()
    if name.endswith(("sheet1.xml", "styles.xml", "sharedStrings.xml")):
        body = re.sub(r"<(/?)(?=[a-zA-Z])", r"<\1x:", body).replace('xmlns="http://schemas.openxmlformats.org/spreadsheetml', 'xmlns:x="http://schemas.openxmlformats.org/spreadsheetml')
    q.writestr(name, body)
q.close()
run(path("onekli.xlsx"), {"Sheet!B2": "yeşil", "Sheet!B3": "kırmızı"})

# 5: LibreOffice'in yazdığı dosya.
try:
    os.mkdir(path("lo"))
    subprocess.run(["soffice", "--headless", "--convert-to", "xlsx", "--outdir", path("lo"), path("bicimli.xlsx")], check=True, capture_output=True, timeout=100)
    got = run(path("lo/bicimli.xlsx"), {
        "Şube listesi!B3": "yeşil", "Şube listesi!B4": "yeşil", "Şube listesi!B5": "yeşil",
        "Şube listesi!D3": "kırmızı", "Şube listesi!D4": "kırmızı", "Şube listesi!D5": "kırmızı", "İkinci!C7": "yeşil"})
except FileNotFoundError:
    print("soffice yok, atlandı")

# 6: Excel olmayanlar.
for name, body in (("eski.xlsx", b"\xd0\xcf\x11\xe0" + bytes(600)), ("bos.xlsx", b""), ("metin.xlsx", b"10.0.0.1"), ("yarim.xlsx", open(path("bicimli.xlsx"), "rb").read()[:3000])):
    open(path(name), "wb").write(body)
    r = subprocess.run([sys.argv[1], path(name), path("x"), UP, DOWN], capture_output=True, text=True)
    assert r.returncode == 0 and r.stdout.startswith("HATA"), (name, r)
q = zipfile.ZipFile(path("zip.xlsx"), "w"); q.writestr("a.txt", "x"); q.close()
assert subprocess.run([sys.argv[1], path("zip.xlsx"), path("x"), UP, DOWN], capture_output=True, text=True).stdout.startswith("HATA")
print("book ok", folder)
