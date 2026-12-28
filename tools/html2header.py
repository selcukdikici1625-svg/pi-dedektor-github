# Uygulama HTML'ini firmware'e gömmek için app_html.h üretir.
# Kullanım: python tools/html2header.py
import pathlib
root = pathlib.Path(__file__).resolve().parent.parent
html = (root / "app" / "dedektor_app.html").read_text(encoding="utf-8")
assert ")rawhtml\"" not in html
out = root / "firmware" / "PI_Dedektor" / "app_html.h"
out.write_text('#pragma once\n#include <pgmspace.h>\nconst char APP_HTML[] PROGMEM = R"rawhtml(' + html + ')rawhtml";\n', encoding="utf-8")
print("yazildi:", out, len(html.encode()), "bayt")
