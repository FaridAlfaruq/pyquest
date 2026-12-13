# PyQuest Interactive Roadmap (Level 3, AI 1, AI 2)

Dokumen ini adalah **sumber kebenaran bersama** untuk semua agent (Claude Code, Antigravity, dan lainnya) yang mengembangkan PyQuest agar Level 3, AI 1, dan AI 2 lebih interaktif. Target pemain: **murid usia 10-14 tahun**.

Bahasa: penjelasan dalam Bahasa Indonesia; nama kode, ID, dan **semua teks di dalam game tetap Bahasa Inggris sederhana**.

---

## 1. Cara Pakai Dokumen Ini (wajib dibaca agent)

1. Baca `AGENTS.md` lalu dokumen ini sampai habis sebelum mengubah kode.
2. Ambil **task teratas yang belum dicentang** di fase aktif (fase dengan nomor terkecil yang belum selesai). Jangan mengerjakan dua fase sekaligus.
3. Kerjakan satu task per sesi. Jika task terlalu besar, pecah menjadi sub-task (`F1.1a`, `F1.1b`) di bawah task induknya.
4. Jalankan tes (lihat §6). Jangan klaim lulus tanpa benar-benar menjalankannya setelah edit terakhir.
5. Centang checkbox task (`- [x]`) dan tambahkan satu baris di **Progress Log** (§8).
6. Keputusan desain baru (mengganti tema, NPC, mekanik) wajib dicatat di **Decision Log** (§7). Jangan mengubah keputusan lama secara diam-diam.
7. Aturan user tetap berlaku: minta izin sebelum membuat/menghapus file di luar task, sebelum menambah dependency, dan sebelum git commit/push.

---

## 2. Kondisi Saat Ini (hasil observasi 2026-12-13)

Temuan dari menjalankan game di browser dan membaca kode:

- **Dunia sama di semua level.** Level 1, 2, 3, AI 1, dan AI 2 memakai 4 zona dan 6 NPC yang sama persis, di posisi yang sama (`ZONE_SCENES` di `world_map.js`). Yang berbeda hanya teks soal dan visual panel kanan (`task_stage.js`).
- **NPC tidak cocok dengan materi.** Contoh: soal MediaPipe Hand Landmark (AI 2) diberikan oleh NPC Bakery/Eco-Farm.
- **Tanpa dialog.** Tekan E langsung membuka modal soal; tidak ada percakapan sebelum soal atau reaksi NPC sesudahnya.
- **Dunia tidak bereaksi.** `world_state` hanya dipakai untuk efek Level 1 (gerbang terbuka, membawa barang). Menyelesaikan soal Level 3/AI tidak mengubah apa pun di desa.
- **Tidak ada urutan.** Semua quest bisa dibuka dari panel Quests sejak 0 XP (status "OPEN"), bertentangan dengan prioritas #1 di `AGENTS.md` ("prevent unearned progression") dan menghilangkan alasan menjelajah.
- **Bug kecil.** Saat pindah Lv 3 → AI 1, panel Quests sudah berjudul "AI 1" tapi masih menampilkan daftar Level 3 selama NumPy loading.

### Peta file penting

| Area | File | Simbol yang dipakai ulang |
|---|---|---|
| Dunia & NPC | `games/pyquest/web/world_map.js` | `NPC_META`, `ZONE_SCENES`, `getResolvedZoneNpcs`, `findNearestNpcInZone`, `isPointBlockedInZone` |
| Sprite pixel (data string per frame) | `games/pyquest/web/sprites.js` | `SPRITE_DEFS`, `validateSprites`, `drawSprite` |
| Tes sprite | `tests/js/sprites.test.mjs` | — |
| Render dunia & event animasi | `games/pyquest/web/renderer.js`, `games/pyquest/web/pixel_art.js` | `PyQuestRenderer`, `getZoneYEntities` |
| Panel visual soal | `games/pyquest/web/task_stage.js` | `TaskStageVisualizer` |
| UI, level switch, panel quest | `games/pyquest/web/app.js` | `renderNpcQuestTabs` (filter quest berdasarkan `npc_id`) |
| Runtime Python di browser | `games/pyquest/web/pyodide_worker.js` | daftar file Python yang dimuat |
| Definisi quest | `games/pyquest/src/level3_quests.py`, `ai1_quests.py`, `ai2_quests.py` | `QuestDefinition` (`games/pyquest/src/quests.py`) |
| Engine | `games/pyquest/src/engine.py` | `PyQuestEngine.list_quests`, `submit`, `_serialize_quest`, `_build_animations` |
| Progres & XP | `games/shared/progression.py` | `PlayerProgress.record_completion`, `world_state` |
| Sandbox kode siswa | `games/shared/sandbox.py` | `execute_user_code`, `call_user_function` |
| Spesifikasi kurikulum | `docs/pyquest_level3_spec.md`, `docs/pyquest_ai1_spec.md`, `docs/pyquest_ai2_spec.md` | — |

