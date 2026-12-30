import streamlit as st, requests, re, base64, json
from datetime import date
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

def bukak(j):
    x = requests.get("https://hidrologi.bbws-bsolo.net/assets/js/xhr-security.js").text
    kh = re.search(r"DEFAULT_KEY_HEX\s*=\s*'([0-9a-f]+)'", x).group(1)
    dec = Cipher(algorithms.AES(bytes.fromhex(kh)), modes.CBC(base64.b64decode(j["iv"]))).decryptor()
    pt = dec.update(base64.b64decode(j["data"])) + dec.finalize()
    return json.loads(pt[:-pt[-1]])

st.title("Curah Hujan Tuban - Bojonegoro")
tgl = st.date_input("Tanggal", date.today())
j = requests.get(f"https://hidrologi.bbws-bsolo.net/curahhujan/curahhujan/{tgl}").json()
data = bukak(j)
data = [a for a in data if "TUBAN" in a["pos"]["lokasi"] or "BOJONEGORO" in a["pos"]["lokasi"]]
data.sort(key=lambda a: float(a["total"]), reverse=True)

for a in data:
    st.write(f"**{a['total']} mm** - {a['pos']['nama']} | {a['pos']['lokasi']}")

pilih = st.selectbox("Delok per jam", data, format_func=lambda a: a["pos"]["nama"])
g = requests.post("https://hidrologi.bbws-bsolo.net/curahhujan/grafikjam", data={"id": pilih["pos"]["id"], "tanggal": str(tgl)}).json()
gj = bukak(g)
st.bar_chart({jam: v["y"] for jam, v in zip(gj["data"]["kategori"], gj["data"]["nilai"])})
