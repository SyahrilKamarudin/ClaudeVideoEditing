# Style Guide

Rujukan: `Reference/ssstik.io_1796263134178.mp4` (67s). Struktur & gaya animasi ikut reference; warna aksen tukar ke hijau Poket Bisnes.

## Format

- 1080 x 1920 (9:16), 30fps, MP4 H.264 + AAC
- Panjang: 30 hingga 60 saat
- Faceless: voiceover + mockup phone + teks kinetik

## Warna

| Guna | Hex | Nota |
|---|---|---|
| Aksen utama (keyword, butang, badge) | `#009140` | hijau Poket Bisnes (diambil dari UI app) |
| Aksen kedua (duit keluar / masalah) | `#D92D3A` | merah, guna jarang |
| Background cerah | `#F6F8F3` | krim kehijauan, ada lengkung besar samar di belakang |
| Background gelap | `#0F1A14` | hijau hampir hitam, dengan glow radial hijau lembut di tengah |
| Teks atas cerah | `#1A1A1A` | |
| Teks atas gelap | `#FFFFFF` | |

Scene bertukar ganti antara background cerah dan gelap (macam reference).

## Tipografi

- Font: **Poppins** (Google Fonts). Biasa 600, keyword 800.
- Headline duduk di sepertiga atas skrin, tengah.
- Setiap baris ada **satu keyword** yang lebih besar (lebih kurang 1.6x), bold 800, warna `#009140`, dan sedikit text-shadow/glow.
- Teks muncul **perkataan demi perkataan** ikut VO (word timestamps). Keyword masuk dengan blur-in + scale 0.9 → 1.0.
- Maksimum 2 baris, lebih kurang 6 perkataan sebaris.

## Mockup phone

- Frame iPhone moden (bucu bulat, dynamic island), tengah skrin, lebar lebih kurang 46% kanvas.
- Footage raw (592x1280) dimasukkan dalam skrin mockup. **Crop status bar + address bar Chrome** (lebih kurang 130px atas footage; semak & laraskan) supaya nampak macam app native. Kecuali video 04-homescreen, yang memang perlu tunjuk menu Chrome.
- Shadow lembut di bawah phone; glow hijau samar di belakang (untuk background gelap).
- Animasi masuk: slide up 40px + fade, 0.5s, ease `power3.out`. Phone kadang zoom perlahan (1.0 → 1.04) sepanjang scene.
- Bila perlu tunjuk butang kecil, buat **zoom-in** ke kawasan butang + bulatan highlight hijau berdenyut.

## Elemen grafik

- **Badge nombor step**: bulatan hijau `#009140` dengan nombor putih, di bucu kiri atas mockup. Pop-in dengan bounce.
- **Sparkle/bintang 4 bucu** kecil, hijau atau putih, berkelip di sekeliling phone (2 hingga 3 biji).
- **Kad checklist** (macam "Arahan untuk Claude" dalam reference): kad putih bucu bulat, item ditanda satu-satu dengan ikon ✓ hijau. Guna untuk senarai feature.
- **Watermark** bawah tengah: `poketbisnes.com`, putih/kelabu, 60% opacity, saiz kecil.

## Struktur video

1. **Hook (0 hingga 3s)**: ayat kejutan, teks besar, phone muncul. Wajib ada pattern interrupt.
2. **Masalah (3 hingga 8s)**: kaitkan dengan kesakitan usahawan (buku 555, Excel, lupa hutang).
3. **Langkah 1, 2, 3...**: setiap langkah = badge nombor + klip footage + teks keyword.
4. **Payoff**: tunjuk hasil (PDF invoice, laporan, ikon di homescreen).
5. **CTA (5 hingga 7s terakhir)**: background hijau penuh (gradient `#009140` → `#00702F`), kad komen putih animasi: komen "**POKET**" ditaip masuk, hati merah terapung. Teks: "Komen **POKET** untuk link & tutorial penuh!"

## Audio

- VO: kuat & jelas, -14 LUFS akhir.
- Muzik: lo-fi / chill upbeat, -28 hingga -24 dB bawah VO (ducking).
- SFX: `pop` setiap keyword/badge muncul, `whoosh` setiap tukar scene, `click` bila tekan butang dalam footage, `ding` pada payoff.

## Pacing

- Tukar visual setiap 2 hingga 4 saat. Jangan biar skrin statik lebih 4 saat.
- Potong semua bahagian loading, scroll lambat, dan salah tekan dalam footage. Boleh speed up 1.5x hingga 2x untuk bahagian isi borang.