### Menjalankan game secara lokal

Game membaca file Python dari `py/` relatif terhadap halaman. Susun bundle seperti `tools/build_web_dist.py` (isi `games/pyquest/web/*`, `assets/processed`, dan file `.py` ke `py/games/...`), lalu:

```powershell
python -m http.server 8765 --bind 127.0.0.1
```

Buka `http://127.0.0.1:8765/index.html`. Catatan: `tools/build_web_dist.py` **menghapus dan membuat ulang `dist/`**; untuk uji coba, salin ke folder temp saja.

---

## 3. Tema Dunia per Level

**Prinsip:**
- Peta dasar dan collision zona tetap dipakai ulang. Tiap level menimpa NPC, properti, papan nama, dan suasana lewat data (`LEVEL_THEMES`), bukan peta baru.
- 6 NPC lama tetap tinggal di desa sebagai **warga** (small talk, petunjuk). **NPC tamu** per level memegang quest level itu.
- Cerita harus terasa dekat dengan kehidupan murid 10-14 tahun: sekolah, jajanan, hewan peliharaan, game, festival, filter kamera.

| Level | Tema & cerita | Kenapa dekat dengan murid |
|---|---|---|
| **Level 3 – "School Maker Fair"** | Sekolah mengadakan pameran karya. Cobe membangun robot pet dan mini-game untuk stan pameran. Final: mini-game Player & Coin dimainkan di Robot Testing Arena. | Pameran sekolah, hewan peliharaan, membuat game sendiri |
| **AI 1 – "The Missing Snack Mystery"** | Roti di Bakery hilang setiap malam. Klub sains membuat Smart Camera selangkah demi selangkah: klasifikasi → NumPy → OpenCV → deteksi objek. Pelakunya gagak iseng bernama **Kiko** yang menimbun roti di sarangnya (bukan warga, tidak jahat, akhirnya berteman). | Cerita detektif, CCTV sekolah, jajanan |
| **AI 2 – "Night AR Festival"** | Festival malam sekolah. Cobe membuat filter AR (hidung babi, topeng naga, api naga) dan pertunjukan yang dikendalikan gerakan tangan. Suasana default dusk/night dengan lampion. | Filter kamera seperti di aplikasi foto, festival, pertunjukan |

### NPC tamu

Semua hewan lucu dengan nama Inggris. Sprite baru dibuat sebagai data pixel di `SPRITE_DEFS` (format sama dengan NPC yang ada).

| Level | Zone 1 | Zone 2 | Zone 3 | Zone 4 |
|---|---|---|---|---|
| Level 3 | **Beaver Builder** – class, `__init__`, objek, `super()` | **Hamster Chef-Coder** – `math`, `random`, import widget | **Parrot Designer** – widget UI, canvas, hit-test | **Turtle Judge** – ujian & boss MiniGame Arena |
| AI 1 | **Meerkat Detective** – classifier, train/test, OOP robot | **Robo-Hedgehog "Bit"** – NumPy grid, crop/resize, blur & mask | **Bat Night-Vision** – grayscale/Canny, color mask, face detection | **Badger Guard** – MobileNetSSD, video tally, SmartCamera exam |
| AI 2 | **Firefly Tracker** – threshold/contour, centroid, tracker class | **Gecko Painter** – MediaPipe hand, virtual painter, frame masking | **Chameleon Mask-Maker** – face mesh, pig nose, dragon mask | **Dragon Kid "Ember"** – mouth/eye openness, dragon fire, ARFilterStudio exam |

Tambahan: **Kiko the Crow** muncul di Zone 4 AI 1 setelah SmartCamera Final Exam selesai.

