# 👻 HantuInbox

**Kotak surat berantu buat bug bounty hunter.** Kiroween 2026, kategori **Frankenstein**.

## Masalahnya

Hunter nungguin 10+ program bounty sekaligus. Verdict datang sebagai email
biasa: ACK kelihatan seperti penolakan, pemberitahuan duplikat nyamar jadi
ucapan terima kasih, permintaan KYC ngendon belum dibaca sampai tenggat
bayaran lewat. Satu balasan bahkan sempat kelewat karena query pantauannya
tidak mencakup pengirimnya.

HantuInbox memastikan tidak ada verdict yang kelewat lagi.

## Cara kerja (Frankenstein: dijahit dari 4 teknologi)

```
Gmail (read-only) ──> triage engine ──> verdict ──┬──> Telegram digest (suara hantu)
                                                   └──> web dashboard
```

1. **Gmail API** (scope `gmail.readonly`, tidak pernah mengubah mailbox)
   mengambil balasan vendor.
2. **Triage engine** (`app/triage.py`, stdlib Python saja) mengklasifikasi
   tiap email: `ack`, `duplicate`, `accepted`, `reward`, `kyc_request`,
   `needs_info`, `rejected`, `marketing`, `unknown` — lengkap dengan aturan
   yang memutuskannya, jadi tiap label bisa dijelaskan.
3. **Ekstraksi** otomatis: nama program, nominal bounty, nomor tiket, tenggat.
4. **Telegram digest** (`app/digest.py`): satu pesan harian dengan suara
   hantu. Duplikat diratapi ("boo, keduluan orang"), reward dirayakan, KYC
   ditagih sebelum tenggat.
5. **Web dashboard** (`web/index.html`): satu halaman statis, tema seram,
   maskot hantu CSS, badge verdict, chip tenggat. Tanpa build step.

## Bukti nyata

Classifier dites dengan email vendor asli (dipersingkat): ACK Ticko
27 Nov 2026, duplikat VeSync 27 Nov 2026, duplikat Survicate 27 Nov 2026,
auto-ack Brilliant Directories tiket #604355, plus satu edge case sintetis
(accept + reward + KYC dalam satu email — KYC harus menang).

```bash
python3 tests/test_triage.py   # 6/6 fixtures passed
```

## Cara pakai

```bash
# mode demo (tanpa Gmail, pakai fixtures)
python3 tests/test_triage.py
python3 -m http.server -d web 8000   # buka http://localhost:8000

# mode live (butuh OAuth Gmail read-only)
pip install -r requirements.txt
python3 app/run.py   # fetch -> triage -> digest + web/data.json
```

## Cara Kiro dipakai

Proyek ini dibangun dengan workflow spec-driven Kiro: `requirements.md`,
`design.md`, dan `tasks.md` di `.kiro/specs/hantu-inbox/` ditulis dulu,
baru kode ditulis mengikuti spec itu. Steering docs di `.kiro/steering/`
mengunci produk (hantu yang membantu, bukan menakuti), teknologi
(stdlib-first, Gmail read-only, tiap verdict harus bisa dijelaskan), dan
struktur repo. Folder `.kiro/` adalah bagian dari submission dan tidak
pernah masuk `.gitignore`.

## Lisensi

MIT. Dibangun untuk Kiroween 2026.
