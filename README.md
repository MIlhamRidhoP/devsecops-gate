# devsecops-gate

[![Uji mandiri](https://github.com/MIlhamRidhoP/devsecops-gate/actions/workflows/uji-mandiri.yml/badge.svg?branch=main)](https://github.com/MIlhamRidhoP/devsecops-gate/actions/workflows/uji-mandiri.yml)

Reusable workflow GitHub Actions yang memindai kode, secret, dependency, dan container, lalu
menggagalkan pull request yang membawa celah. Tidak perlu secret, akun tambahan, atau server.

## Cara kerja

```mermaid
flowchart LR
  PR[Pull request] --> SAST[Kode: Semgrep]
  PR --> SECRET[Secret: Gitleaks]
  PR --> DEP[Dependency: Trivy]
  PR --> IMG[Dockerfile dan image: Trivy]
  SAST --> G{Gerbang}
  SECRET --> G
  DEP --> G
  IMG --> G
  G -->|0 temuan di atas ambang| OK[Boleh digabung]
  G -->|Ada temuan| NO[Tertahan]
  G -->|Pemindaian tidak selesai| NO
```

## Memasang

Simpan sebagai `.github/workflows/keamanan.yml` di repo Anda, dan ganti `<SHA>` dengan SHA commit
lengkap dari repo ini:

```yaml
name: Keamanan
on: pull_request
permissions: {}
jobs:
  pindai:
    permissions:
      contents: read
    uses: MIlhamRidhoP/devsecops-gate/.github/workflows/pindai.yml@<SHA>
    with:
      dockerfile: Dockerfile   # hapus baris ini kalau tidak ada container
```

Agar pull request benar-benar tertahan, jadikan check `pindai / Gerbang` sebagai required status check
di pengaturan branch. Pada GitHub Free, fitur itu hanya tersedia di repo publik.

## Yang dipindai

| Tahap | Alat | Gagal bila |
| --- | --- | --- |
| SAST | Semgrep | Ada temuan keamanan tingkat ERROR dengan keyakinan MEDIUM atau HIGH |
| Secret | Gitleaks | Ada satu secret pun di riwayat git |
| Dependency | Trivy | Ada CVE HIGH atau CRITICAL yang sudah punya perbaikan |
| Dockerfile | Trivy | Ada salah konfigurasi HIGH atau CRITICAL |
| Image | Trivy | Ada CVE HIGH atau CRITICAL yang sudah punya perbaikan |

Pemindaian yang tidak selesai selalu menggagalkan run, juga dalam mode `lapor`. Alat yang rusak tidak
pernah dianggap lulus.

## Input

| Input | Bawaan | Arti |
| --- | --- | --- |
| `folder` | `.` | Folder yang dipindai |
| `dockerfile` | kosong | Path Dockerfile. Kosong berarti pemindaian container dilewati |
| `konteks` | sama dengan `folder` | Konteks build image |
| `aturan-semgrep` | `python javascript typescript java go php ruby` | Folder aturan di [semgrep-rules](https://github.com/semgrep/semgrep-rules) |
| `mode` | `gerbang` | `lapor` menampilkan temuan tanpa menggagalkan run |
| `unggah-laporan` | `false` | Simpan laporan rinci sebagai artifact selama 14 hari |

Di repo publik, artifact dan Job Summary bisa dilihat orang lain. Nilai secret selalu disamarkan, tetapi
lokasinya tetap tertulis.

## Pengecualian

Tulis alasan pada setiap pengecualian, dan beri tanggal kedaluwarsa bila bisa.

- **CVE dan Dockerfile:** `.trivyignore.yaml` di akar repo, dengan `expired_at` dan `statement`.
- **Secret palsu:** fingerprint di `.gitleaksignore`.
- **SAST:** komentar `nosemgrep: <id-aturan>` di baris yang bersangkutan.

Pengecualian ikut masuk ke pull request, jadi peninjau perlu memeriksanya seperti kode lain.

## Bukti bahwa pemindainya bekerja

`contoh/rentan` berisi enam celah yang ditanam, dan `contoh/bersih` adalah aplikasi yang sama setelah
diperbaiki. Workflow `uji-mandiri.yml` memindai keduanya di setiap pull request dan setiap minggu. Run itu
gagal bila ada tahap yang tidak menangkap celah di versi rentan, atau menemukan sesuatu di versi bersih.

Hasil [run di `main` pada 29 Desember 2026](https://github.com/MIlhamRidhoP/devsecops-gate/actions/runs/52488985585), selesai dalam 96 detik:

| Tahap | Rentan | Bersih |
| --- | --- | --- |
| SAST | 2 | 0 |
| Secret | 1 | 0 |
| Dependency | 2 | 0 |
| Dockerfile | 1 | 0 |
| Image | 44 | 0 |

[PR 1](https://github.com/MIlhamRidhoP/devsecops-gate/pull/1) sengaja membawa celah dan dibiarkan terbuka: check-nya merah dan GitHub menolak menggabungkannya.

## Batasan

- Tidak menguji aplikasi yang sedang berjalan (DAST) dan tidak mencari celah logika bisnis.
- Pemindaian secret mengikuti riwayat branch yang diuji, bukan semua branch.
- CVE yang belum punya perbaikan tidak ditampilkan.
- Dependency hanya diperiksa bila tercatat di berkas yang dikenali Trivy, misalnya `requirements.txt` atau
  `package-lock.json`. Tanpa berkas itu, ringkasan menulis "Tidak ada daftar dependency", bukan "Lulus".
- Temuan Semgrep berkeyakinan LOW ditampilkan untuk ditinjau, tetapi tidak memblokir.
- Temuan image bisa muncul tanpa perubahan kode, karena basis data CVE diperbarui setiap hari.

## Keamanan pipeline ini sendiri

Semua action dipin ke SHA commit dan semua alat ke digest image. Job pemindaian hanya memegang
`contents: read`, dan job gerbang tidak memegang izin apa pun. Workflow diperiksa dengan Zizmor.

## Lisensi

MIT. Aturan Semgrep punya [lisensi sendiri](https://semgrep.dev/legal/rules-license), diunduh saat run dan
tidak disertakan di repo ini.