Pemetaan quest → NPC mengikuti `zone=1..4` yang sudah ada di file quest. Mode Normal dan Hard memakai NPC yang sama.

---

## 4. Guardrails (wajib untuk semua agent)

**Bahasa & keterbacaan (usia 10-14)**
- Semua teks di dalam game dalam Bahasa Inggris sederhana. Kalimat paling banyak 15 kata. Dialog paling banyak 3 baris per giliran.
- Istilah teknis dijelaskan sekali dengan contoh sehari-hari (misal: "A class is a blueprint, like a cookie cutter.").

**Nada**
- NPC ramah dan suportif. Pesan gagal menyemangati dan spesifik ("Almost! Check your loop on line 3.").
- Tidak ada kekerasan, adegan menakutkan, penjahat manusia, atau merek/aplikasi nyata.

**Privasi kamera**
- Live Cam selalu opt-in, diproses lokal di browser, tidak pernah disimpan atau diunggah.
- Setiap quest harus bisa diselesaikan tanpa kamera (memakai simulator).

**Integritas pembelajaran (`AGENTS.md` §2 dan §4)**
- Fitur baru tidak boleh memberi XP tanpa lewat validator.
- Setiap mekanik validasi/progres baru wajib punya tes: solusi valid, solusi salah, syntax error, bypass loop/function (hardcode output), dan tidak ada double-XP saat replay.
- Reward kosmetik (properti dunia, robot pet, ID tracker) tidak pernah menambah XP.

**Aset**
- Jangan ubah `assets/raw`. Sprite baru dibuat sebagai data pixel di `sprites.js`. Skala selalu nearest-neighbor.

**Arsitektur**
- Engine, validator, dan UI tetap terpisah; logika progres harus bisa dites tanpa browser.
- Tema level bersifat data-driven (`LEVEL_THEMES`), bukan `if (level === ...)` yang tersebar di banyak file.
- Level 1 dan Level 2 tidak boleh berubah perilakunya kecuali task menyebutkannya.

---

## 5. Fase & Task

### Fase 0 – Persiapan
- [x] **F0.1** Perbaiki panel Quests yang menampilkan daftar level sebelumnya saat ganti level / NumPy loading (`web/app.js`).
- [x] **F0.2** (Opsional, hanya dengan izin user) commit pekerjaan AI 1/AI 2 yang belum di-commit sebelum mulai Fase 1.

### Fase 1 – Fondasi dunia per level
- [x] **F1.1** Tambah `LEVEL_THEMES[level][zone]` di `world_map.js`. Implementasi: `setActiveLevel(level)` (dipanggil di `applyModeUi`) + `getZoneScene(zone, level = activeLevel)` menggabungkan scene dasar dengan overlay tema (array ditambahkan, key lain diganti). Semua pemanggil lama (renderer, pixel_art, collision, NPC) otomatis ikut tema. Saat ini overlay baru berisi `name` per zona; NPC tamu diisi di F1.2.
- [x] **F1.2** Sprite dan entri `NPC_META` untuk 12 NPC tamu + Kiko. Harus lulus `validateSprites` dan `tests/js/sprites.test.mjs`. Tambahkan NPC tamu sebagai `npcs: [{ id, x, y }]` di `LEVEL_THEMES` (posisi di jalur, tidak menumpuk dengan warga).
- [x] **F1.3** Ganti `npc_id` quest Level 3 / AI 1 / AI 2 (Normal dan Hard) ke NPC tamu. Sesuaikan tes Python yang memeriksa `npc_id`. Setelah task ini, giliran **warga lama** di Level 3/AI 1/AI 2 yang tidak memegang quest: mereka menampilkan penanda hijau dan tombol E tidak membuka apa pun. Selesaikan di F1.4 (dialog small talk untuk warga).
- [x] **F1.4** Sistem dialog: field opsional `dialogue_intro` (tuple of str) dan `dialogue_done` (str) di `QuestDefinition`, default kosong supaya Level 1/2 tidak berubah. Diserialisasi di `engine._serialize_quest`. `app.js` menampilkan kotak dialog berpotret NPC sebelum modal soal, dan satu baris reaksi setelah lulus. Bisa dilewati dengan Space/Enter/klik.
- [x] **F1.5** Properti tema per level di `pixel_art.js` (stan pameran Level 3, tiang CCTV AI 1, lampion AI 2) beserta collision di `solidRects` tema. Pastikan jalur dan portal tetap bisa dilewati. **Perhatian:** `PyQuestRenderer` membangun `terrainByZone` dan `grassByZone` sekali di constructor memakai scene dasar; bangun ulang saat level berganti jika tema menambah `solidRects`/properti. *(Selesai: properti digambar per frame di `getZoneYEntities` dan collision dibaca live lewat `isPointBlockedInZone`, jadi terrain tidak perlu dibangun ulang. Tema yang mengubah **jalur/tanah** tetap perlu rebuild.)*

