# Build log — news-image-20261203 v2 rescue

Built: Sat 5 Dec 2026 ~05:30–06:05 WIB (deadline 07:00 WIB).
Builder: rescue-v2 subagent. Parent handles GitHub repo, bundle, kit check, submit.

## Freshness statement

**Saya tidak membaca main.py v1, dan tidak meng-copy file apa pun dari v1.**
Renderer `main.py` ditulis sepenuhnya dari nol di workdir baru
`~/workspace/makefun-newsimage-20261203-v2/`. Satu-satunya file v1 yang
dibaca adalah `research-2026-12-03.md` (fakta berita, bukan kode), dan
layout + copy ditulis ulang sendiri. File prompt ditulis sendiri
(`prompt-news-20261203-v2.txt`).

## Output

- `entry.png`: 1024x1024, **196.279 byte**
- sha256: `d542b795644c7e104d066c6fe0b2b39e32698ed5f9f9bd55067f7a42c78855ae`

## Content

- 50 cerita, nomor 1–50 unik, masing-masing 1x: 4 hero + 12 brief + 34 one-liner.
- Tally region (terverifikasi programatik dari data renderer):
  Europe 7, Middle East 5, Asia 5, Americas 12, Africa 10, Oceania 4,
  Global 7 — total 50, cocok dengan tally di gambar.
- 16 drawn scenes: 4 hero pictograms + 12 ikon brief (digambar dengan
  primitif PIL, bukan foto). Peta dunia bernomor 16 tempat, timeline UTC
  6 entri (03:18–evening), date check "3 December 2026".
- Hero: tanker kena ranjau di Hormuz; Rusia hantam mal Kyiv (4 tewas);
  Senat AS loloskan Epstein Files Transparency Act II (unanimous,
  House 419-4); NSA warning AI vs enkripsi + Bitcoin -14% ke ~$52.000.

## QA (semua lolos)

- `check_oneliners()`: lebar one-liner terpanjang 319,6 px dari 468 px
  yang diizinkan — semua 34 tepat satu baris.
- Gap-row ink scan (bukti tanpa-overlap antar-baris one-liner):
  jarak minimum antar-baris berurutan **5 px**, 34 baris x 2 kolom,
  tidak ada overlap.
- Determinisme: 2 render berurutan byte-identik (sha256 sama), dan
  render ulang setelah perbaikan juga stabil.
- Visual QA (parent-verified dari fresh view):
  - Full page: layout koran rapi, semua seksi terbaca.
  - Heroes: headline tidak lagi overlap body (defect v1-render awal
    sudah diperbaiki: headline digeser ke y=198, body ke y=230).
  - Map + stats: date-check note masuk penuh dalam kotak (defect awal
    sudah diperbaiki: tally pitch 12, note 2 baris muat).
  - Small stories: 12 baris rapi, ikon terbaca, tanpa overlap.
  - One-liners kiri + kanan: semua satu baris, tanpa overlap.
- Code review singkat: satu file, stdlib + PIL saja, tanpa network,
  tanpa timestamp di gambar; assert gagal sebelum menulis file bila
  ada wrap berlebih; `wrap()` greedy dengan lebar terukur; tidak ada
  dependensi di luar font sistem DejaVu/Liberation.

## Defect yang ditemukan & diperbaiki selama build

1. Hero body v1 draft wrap 5 baris (assert) → body dipersingkat.
2. Headline hero 2 baris overlap body (visual) → posisi headline/body digeser.
3. Scene Kyiv meluber dari kotak (ValueError) → koordinat ditulis ulang.
4. Scene crypto: garis sirkuit keluar kotak (visual) → dipindah ke dalam.
5. Date-check note meluber keluar kotak stats + menabrak label timeline
   (visual + assert) → tally dipadatkan, assert overflow ditambahkan.
6. Marker peta Amerika Utara & Eropa bertumpuk (visual) → posisi di-nudge.
7. Gap-row scan awal gagal pada descender J/Q/koma (bukan overlap) →
   scan diganti bukti pemisahan bbox antar-baris (min gap 5 px).

Tidak ada defect render yang tersisa; tidak ada yang ditutupi.

## Files

- `main.py` — renderer (stdlib + PIL)
- `entry.png` — output 1024x1024
- `prompt-news-20261203-v2.txt` — file prompt (ditulis sendiri)
- `README.md` — 3 live make.fun badges (owner fuziolee, repo
  news-image-20261203-v2)
- `owner.json` — wallet 8nurF6515xFWaxppqWqfvZNhArQzvTTR3LyHZCJ5QLcS
- `LICENSE` — MIT pendek
- `build-log.md` — file ini

## Git

Repo lokal di-init di workdir; commit pertama:
"One day of world news, one picture - 3 December 2026 (v2 rescue)".
Belum push — parent yang membuat repo GitHub fuziolee/news-image-20261203-v2
dan submit.
