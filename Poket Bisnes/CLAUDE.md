# Poket Bisnes Video Kit

Repo ni untuk hasilkan video tutorial pendek (TikTok / Reels / Shorts) bagi **Poket Bisnes** (poketbisnes.com), app cashflow & invoice untuk usahawan mikro Malaysia. Pemilik: Coach Syahril (Ril), Speedofis99 Academy.

Video dibina dengan **HyperFrames** (HTML + GSAP dirender jadi MP4), guna footage screen recording phone dari `Raw/` dan voiceover AI Bahasa Melayu.

## Baca dulu sebelum mula

1. `docs/style-guide.md`: rupa, warna, font, animasi, struktur video (ikut video dalam `Reference/`)
2. `docs/video-scripts.md`: skrip 5 video, scene demi scene, siap teks on-screen
3. `docs/raw-footage-map.md`: timestamp potongan dalam video raw
4. `docs/transcript.md`: transkrip penuh video raw dan reference

## Struktur folder

```
Poket Bisnes/
├── CLAUDE.md
├── docs/                 # brief, skrip, style guide, transkrip
├── Raw/                  # screen recording asal (JANGAN edit / overwrite)
├── Reference/            # video contoh style (JANGAN edit)
├── assets/
│   ├── voice/            # voiceover MP3 per video (01-cashflow.mp3, ...)
│   ├── music/            # muzik latar lo-fi (royalty free)
│   ├── sfx/              # pop, whoosh, click, ding
│   └── brand/            # logo Poket Bisnes, mockup iPhone (PNG/SVG)
├── videos/
│   ├── 01-cashflow/      # satu projek HyperFrames per video
│   ├── 02-invoice/
│   ├── 03-laporan/
│   ├── 04-homescreen/
│   └── 05-teaser/
└── Edited/               # MP4 siap render (output akhir)
```

## Setup (sekali je)

Keperluan: Node.js 22+, FFmpeg, Google Chrome.

```bash
npx skills add heygen-com/hyperframes   # skill rasmi HyperFrames
npx skills add greensock/gsap-skills    # skill animasi GSAP
pip install edge-tts                    # voiceover AI BM
```

Projek baru per video:

```bash
cd videos
npx hyperframes init 02-invoice
cd 02-invoice
npx hyperframes preview                 # preview live dalam browser
npx hyperframes render -o ../../Edited/02-invoice.mp4
```

## Workflow per video

1. **Voiceover dulu.** Ambil teks VO dari `docs/video-scripts.md`, generate MP3 ke `assets/voice/`. Timing visual ikut panjang audio.
2. **Timestamp perkataan.** Dapatkan word-level timing VO (contoh: `faster-whisper` dengan `word_timestamps=True`) supaya teks pop-up muncul tepat pada perkataan yang disebut.
3. **Potong footage.** Guna ffmpeg ikut `docs/raw-footage-map.md`, simpan klip dalam folder projek video tu (`videos/0X-.../media/`). Jangan sentuh fail dalam `Raw/`.
4. **Bina komposisi** HyperFrames ikut `docs/style-guide.md`.
5. **Lint & preview**: `npx hyperframes lint`, kemudian `preview`. Semak teks tak terkeluar frame dan tak bertindih dengan mockup.
6. **Render** ke `Edited/0X-nama.mp4` (1080x1920, 30fps).
7. Tunjuk pada Ril untuk review sebelum render video seterusnya.

## Voiceover

Keputusan suara **belum muktamad**. Default sementara:

```bash
edge-tts --voice ms-MY-OsmanNeural --rate=+8% --file vo.txt --write-media assets/voice/02-invoice.mp3
```

Pilihan lain: `ms-MY-YasminNeural` (perempuan), atau ElevenLabs (clone suara Ril). Kalau Ril tukar keputusan, kemas kini bahagian ni.

## Peraturan

- Bahasa on-screen & VO: **Bahasa Melayu santai**, kata ganti **"anda"** (bukan "ko" / "korang").
- Jangan claim "percuma sepenuhnya". Fakta betul: **boleh mula percuma untuk bisnes kecil; pakej berbayar untuk guna heavy.**
- Data dalam footage ialah data dummy. Kalau ada nama pelanggan sebenar atau nombor telefon kelihatan, blur.
- Jangan commit fail video besar ke git (lihat `.gitignore`). Raw, Reference, Edited dan assets audio duduk dalam OneDrive je.
- Jangan guna simbol em dash dalam teks on-screen.
- Satu video siap dulu, Ril approve, baru sambung yang lain. Video pertama yang dibuat: **02-invoice** (untuk lock style).