### Fase 2 – Cerita, kunci zona, dunia bereaksi
- [x] **F2.1** Kunci zona: zona N terbuka setelah semua quest zona N-1 di level/mode itu selesai. Dihitung di `engine.list_quests` (field `unlocked`) dan **ditegakkan di `engine.submit`** (quest terkunci ditolak, 0 XP). NPC dengan quest terkunci memakai tanda "!" abu-abu dan dialog "Come back after you help ...". Tes headless untuk submit quest terkunci, lalu terbuka setelah zona sebelumnya selesai, dan tanpa double-XP.
- [x] **F2.2** Alur cerita per level lewat `story` dan dialog (Maker Fair, Snack Mystery, AR Festival), termasuk cutscene singkat di akhir tiap level.
- [x] **F2.3** Dunia bereaksi lewat `world_state`: stan pameran terisi (Level 3), CCTV menyala per zona yang selesai (AI 1), lampion menyala (AI 2). Murni kosmetik.

### Fase 3 – "Kodemu menggerakkan dunia"
- [ ] **F3.1** Mekanisme `world_probe` di worker: setelah quest lulus, fungsi/class siswa dijalankan ulang lewat `games/shared/sandbox.py` (batas langkah sama dengan validator) memakai data dari dunia. Hanya untuk visual, tidak memberi XP, dibatasi frekuensinya (misal paling sering sekali per 500 ms), dan aman jika kode siswa error (fallback diam-diam).
- [ ] **F3.2** Level 3: objek `Robot` buatan siswa muncul sebagai robot pet yang berjalan di desa dengan nameplate dari atributnya.
- [ ] **F3.3** AI 1: fungsi detector/`iou`/`nms` buatan siswa menggambar bounding box di atas hewan pada tampilan CCTV.
- [ ] **F3.4** AI 2: `EuclideanDistTracker` buatan siswa memberi ID pada ayam/bebek yang bergerak di Zone 4.

### Fase 4 – Ekstra (setelah Fase 1-3 stabil)
- [ ] **F4.1** Item kamera (AI 1): tekan C untuk memotret zona → diperkecil menjadi array NumPy → dipakai sebagai input soal OpenCV.
- [ ] **F4.2** Boss Level 3 bisa dimainkan memakai class `Player`/`Coin` buatan siswa.
- [ ] **F4.3** Bug Critters: makhluk "bug" membawa potongan kode rusak sebagai side quest debugging. XP kecil, hanya bisa diklaim sekali.
- [ ] **F4.4** Codex: kartu konsep yang terbuka setiap kali quest selesai.

---

## 6. Definition of Done per Task

- Perubahan kode selesai dan Level 1/2 tetap berperilaku sama.
- Jika ada file di `games/pyquest/web/` atau `src/*.py` yang berubah, naikkan versi cache **di semua tempat sekaligus** (`?v=N` di `index.html` dan semua import JS, `manifest.json?v=N`, serta `ASSET_VERSION` di `pyodide_worker.js`). Menaikkan sebagian saja membuat modul yang sama dimuat dua kali. Cek dengan: `grep -rn "v=N" games/pyquest/web` (versi lama harus 0 hasil).
- Tes relevan dijalankan setelah edit terakhir dan lulus:

```powershell
python -m pytest tests -q
```

```powershell
node tests/js/sprites.test.mjs
```

- Dicek di browser lokal (§2) untuk level yang terdampak, tanpa error di console.
- Checkbox task dicentang dan Progress Log diisi.

---

## 7. Decision Log

