# Flow Buat Video Tutorial dengan Claude Code

## Fasa 0: Setup (sekali je)
1. **Buat repo GitHub** (private), install **Claude GitHub App** pada repo tu.
2. **Buka Claude Code** (app / claude.ai/code), sambung repo.
3. **Folder asas**: `Raw/`, `Reference/`, `Edited/`, `docs/`, `assets/` (Claude boleh buatkan).
4. **ElevenLabs** (pakej Starter): buat API key dengan permission Text to Speech, Voices, Speech to Text, Voice Isolator. Masukkan ikut borang secret environment, jangan paste dalam chat.
5. **CLAUDE.md**: peraturan brand (bahasa, kata ganti, claim yang dibenarkan, warna, CTA keyword). Minta Claude draft, kau semak.

## Fasa 1: Bahan
6. **Rakam skrin raw**: guna data dummy, satu flow tanpa tergesa-gesa, tunjuk setiap butang dengan jelas.
7. **Pilih 1 video reference** yang gaya dia kau suka.
8. Upload kedua-dua ke `Raw/` dan `Reference/`.

## Fasa 2: Faham & Rancang (Claude buat, kau semak)
9. Minta Claude **transkrip raw + reference**, buat **peta footage** (timestamp setiap skrin) dan **style guide** dari reference.
10. Minta **skrip rakaman** per video: sasaran durasi, hook 3 saat pertama, CTA keyword. Ubah ikut gaya kau cakap.

## Fasa 3: Suara
11. **Rakam ikut skrip**: satu fail, bilik senyap, berhenti 1-2 saat antara ayat. Salah? Ulang ayat tu je, jangan stop.
12. **Upload audio** dalam chat (atau `assets/voice/raw/`).
    Malas rakam? Guna **clone suara** kau (ElevenLabs), Claude generate terus dari skrip.

## Fasa 4: Edit (Claude buat sepenuhnya)
13. Bersihkan audio, transkrip setiap perkataan, buang take salah / "aa" / senyap panjang.
14. Potong footage ikut ayat, crop status bar, **blur data sensitif**.
15. Bina scene HyperFrames: teks keluar ikut perkataan, mockup phone, highlight butang, SFX, CTA.
16. Check, snapshot, render 1080x1920 ke `Edited/`.

## Fasa 5: Review
17. Tonton dan bagi komen **spesifik**: "scene 5, teks lambat sikit", "tukar hook".
18. Approve, kemudian video seterusnya guna style yang sama (makin laju).

## Tips
- **Video pertama = lock style.** Lepas approve, video lain tinggal tukar skrip dan suara.
- **CTA keyword mesti sama** dengan yang kau sebut dalam rakaman dan auto-reply komen.
- **Jangan commit fail besar** (MP4, audio) ke git. Simpan dalam OneDrive / Drive.
- Satu sesi Claude untuk satu batch video. Kalau ada keputusan baru (suara, gaya, peraturan), minta Claude update CLAUDE.md supaya sesi akan datang ikut.
