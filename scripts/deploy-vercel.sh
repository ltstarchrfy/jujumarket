#!/bin/bash
# =============================================================
# deploy-vercel.sh — Deploy JUJU MARKET langsung ke Vercel
#
# Pemakaian:
#   1. Simpan token di file .env.vercel di root project:
#        VERCEL_TOKEN=xxxxxxxxxxxxxxxxxxxxxxxxxx
#      (token dibuat di vercel.com → Settings → Tokens)
#   2. Jalankan:
#        bash scripts/deploy-vercel.sh          # build + deploy produksi
#        bash scripts/deploy-vercel.sh status   # cek status situs saja
#
# Catatan: kalau akun sedang paused (kuota habis), deploy akan
# ditolak Vercel — cek dengan mode `status` dulu.
# =============================================================
set -e
ROOT="/home/z/my-project"
cd "$ROOT"

# --- Muat token (kalau ada) ---
if [ -f "$ROOT/.env.vercel" ]; then
  # shellcheck disable=SC1091
  source "$ROOT/.env.vercel"
fi

MODE="${1:-deploy}"

# --- Mode status: cek situs tanpa deploy (tidak butuh token) ---
if [ "$MODE" = "status" ]; then
  CODE=$(curl -s -o /dev/null -w '%{http_code}' --max-time 15 https://jujumarket.vercel.app)
  if [ "$CODE" = "200" ]; then
    echo "✅ Situs ONLINE (HTTP 200)"
  elif [ "$CODE" = "402" ]; then
    echo "⛔ Situs PAUSED (HTTP 402 — kuota habis / akun di-pause Vercel)"
  else
    echo "⚠️  Situs balik HTTP $CODE"
  fi
  exit 0
fi

# --- Token wajib hanya untuk deploy ---
if [ -z "$VERCEL_TOKEN" ]; then
  echo "❌ VERCEL_TOKEN belum ada."
  echo "   Buat file .env.vercel berisi: VERCEL_TOKEN=token_kamu"
  echo "   Token dibuat di: vercel.com → Account Settings → Tokens"
  exit 1
fi

# --- Mode deploy ---
echo "▶️  Deploy ke produksi Vercel..."
npx --yes vercel@latest --prod --yes --token "$VERCEL_TOKEN" 2>&1 | tail -5

echo ""
echo "🔍 Verifikasi hasil deploy:"
sleep 10
CODE=$(curl -s -o /dev/null -w '%{http_code}' --max-time 15 https://jujumarket.vercel.app)
if [ "$CODE" = "200" ]; then
  echo "✅ Berhasil! Situs ONLINE (HTTP 200)"
else
  echo "⚠️  Situs balik HTTP $CODE — kalau 402, akun masih paused di dashboard."
fi