| Tanggal | Keputusan | Alasan |
|---|---|---|
| 2026-12-13 | Teks game tetap Bahasa Inggris sederhana | Konsisten dengan teks dan kode yang sudah ada |
| 2026-12-13 | Roadmap disimpan di `docs/` + pointer di `AGENTS.md` | Agar Claude dan Antigravity membaca sumber yang sama |
| 2026-12-13 | NPC lama menjadi warga; NPC tamu per level memegang quest | Dunia terasa baru tanpa membuang karakter lama |
| 2026-12-13 | Peta zona dipakai ulang; tema lewat data `LEVEL_THEMES` | Perubahan kecil, collision tidak perlu dibuat ulang |
| 2026-12-13 | Pelaku AI 1 adalah gagak iseng Kiko, bukan warga | Cerita ramah anak, tidak ada penjahat |
| 2026-12-14 | Level aktif disimpan di `world_map.js` lewat `setActiveLevel`, bukan parameter `level` di tiap fungsi | Diff kecil; semua pemanggil `getZoneScene` lama tetap jalan tanpa diubah |
| 2026-12-14 | Dialog: `dialogue_intro`/`dialogue_done` per quest (Python) diutamakan; jika kosong pakai `greet`/`thanks` NPC tamu di `NPC_META`; warga tanpa quest pakai `chatter` di `LEVEL_THEMES`. Intro tampil sekali per quest/NPC per sesi | Semua level bertema langsung punya dialog tanpa menulis 104 dialog; dialog per quest diisi di F2.2 |
| 2026-12-14 | Properti tema memakai slot tetap per zona (`PROP_SLOTS` di `world_map.js`): 1 properti besar + 2 kecil, jenisnya per level; tiap properti otomatis dapat footprint collision | Data-driven, sedikit kode; tes JS menjamin properti tidak menutup jalur/portal/NPC dan semua portal & NPC tetap terjangkau |
| 2026-12-14 | Kunci zona: zona N terbuka jika **semua** quest di zona < N selesai (hanya Level 3/AI 1/AI 2). Pemain tetap boleh menjelajah/teleport ke zona terkunci; yang dikunci hanya quest-nya. `engine.submit` menolak quest terkunci **sebelum** kode dijalankan (`error_type: "ZoneLocked"`, 0 XP) | Menjaga urutan belajar tanpa mengurangi kebebasan menjelajah; aturan di engine sehingga tidak bisa dilewati lewat UI/console |
| 2026-12-14 | Cerita ditulis per **zona** (bukan per quest): intro di quest pertama zona, baris selesai di quest terakhir zona, finale (cutscene 3 baris) di quest terakhir level. Normal & Hard berbagi cerita yang sama. Teks ada di akhir `level3_quests.py`/`ai1_quests.py`/`ai2_quests.py`, dipasang lewat `apply_story` di `quests.py`. Di AI 1, Kiko disebut "snack taker" (bukan pencuri jahat) dan akhirnya bakery berbagi sisa roti | 24 beat + 3 finale cukup untuk alur yang jelas tanpa 300+ baris dialog; mudah diedit agent lain di satu tempat per level |
| 2026-12-14 | Dunia bereaksi berdasarkan **zona yang sudah selesai** (semua quest zona itu completed), dihitung di UI dari daftar quest, bukan dari `world_state` Python. Murni kosmetik: tidak ada XP, tidak ada perubahan engine. NPC bisa diberi `whenZoneCleared: true` agar muncul setelah zonanya selesai (dipakai untuk Kiko di AI 1 Zona 4) | Status selesai sudah ada di `list_quests`, jadi tidak perlu menyimpan data baru atau mengubah save; tidak bisa dipakai untuk mendapat XP |

---

## 8. Progress Log

