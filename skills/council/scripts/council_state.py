#!/usr/bin/env python3
"""Council of 24: deterministic state, cooling (no domination) and living evolution. Standard library only.

EN: python council_state.py --lang en status | record --voices SCALPEL,EAR --level 2 --topic "..." | evolve --section hits --note "..."
TR: python council_state.py status | record --voices NEŞTER,KULAK --level 2 --topic "..." | evolve --section isabet --note "..."
A session ends by itself after 6 quiet hours. Records live in ~/.council-of-24 (or COUNCIL24_HOME), so plugin updates never touch them. Both languages share one state file.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import sys
import tempfile
from pathlib import Path
from typing import Any

# Windows konsollarinda UTF-8 cikti guvenligi
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

STATE_DIR = Path(os.environ.get("COUNCIL24_HOME") or Path.home() / ".council-of-24")
STATE_FILE = STATE_DIR / "council_state.json"
ARCHIVE_FILE = STATE_DIR / "evrim_arsiv.md"
EVRIM_FILE = STATE_DIR / "evrim.md"

MAX_EVRIM_LINES = 30
MAX_RECENT_TURNS = 20
SESSION_GAP_HOURS = 6  # a longer silence starts a new session

CATEGORIES: dict[str, list[str]] = {
    "ZEKA": ["MİMAR", "TERAZİ", "DENEYCİ", "SATRANÇ", "NÖBETÇİ", "ARŞİV"],
    "RUH": ["KULAK", "SİS", "DOST", "OMURGA", "KÖK", "AYNA"],
    "İÇGÜDÜ": ["ZEHİR", "KIVILCIM", "KOKU", "KUMARBAZ", "KAYA", "OYUNBOZAN"],
    "İCRA": ["NEŞTER", "TEMİZLEYİCİ", "ÇIRAK", "DİKEN", "TİLKİ", "PUSULA"],
}

ALL_VOICES: list[str] = [v for voices in CATEGORIES.values() for v in voices]
RARE_VOICES: set[str] = {"KÖK", "SİS", "TEMİZLEYİCİ"}
VOICE_TO_CATEGORY: dict[str, str] = {
    v: cat for cat, voices in CATEGORIES.items() for v in voices
}
VOICE_INDEX: dict[str, int] = {v: i for i, v in enumerate(ALL_VOICES)}

EN_NAMES: dict[str, str] = dict(
    zip(
        ALL_VOICES,
        "ARCHITECT SCALES EXPERIMENTER CHESS SENTINEL ARCHIVE EAR FOG FRIEND SPINE ROOT MIRROR "
        "VENOM SPARK SCENT GAMBLER ROCK SPOILSPORT SCALPEL CLEANER APPRENTICE THORN FOX COMPASS".split(),
    )
)
EN_CATEGORIES: dict[str, str] = {"ZEKA": "MIND", "RUH": "SOUL", "İÇGÜDÜ": "GUT", "İCRA": "HANDS"}
LANG = "tr"


def vn(voice: str) -> str:
    return EN_NAMES[voice] if LANG == "en" else voice


def cn(category: str) -> str:
    return EN_CATEGORIES[category] if LANG == "en" else category


def m(tr: str, en: str) -> str:
    return en if LANG == "en" else tr


SECTION_ALIASES: dict[str, str] = {"hits": "isabet", "noise": "gurultu", "chemistry": "kimya", "permission": "izin"}
EN_HEADINGS: dict[str, str] = {
    "## Hits & escalation lessons": "## İsabet & Eskalasyon Öğrenimleri",
    "## Noise & threshold calibration": "## Gürültü & Eşik Kalibrasyonları",
    "## Chemistry (living relations)": "## Doğan Kimya (Yaşayan İlişkiler)",
    "## Permissions (the newest line counts)": "## İzinler (en yeni satır geçerli)",
}
TR_TO_EN_HEADINGS: dict[str, str] = {v: k for k, v in EN_HEADINGS.items()}
EN_HEADER_LINES: list[str] = [
    "# Council — Living Evolution *(max 30 lines)*",
    "",
    "> **Untouchable:** the core DNA of the 24 voices and the dissenting voices' right to say the uncomfortable truth are never deleted or softened.",
]

EVRIM_SECTIONS: dict[str, str] = {
    "isabet": "## İsabet & Eskalasyon Öğrenimleri",
    "gurultu": "## Gürültü & Eşik Kalibrasyonları",
    "kimya": "## Doğan Kimya (Yaşayan İlişkiler)",
    "izin": "## İzinler (en yeni satır geçerli)",
}
SECTION_ORDER: list[str] = [
    EVRIM_SECTIONS["isabet"],
    EVRIM_SECTIONS["gurultu"],
    EVRIM_SECTIONS["kimya"],
    EVRIM_SECTIONS["izin"],
]

EVRIM_HEADER_LINES: list[str] = [
    "# Konsey — Yaşayan Evrim *(Maks 30 Satır)*",
    "",
    "> **Dokunulmazlık:** 24 sesin çekirdek DNA'sı ve muhalif seslerin rahatsız edici gerçeği söyleme hakkı asla silinmez veya törpülenmez.",
]

_TR_FOLD = str.maketrans(
    {
        "İ": "I",
        "I": "I",
        "ı": "I",
        "i": "I",
        "Ş": "S",
        "ş": "S",
        "Ğ": "G",
        "ğ": "G",
        "Ü": "U",
        "ü": "U",
        "Ö": "O",
        "ö": "O",
        "Ç": "C",
        "ç": "C",
    }
)


def fold_tr(text: str) -> str:
    return text.strip().translate(_TR_FOLD).upper()


VOICE_ALIASES: dict[str, str] = {fold_tr(v): v for v in ALL_VOICES}
VOICE_ALIASES.update({fold_tr(e): v for v, e in EN_NAMES.items()})


def normalize_voices(raw: str) -> list[str]:
    tokens = [t.strip() for t in raw.split(",") if t.strip()]
    if not tokens:
        raise ValueError(m("En az bir ses belirtilmelidir (--voices).", "Name at least one voice (--voices)."))
    resolved: list[str] = []
    unknown: list[str] = []
    seen: set[str] = set()
    for tok in tokens:
        canon = VOICE_ALIASES.get(fold_tr(tok))
        if canon is None:
            unknown.append(tok)
        elif canon not in seen:
            seen.add(canon)
            resolved.append(canon)
    if unknown:
        raise ValueError(
            m("Tanınmayan ses ad(lar)ı", "Unknown voice name(s)") + f": {', '.join(unknown)}. "
            + m("Geçerli 24 ses", "The 24 voices") + f": {', '.join(vn(v) for v in ALL_VOICES)}"
        )
    return resolved


def default_state() -> dict[str, Any]:
    return {
        "version": 1,
        "session_turn": 0,
        "total_turns": 0,
        "session_counts": {},
        "total_counts": {},
        "last_seen_session_turn": {},
        "recent_turns": [],
    }


def atomic_write_text(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(
        dir=str(path.parent), prefix=f".{path.name}.", suffix=".tmp"
    )
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(content)
        os.replace(tmp_name, path)
    except Exception:
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        raise


def load_state() -> dict[str, Any]:
    if not STATE_FILE.exists():
        return default_state()
    data = json.loads(STATE_FILE.read_text(encoding="utf-8"))
    base = default_state()
    base.update(data)
    try:
        last = dt.datetime.fromisoformat(base["recent_turns"][-1]["ts"])
        if dt.datetime.now().astimezone() - last > dt.timedelta(hours=SESSION_GAP_HOURS):
            clear_session(base)
    except (IndexError, KeyError, ValueError):
        pass
    return base


def clear_session(state: dict[str, Any]) -> None:
    state["session_turn"] = 0
    state["session_counts"] = {}
    state["last_seen_session_turn"] = {}
    state["recent_turns"] = []


def save_state(state: dict[str, Any]) -> None:
    atomic_write_text(
        STATE_FILE,
        json.dumps(state, ensure_ascii=False, indent=2) + "\n",
    )


def now_iso() -> str:
    return dt.datetime.now().astimezone().isoformat(timespec="seconds")


def today_str() -> str:
    return dt.date.today().isoformat()


def cmd_record(args: argparse.Namespace) -> int:
    voices = normalize_voices(args.voices)
    if args.level < 0 or args.level > 3:
        raise ValueError(m("--level 0 ile 3 arasında olmalıdır.", "--level must be between 0 and 3."))
    topic = " ".join(args.topic.split()) if args.topic else ""

    state = load_state()
    state["session_turn"] = int(state["session_turn"]) + 1
    state["total_turns"] = int(state["total_turns"]) + 1
    turn_no = state["session_turn"]

    for v in voices:
        state["session_counts"][v] = int(state["session_counts"].get(v, 0)) + 1
        state["total_counts"][v] = int(state["total_counts"].get(v, 0)) + 1
        state["last_seen_session_turn"][v] = turn_no

    recent = list(state.get("recent_turns", []))
    recent.append(
        {
            "turn": turn_no,
            "ts": now_iso(),
            "level": args.level,
            "voices": voices,
            "topic": topic,
        }
    )
    state["recent_turns"] = recent[-MAX_RECENT_TURNS:]
    save_state(state)

    payload = {
        "status": "recorded",
        "session_turn": turn_no,
        "total_turns": state["total_turns"],
        "level": args.level,
        "voices": [vn(v) for v in voices],
        "topic": topic,
    }
    if args.text:
        print(
            m(f"Tur #{turn_no} kaydedildi (Seviye {args.level})", f"Round #{turn_no} recorded (Level {args.level})")
            + f": {', '.join(vn(v) for v in voices)}"
            + (f" — {topic}" if topic else "")
        )
    else:
        print(json.dumps(payload, ensure_ascii=False))
    return 0


def compute_status(state: dict[str, Any], top_n: int = 6) -> dict[str, Any]:
    session_turn = int(state.get("session_turn", 0))
    session_counts: dict[str, int] = {
        k: int(v) for k, v in state.get("session_counts", {}).items()
    }
    total_counts: dict[str, int] = {
        k: int(v) for k, v in state.get("total_counts", {}).items()
    }
    last_seen: dict[str, int] = {
        k: int(v) for k, v in state.get("last_seen_session_turn", {}).items()
    }
    recent_turns: list[dict[str, Any]] = list(state.get("recent_turns", []))

    # Son 4 oturum turu
    recent4 = recent_turns[-4:]

    cooling_down: list[dict[str, Any]] = []
    for v in ALL_VOICES:
        # Ardışık konuşma serisi (streak)
        streak = 0
        for t in reversed(recent_turns):
            if v in t.get("voices", []):
                streak += 1
            else:
                break
        r4_count = sum(1 for t in recent4 if v in t.get("voices", []))
        sc = session_counts.get(v, 0)
        ls = last_seen.get(v, 0)
        reasons: list[str] = []
        if streak >= 2:
            reasons.append(m("ardisik", "in_a_row") + f"={streak}")
        if r4_count >= 3:
            reasons.append(m("son4", "last4") + f"={r4_count}/4")
        if session_turn >= 4 and sc >= 3 and (session_turn - ls) <= 1 and not reasons:
            reasons.append(m("oturum_baskin", "dominant") + f"={sc}/{session_turn}")
        if reasons:
            cooling_down.append(
                {
                    "voice": vn(v),
                    "category": cn(VOICE_TO_CATEGORY[v]),
                    "session_count": sc,
                    "reason": ", ".join(reasons),
                }
            )

    cooling_set = {VOICE_ALIASES[fold_tr(item["voice"])] for item in cooling_down}

    def rest_sort_key(v: str) -> tuple[int, int, int, int, int]:
        spoke = 1 if v in last_seen else 0
        seen_turn = last_seen.get(v, 0)
        tot = total_counts.get(v, 0)
        rare = 1 if v in RARE_VOICES else 0
        return (spoke, rare, seen_turn, tot, VOICE_INDEX[v])

    candidates = [v for v in ALL_VOICES if v not in cooling_set]
    candidates.sort(key=rest_sort_key)
    rested = [vn(v) for v in candidates[: max(1, top_n)]]

    rested_by_category: dict[str, str] = {}
    for cat, voices in CATEGORIES.items():
        cat_cands = [v for v in voices if v not in cooling_set] or list(voices)
        cat_cands.sort(key=rest_sort_key)
        rested_by_category[cn(cat)] = vn(cat_cands[0])

    category_counts = {
        cn(cat): sum(session_counts.get(v, 0) for v in voices)
        for cat, voices in CATEGORIES.items()
    }

    return {
        "session_turn": session_turn,
        "total_turns": int(state.get("total_turns", 0)),
        "cooling_down": cooling_down,
        "rested": rested,
        "rested_by_category": rested_by_category,
        "category_counts": category_counts,
    }


def cmd_status(args: argparse.Namespace) -> int:
    state = load_state()
    info = compute_status(state, top_n=args.top)
    if args.text:
        cool_str = (
            ", ".join(f"{c['voice']} ({c['reason']})" for c in info["cooling_down"])
            if info["cooling_down"]
            else m("yok", "none")
        )
        cat_str = " | ".join(
            f"{cat}:{cnt}" for cat, cnt in info["category_counts"].items()
        )
        by_cat_str = ", ".join(
            f"{cat}→{v}" for cat, v in info["rested_by_category"].items()
        )
        print(m("Oturum Turu", "Session round") + f": {info['session_turn']} (" + m("Toplam", "total") + f": {info['total_turns']})")
        print(m("Soğumada", "Cooling down") + f": {cool_str}")
        print(m("Dinlenmiş", "Rested") + f" ({args.top}): {', '.join(info['rested'])}")
        print(m("Kategori Dengesi", "Category balance") + f": {cat_str} | " + m("Kategori Önerisi", "Suggested by category") + f": {by_cat_str}")
    else:
        print(json.dumps(info, ensure_ascii=False))
    return 0


def parse_evrim(path: Path) -> tuple[list[str], dict[str, list[str]]]:
    sections: dict[str, list[str]] = {h: [] for h in SECTION_ORDER}
    if not path.exists():
        return list(m(EVRIM_HEADER_LINES, EN_HEADER_LINES)), sections

    raw_lines = path.read_text(encoding="utf-8").splitlines()
    header: list[str] = []
    current_heading: str | None = None

    for line in raw_lines:
        stripped = EN_HEADINGS.get(line.strip(), line.strip())
        if stripped in sections:
            current_heading = stripped
            continue
        if current_heading is None:
            header.append(line)
        else:
            if stripped:
                sections[current_heading].append(line.rstrip())

    while header and not header[-1].strip():
        header.pop()
    if not header:
        header = list(m(EVRIM_HEADER_LINES, EN_HEADER_LINES))
    return header, sections


def serialize_evrim(header: list[str], sections: dict[str, list[str]]) -> list[str]:
    out: list[str] = list(header)
    english = bool(header) and header[0].startswith("# Council")  # the file keeps the language it was born in
    for heading in SECTION_ORDER:
        out.append("")
        out.append(TR_TO_EN_HEADINGS[heading] if english else heading)
        out.extend(sections.get(heading, []))
    return out


_DATE_RE = re.compile(r"^- (\d{4}-\d{2}-\d{2})\b")


def extract_entry_date(line: str) -> str:
    m = _DATE_RE.match(line.strip())
    return m.group(1) if m else "9999-99-99"


def append_archive(archived: list[tuple[str, str]]) -> None:
    if not archived:
        return
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    stamp = today_str()
    if not ARCHIVE_FILE.exists():
        initial = (
            "# Council of 24 — evrim arşivi, evolution archive\n\n"
            + m("> `evrim.md` 30 satırı aşınca en eski maddeler kayıpsız buraya taşınır.", "> When `evrim.md` passes 30 lines, the oldest entries move here without loss.")
            + "\n\n"
        )
        atomic_write_text(ARCHIVE_FILE, initial)

    with ARCHIVE_FILE.open("a", encoding="utf-8", newline="\n") as fh:
        for heading, entry in archived:
            sec_label = m(heading, TR_TO_EN_HEADINGS[heading]).replace("## ", "").strip()
            fh.write(f"- [{stamp} | {sec_label}] {entry.lstrip('- ').strip()}\n")


def cmd_evolve(args: argparse.Namespace) -> int:
    sec_key = SECTION_ALIASES.get(args.section, args.section)
    if sec_key not in EVRIM_SECTIONS:
        raise ValueError(
            f"--section: {args.section}? isabet/hits, gurultu/noise, kimya/chemistry, izin/permission"
        )
    note = " ".join(args.note.split()).strip()
    if not note:
        raise ValueError(m("--note boş olamaz.", "--note cannot be empty."))

    target_heading = EVRIM_SECTIONS[sec_key]
    header, sections = parse_evrim(EVRIM_FILE)
    new_entry = f"- {today_str()}: {note}"
    sections[target_heading].append(new_entry)

    archived: list[tuple[str, str]] = []
    lines = serialize_evrim(header, sections)

    while len(lines) > MAX_EVRIM_LINES:
        # En eski satiri bul (birden fazla maddesi olan bolumleri koruyarak)
        candidates: list[tuple[int, str, int, int, str]] = []
        max_len = max((len(v) for v in sections.values()), default=0)
        for sec_idx, heading in enumerate(SECTION_ORDER):
            entries = sections[heading]
            if heading == EVRIM_SECTIONS["izin"] and len(entries) == 1:
                continue  # the valid permission line never moves to the archive
            for item_idx, entry in enumerate(entries):
                # Diger bolumlerde >=2 madde varken tek maddeli bolumu bosaltmamaya oncelik ver
                singleton_penalty = 1 if (len(entries) == 1 and max_len >= 2) else 0
                candidates.append(
                    (
                        singleton_penalty,
                        extract_entry_date(entry),
                        -len(entries),
                        item_idx,
                        heading,
                    )
                )
        if not candidates:
            break
        candidates.sort()
        _, _, _, drop_idx, drop_heading = candidates[0]
        dropped = sections[drop_heading].pop(drop_idx)
        archived.append((drop_heading, dropped))
        lines = serialize_evrim(header, sections)

    append_archive(archived)
    atomic_write_text(EVRIM_FILE, "\n".join(lines) + "\n")

    payload: dict[str, Any] = {
        "status": "evolved",
        "section": sec_key,
        "added": new_entry,
        "evrim_lines": len(lines),
        "max_lines": MAX_EVRIM_LINES,
        "archived_count": len(archived),
    }
    if archived:
        payload["archive_file"] = str(ARCHIVE_FILE)
    print(json.dumps(payload, ensure_ascii=False))
    return 0


def cmd_reset_session(args: argparse.Namespace) -> int:
    state = load_state()
    prev_turns = int(state.get("session_turn", 0))
    clear_session(state)
    save_state(state)

    payload = {
        "status": "session_reset",
        "cleared_session_turns": prev_turns,
        "preserved_total_turns": int(state.get("total_turns", 0)),
        "evrim_untouched": True,
    }
    print(json.dumps(payload, ensure_ascii=False))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="council_state.py",
        description="Council of 24: cooling, status and living evolution.",
    )
    parser.add_argument("--lang", choices=["tr", "en"], default=os.environ.get("COUNCIL24_LANG", "tr"), help="Output language / cikti dili (default: tr)")
    sub = parser.add_subparsers(dest="command", required=True)

    p_rec = sub.add_parser("record", help="Record the voices of a round / turu kaydet.")
    p_rec.add_argument(
        "--voices", required=True, help="Comma-separated: SCALPEL,EAR or NEŞTER,KULAK."
    )
    p_rec.add_argument("--level", type=int, default=2, help="Level / seviye (0-3).")
    p_rec.add_argument("--topic", default="", help="Short topic / kisa konu.")
    p_rec.add_argument("--text", action="store_true", help="Plain text output / metin cikti.")
    p_rec.set_defaults(func=cmd_record)

    p_stat = sub.add_parser("status", help="Cooling and rested voices / soguma durumu.")
    p_stat.add_argument("--text", action="store_true", help="Plain text output / metin cikti.")
    p_stat.add_argument("--top", type=int, default=6, help="How many rested voices / kac dinlenmis ses.")
    p_stat.set_defaults(func=cmd_status)

    p_evo = sub.add_parser("evolve", help="Add a lesson to ~/.council-of-24/evrim.md / ogrenim ekle.")
    p_evo.add_argument(
        "--section",
        required=True,
        choices=["isabet", "gurultu", "kimya", "izin", "hits", "noise", "chemistry", "permission"],
        help="isabet = hits, gurultu = noise, kimya = chemistry, izin = permission",
    )
    p_evo.add_argument("--note", required=True, help="One-line lesson / tek satir.")
    p_evo.set_defaults(func=cmd_evolve)

    p_rst = sub.add_parser(
        "reset-session",
        help="Clear session cooling only / yalniz oturum sogumasini sifirla.",
    )
    p_rst.set_defaults(func=cmd_reset_session)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    global LANG
    LANG = args.lang
    try:
        return args.func(args)
    except ValueError as exc:
        print(json.dumps({"status": "error", "error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
