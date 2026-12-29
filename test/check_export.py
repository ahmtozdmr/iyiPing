# iyi run test/export_test.iyi | python3 test/check_export.py   (openpyxl gerekir)
import io, sys, zipfile, openpyxl

x, csv, html, tsv = [bytes(map(int, l.split())) for l in sys.stdin.read().split("\n")[:4]]
want = [("Host adı", "ms"), ("00123", 4), ('a&b <ş;">', None), ("1-2", 15)]
assert zipfile.ZipFile(io.BytesIO(x)).testzip() is None
sheet = openpyxl.load_workbook(io.BytesIO(x)).active
assert list(sheet.values) == want, list(sheet.values)
assert sheet["A2"].number_format == "@"
assert csv.decode("utf-8-sig") == 'Host adı;ms\r\n00123;4\r\n"a&b <ş;"">";\r\n1-2;15\r\n', csv
at = dict(l.split(":") for l in html.decode().split("\r\n")[1:5])
body = html[int(at["StartHTML"]):int(at["EndHTML"])]
piece = html[int(at["StartFragment"]):int(at["EndFragment"])].decode()
assert body.startswith(b"<html>") and body.endswith(b"</html>") and int(at["EndHTML"]) == len(html)
assert piece.startswith("<table>") and piece.endswith("</table>"), piece
assert "<td style=\"mso-number-format:'\\@'\">00123</td><td>4</td>" in piece
assert tsv.decode().split("\r\n")[1] == "00123\t4"
print("export ok")
