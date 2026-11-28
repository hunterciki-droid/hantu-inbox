"""HantuInbox Telegram digest — one ghost-voiced message per run.

One line per verdict, ending with the one action per item. The ghost mourns
duplicates, celebrates rewards, and nags about KYC deadlines.
"""

VERDICT_LINES = {
    "duplicate": "Boo, keduluan orang. {program} bilang laporan ini duplikat.",
    "kyc_request": "Hantu nagih: {program} minta KYC sebelum bayaran cair.",
    "reward": "Hore, hantu pesta! {program} kasih bounty {amount}.",
    "accepted": "{program} terima laporanmu. Tinggal tunggu kabar bayaran.",
    "needs_info": "{program} minta info tambahan. Balas sebelum mereka lupa.",
    "ack": "{program} terima laporanmu, lagi direview.",
    "rejected": "{program} menolak laporan ini.",
    "marketing": "{program} cuma kirim promosi. Hantu buang ke laci.",
    "unknown": "Surat aneh dari {program}, hantu belum paham. Cek manual.",
}

ACTIONS = {
    "duplicate": "Tutup, jangan buang waktu.",
    "kyc_request": "KYC sekarang, tenggat {deadline}.",
    "reward": "Cek dompet, lalu rayakan.",
    "accepted": "Tunggu kabar triager.",
    "needs_info": "Balas dengan info yang diminta.",
    "ack": "Tunggu kabar triager.",
    "rejected": "Catat alasannya, lanjut hunting.",
    "marketing": "Abaikan.",
    "unknown": "Baca manual.",
}


def format_digest(results, date_label: str) -> str:
    """results: list of triage dicts. Returns one Telegram message."""
    lines = [f"HantuInbox melayang masuk — {date_label}."]
    new = [r for r in results if r["verdict"] not in ("marketing",)]
    if not new:
        lines.append("Tidak ada surat penting. Hantu kembali tidur.")
        return "\n".join(lines)
    for r in new:
        verdict = r["verdict"]
        line = VERDICT_LINES[verdict].format(
            program=r["program"], amount=r.get("amount") or "")
        action = ACTIONS[verdict]
        if "{deadline}" in action:
            action = action.format(deadline=r.get("deadline") or "segera")
        extra = ""
        if r.get("ticket"):
            extra = f" Tiket #{r['ticket']}."
        if r.get("amount") and verdict not in ("reward",):
            extra += f" Nominal {r['amount']}."
        lines.append(f"• {line}{extra} {action}")
    return "\n".join(lines)