| Tanggal | Agent | Task | File diubah | Tes | Catatan |
|---|---|---|---|---|---|
| 2026-12-13 | Claude Code | Roadmap | `docs/pyquest_interactive_roadmap.md`, `AGENTS.md` | Tidak perlu (hanya dokumen) | Roadmap awal dibuat setelah observasi game di browser |
| 2026-12-13 | Claude Code | F0.1 | `games/pyquest/web/app.js` | pytest 249 passed; `sprites.test.mjs` OK; dicek di browser (Lv3 → AI 1) | Selama ganti level: `workerReady=false`, Run nonaktif, panel "Loading quests...". Balasan `quest`/`result` dari level lama diabaikan; `result` disimpan ke key level lama (mencegah progres AI tertimpa). Jika ganti level gagal, UI kembali ke level sebelumnya. Belum diuji di browser: Run tepat sebelum ganti level, dan jalur error. |
| 2026-12-13 | Claude Code | F0.1 (cache) | `index.html`, `app.js`, `renderer.js`, `pixel_art.js`, `task_stage.js`, `pyodide_worker.js` | pytest 249 passed; `sprites.test.mjs` OK; di browser semua modul dimuat `?v=15` tanpa paksa refresh | Versi cache dinaikkan `14` → `15` di 19 tempat (termasuk `ASSET_VERSION`). |
| 2026-12-14 | Claude Code | F1.1 | `web/world_map.js`, `web/app.js`, `tests/js/sprites.test.mjs`, versi cache `v=16` (6 file web) | pytest 249 passed; `sprites.test.mjs` OK (+ `WORLD_THEMES_OK`); dicek di browser Lv 2 (nama asli) dan AI 1 (nama tema di HUD, panel Quests, tombol teleport) | Tes tema ditambahkan ke `sprites.test.mjs` karena hanya file itu yang dijalankan CI. |
| 2026-12-14 | Claude Code | F1.2 | `web/sprites.js` (13 sprite tamu), `web/world_map.js` (`NPC_META` + `npcs` di `LEVEL_THEMES`), `tests/js/sprites.test.mjs`, versi cache `v=17` | pytest 249 passed; `sprites.test.mjs` OK (30 sprite, cek posisi tamu); dicek di browser AI 1 Z1 (Meerkat) dan AI 2 Z3 (Chameleon) | Sprite dibuat dari setengah kiri yang dicerminkan + override asimetris; frame 2 = kepala turun 1px (napas). ID sprite: `npc_beaver_builder`, `npc_hamster_coder`, `npc_parrot_designer`, `npc_turtle_judge`, `npc_meerkat_detective`, `npc_robo_hedgehog`, `npc_bat_nightvision`, `npc_badger_guard`, `npc_firefly_tracker`, `npc_gecko_painter`, `npc_chameleon_maskmaker`, `npc_dragon_ember`, `npc_crow_kiko`. Kiko belum ditempatkan (muncul setelah ujian akhir AI 1, mekanik F2). |
| 2026-12-14 | Claude Code | F1.3 | `src/level3_quests.py`, `src/ai1_quests.py`, `src/ai2_quests.py` (104 `npc_id`, 23 nama di `story`), `tests/test_pyquest_engine.py`, versi cache `v=18` | pytest 250 passed (+1 tes `test_themed_levels_assign_each_zone_to_its_guest_npc`); `sprites.test.mjs` OK; dicek di browser AI 1: Cobe berjalan ke Meerkat, E membuka modal dengan potret/nama/4 task | Pemetaan zona → NPC tamu di tes Python harus sama dengan `LEVEL_THEMES` di `world_map.js`. Nama NPC lama di `story` diganti nama tamu; penulisan ulang cerita tetap di F2.2. |
| 2026-12-14 | Claude Code | F1.4 | `src/quests.py`, `src/engine.py`, `web/world_map.js` (greet/thanks/chatter), `web/app.js`, `web/index.html`, `web/styles.css`, `tests/test_pyquest_engine.py` (+2 tes), `tests/js/sprites.test.mjs`, versi cache `v=19` | pytest 252 passed; `sprites.test.mjs` OK; dicek di browser: AI 1 Meerkat 2 baris dialog → soal, reaksi setelah lulus, obrolan Calico Cat, replay tidak menambah XP, Level 2 tetap langsung membuka soal | Tes guardrail otomatis: dialog maks 3 baris & 15 kata (Python + JS). `dialogue_intro`/`dialogue_done` di semua quest masih kosong (diisi F2.2). |
| 2026-12-14 | Claude Code | F1.5 | `web/pixel_art.js` (`drawThemeProp`: maker_stall, flag_pole, clue_board, cctv_pole, mask_booth, lantern_post), `web/world_map.js` (`PROP_SLOTS`, `themeProps`), `tests/js/sprites.test.mjs`, versi cache `v=20` | pytest 252 passed; `sprites.test.mjs` OK (tes baru: footprint tidak menimpa jalur/bangunan/portal/NPC + flood-fill keterjangkauan; uji mutasi properti di jalan → tes gagal seperti seharusnya); dicek di browser: L3 stan + bendera, AI 1 papan petunjuk + CCTV berkedip, AI 2 malam booth topeng + lampion menyala | Rumput hias (`grassByZone`) dibuat sekali tanpa tahu properti, jadi bisa tertutup properti (hanya kosmetik). Level 1/2 tanpa properti. |
| 2026-12-14 | Claude Code | F2.1 | `src/engine.py` (`_locked_by_zone`, field `locked_by_zone` di `list_quests`/`_serialize_quest`, penegakan di `submit`), `web/app.js` (quest terkunci di panel + dialog NPC terkunci), `web/renderer.js` + `web/pixel_art.js` ("!" abu-abu diam), `web/styles.css`, `tests/test_pyquest_engine.py` (+5 tes, tes `l3n15` disesuaikan), versi cache `v=21` | pytest 257 passed; `sprites.test.mjs` OK; dicek di browser AI 1: Zona 2-4 di panel Quests abu-abu dengan label "Zone 1 first" dan tidak bisa diklik, Bit menampilkan "!" abu-abu dan dialog "My quests open after Zone 1." | Tes mencakup: kode benar di zona terkunci ditolak 0 XP, syntax error tidak dijalankan, zona terbuka bertahap, kode salah/hardcode di zona terbuka tetap gagal, tidak ada double XP setelah terbuka, Level 1/2 tanpa kunci. Alur membuka zona belum dicoba manual di browser (butuh menyelesaikan semua quest Zona 1). Save lama yang sudah menyelesaikan quest zona lanjut tetap tersimpan. |
| 2026-12-14 | Claude Code | F2.2 | `src/quests.py` (`dialogue_finale`, `apply_story`), `src/level3_quests.py`, `src/ai1_quests.py`, `src/ai2_quests.py` (story beats + finale), `src/engine.py` (serialisasi finale; `dialogue_intro` ikut di `list_quests`), `web/app.js` (cutscene setelah drawer ditutup, label "Hooray!"), `tests/test_pyquest_engine.py` (+1 tes cerita, guardrail diperluas ke finale), versi cache `v=22` | pytest 258 passed; `sprites.test.mjs` OK; dicek di browser AI 1: intro cerita Zona 1 Meerkat, ujian akhir `ai1n16` lulus → baris selesai Badger → tutup drawer → cutscene 3 baris Kiko → tombol "Hooray!" | Bug F1.4 ikut diperbaiki: `list_quests` tidak membawa `dialogue_intro`, jadi intro per quest tidak pernah tampil. Finale hanya muncul saat `first_clear` (replay tidak memicu ulang; dicek lewat kode, belum di browser). Kiko belum muncul sebagai sprite di dunia (F2.3). |
| 2026-12-14 | Claude Code | F2.3 | `web/world_map.js` (`setClearedZones`, `isZoneCleared`, filter `whenZoneCleared`, Kiko + obrolannya di AI 1 Zona 4), `web/pixel_art.js` (properti menyala/terisi saat zona selesai), `web/app.js` (hitung zona selesai dari daftar quest, reset saat ganti level), `tests/js/sprites.test.mjs` (tes kemunculan Kiko), versi cache `v=23` | pytest 258 passed; `sprites.test.mjs` OK; dicek di browser: AI 1 (16/16 selesai) papan petunjuk berisi foto, CCTV berkedip, Kiko muncul dan bisa diajak bicara; AI 2 (0 selesai) malam: lampion abu-abu tidak menyala, booth tanpa topeng | Sebelum zona selesai: stan kosong tanpa robot, tiang bendera tanpa bendera, papan petunjuk kosong, LED CCTV mati, lampion padam, booth tanpa topeng. Belum dilihat di browser: momen tepat saat zona berubah jadi selesai (hanya lewat kode; daftar quest dikirim ulang setelah tiap submit). |
| 2026-12-14 | Claude Code | F0.2 | Semua perubahan F0.1–F2.3 + file AI 1/AI 2 yang belum di-commit | pytest 258 passed; `sprites.test.mjs` OK (dijalankan sebelum commit) | Commit ke `main` atas izin user; belum di-push. |
