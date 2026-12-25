#!/usr/bin/env python3
"""Writes demo_output.json: every result so far as {cmd, out, ...numbers}. Runs on the Mac; timings come from the track files."""
import json
from pathlib import Path
V = Path(__file__).resolve().parent.parent
LAB = ("Two matched virtual PCs in QEMU/KVM on the lab server: 4 processor cores, 8 GB memory, 80 GB disk, TPM 2.0, Secure Boot, same devices. "
       "The lab's disk is slow, so times compare the two systems with each other, not with a home PC.")


def marks(name):
    t = json.loads((V / "clips" / f"{name}.track.json").read_text())
    return {e["id"]: e["t"] for e in (t if isinstance(t, list) else t.get("events") or t["marks"])}


w, m = marks("h-win-vlc"), marks("h-mint-vlc")
R = {
    "_lab": {"cmd": "the lab", "out": LAB, "date": "2026-12-25", "windows": "Windows 11 Pro, build 26300.9457", "mint": "Linux Mint 27 Cinnamon",
             "note": "Not activated: Windows has no product key, so it says 'You need to activate Windows before you can personalize your PC.' That is our setup, not what a buyer sees."},
    "a_win_refused": {"cmd": "Start Windows 11 setup on a PC with 4 GB memory and no TPM", "clip": "a-win-refused",
        "out": "This PC doesn't currently meet Windows 11 system requirements. Here's why: The PC must support TPM 2.0."},
    "a_mint_live": {"cmd": "Start Linux Mint 27 from the USB stick on the same PC", "clip": "a-mint-live", "out": "The Mint desktop runs from the stick; nothing on the PC is changed until you click Install."},
    "a_mint_install": {"cmd": "Install Linux Mint 27 on the same PC", "clip": "a-mint-install", "out": "Installation finished", "restarts": 1,
        "note": "No time from this run: Windows was using the disk at the same moment."},
    "b_win_install": {"cmd": "Install Windows 11, from clicking Install to the first setup question", "clip": "b-win-setup", "out": "Is this the right country or region?",
        "seconds": 1317.2, "restarts": 2, "runs": 1},
    "b_win_account": {"cmd": "Answer Windows 11's setup questions", "clip": "b-win-rest", "out": "Unlock your Microsoft experience", "button": "Sign in", "form": "Let's add your Microsoft account",
        "pages": ["country", "keyboard", "second keyboard", "PC name", "personal or work", "update", "account", "account form"],
        "update_words": "About 18-22 minutes", "restarts_total": 5, "note": "No skip offered on the account pages. A separate take from b-win-setup: don't show them as one. "
        "Restarts: 4 seen in the timed run and this film; the fifth, after Windows' own update check, completed only in practice."},
    "b_mint_install": {"cmd": "Install Linux Mint 27, from clicking Install to its finished message", "clip": "b-mint-setup", "out": "Installation finished", "seconds": 420.0, "restarts": 1,
        "to_desktop_seconds": 44, "runs": 1, "note": "No online account asked for."},
    "g_win_vlc": {"cmd": "Windows: delete a video while VLC plays it, then empty the Recycle Bin", "clip": "g-win-vlc",
        "out": "Are you sure you want to permanently delete this file?", "deleted": True, "still_playing": True, "note": "No 'file in use' message."},
    "g_win_player": {"cmd": "Windows: delete a video while Windows' own Media Player plays it", "clip": "g-win-own",
        "out": "We couldn't open holiday as we can't get to your local storage right now. Wait a bit, then try again.", "code": "0x80070323", "deleted": True, "still_playing": False},
    "g_mint_vlc": {"cmd": "Mint: delete a video while VLC plays it, then empty the Trash", "clip": "g-mint-delete",
        "out": "Empty all items from Trash? All items in the Trash will be permanently deleted.", "deleted": True, "still_playing": True},
    "g_mint_space": {"cmd": "lsof -a -c vlc +L1; df -m --output=avail /", "clip": "g-mint-space", "out": "vlc 493687731 (deleted)\nAvail 64447  (VLC open)\nAvail 64918  (VLC closed)",
        "free_mb_before": 64447, "free_mb_after": 64918, "freed_mb": 471},
    "h_win_vlc": {"cmd": "Windows: install VLC from the Microsoft Store", "clip": "h-win-vlc", "out": "Do you want to allow this app to make changes to your device?",
        "install_seconds": round(w["installed"] - w["install"], 1), "before_permission_seconds": round(w["uac"] - w["install"], 1), "open_seconds": round(w["open-icon"] - w["store"], 1),
        "waiting_words": "Getting ready. Installing required components",
        "ads": ["Join Game Pass: $1 for 14 days", "Ad: Mozilla Firefox (store home page)", "Ad: DVD Player - Video & Media Player (first result for 'vlc')"], "runs": 1,
        "note": "The Store's first install on a new PC: later installs skip most of the wait. Alone on the lab."},
    "h_mint_vlc": {"cmd": "Mint: install VLC from the Software Manager", "clip": "h-mint-vlc", "out": "Authentication is required to install software",
        "install_seconds": round(m["installed"] - m["install"], 1), "open_seconds": round(m["launch"] - m["menu"], 1), "ads": [], "version": "3.0.23-1", "download": "19 MB", "runs": 1,
        "note": "First start of the Software Manager: 'Generating cache, one moment'. Alone on the lab."},
    "k_win_tour": {"cmd": "Windows: Start, File Explorer, Settings", "clip": "k-win-tour", "out": "Back up your PC to Microsoft account",
        "pinned": ["Microsoft Edge", "Outlook", "Microsoft Store", "Settings", "Photos", "Xbox", "Solitaire & Casual Games", "WhatsApp", "Adobe Express", "Paint", "LinkedIn", "Calculator"]},
    "k_mint_tour": {"cmd": "Mint: menu, Files, System Settings, then Dark, purple and the panel on top", "clip": "k-mint-tour", "out": "Select new position of panel. Esc to cancel."},
    "e_win_quiet": {"cmd": "Windows: one hour, awake, nothing opened, from a minute after a fresh start; tcpdump on the lab's own network", "run_at": "2026-12-25T13:43:01Z", "out": "29 names looked up, 79 connections opened, 0.5 MB sent, 3.4 MB received", "names": 29, "connections": 79, "sent_mb": 0.55, "received_mb": 3.45,
        "owners": {"Microsoft": 29}, "groups": {"updates, downloads and certificates": 15, "diagnostics and settings (events.data, settings-win)": 5, "Store, Bing, Edge, Office and other services": 9}, "names_file": "lab/raw/quiet-win-hour1.json",
        "note": "By default Windows sleeps after 15 minutes; sleep was turned off for this test so both PCs stayed awake. One round. Most of it came in the first 10 minutes. No Microsoft account on this PC. Names show who was asked, not what was sent: the contents are encrypted."},
    "e_mint_quiet": {"cmd": "Mint: the same hour, side by side", "run_at": "2026-12-25T13:43:01Z", "out": "5 names looked up, 17 connections opened, 0.02 MB sent, 2.1 MB received", "names": 5, "connections": 17, "sent_mb": 0.02, "received_mb": 2.08,
        "owners": {"Ubuntu (Mint is built on it)": 3, "Linux Mint": 1, "fwupd (firmware updates)": 1}, "names_file": "lab/raw/quiet-mint-hour1.json", "note": "The raw list has 8 entries: 3 are service lookups (_http._tcp) for the same sites. Mint is not silent either: it checks for updates. Mint never sleeps by itself by default."},
    "g2_win_letter": {"cmd": "Windows: rename, then delete, letter.docx while LibreOffice Writer has it open", "clip": "g2-win", "out": "The action can't be completed because the file is open in LibreOffice. Close the file and try again.", "title": "File In Use",
        "rename_refused": True, "delete_refused": True, "try_again_while_open": "refused again", "try_again_after_closing": "deleted", "libreoffice": "26.8.4", "note": "LibreOffice from its official site. The same message for both. After Writer was closed, Try Again deleted the file."},
    "g2_win_onedrive": {"cmd": "Windows: a pop-up that came by itself while we worked in Documents", "clip": "g2-win-onedrive.png (a still)", "out": "Turn On Windows Backup. Automatically save your Desktop, Documents, and Pictures to OneDrive so you can keep them protected and access them from anywhere.", "buttons": ["Let's get started", "No thanks"], "remind_me_again_in": "1 Week"},
    "g2_mint_letter": {"cmd": "Mint: rename, then delete, letter.docx while LibreOffice Writer has it open", "clip": "g2-mint", "out": "Renamed at once, then moved to the Trash at once. No question, no warning.", "rename_refused": False, "delete_refused": False,
        "then_type_and_save": "Document Has Been Changed by Others. Do you want to save anyway?", "after_save_anyway": "letter.docx is back in the folder, with the new words in it",
        "note": "Writer went on showing the old name, letter.docx. Fair to both: Windows protects you from the mix-up, Mint gets out of your way."},
    "k2_win_tpm": {"cmd": "Windows: press Windows+R, type tpm.msc, press Enter", "clip": "k2-win-tpm", "out": "The TPM is ready for use.", "specification_version": "2.0", "note": "The virtual PC's TPM is a software one, so its maker reads IBM. A PC without one shows: Compatible TPM cannot be found (Microsoft's page, src_tpm_off)."},
    "f_mint_updates": {"cmd": "Mint, fresh install: Update Manager > Refresh, then Install Updates", "clip": "f-mint-updates", "out": "Restart required. You have installed updates that require a restart to take effect. Please restart your system as soon as possible.",
        "seconds": 355.6, "updates": 31, "downloaded_mb": 377.8, "received_mb": 423.9, "passwords": 1, "failed": 0, "restart_clip": "f-mint-restart", "restarts": 1, "restart_seconds": round(marks("f-mint-restart")["desktop"] - marks("f-mint-restart")["confirm"], 1),
        "first_words": "Your system is up to date", "runs": 1, "note": "From the click on Refresh to 'Your system is up to date', with our own few clicks in it. The first words are from before Refresh. After the restart nothing was left to update (checked)."},
    "f_win_updates": {"cmd": "Windows 11, fresh install: Settings > Windows Update > Check for updates, then Download & install all", "clip": "f-win-updates-60x", "out": "Restart required (estimate: 6 min). Your device will restart outside of active hours.",
        "seconds": 3805, "parts_seconds": {"checking": 114, "download_and_install": 2711, "restart": 845, "retry_all": 135}, "received_mb": 2129, "restarts": 1, "resets_seen": 2, "restart_seconds": 845, "restart_estimate_shown": "6 min",
        "first_words": "You're up to date", "restart_screen": ["You're 23% there. Please keep your computer on.", "Updates are underway. Please keep your computer on."],
        "after_restart": "Updates failed", "after_restart_why": "We can't install some updates because other updates are in progress. We will try installing later.", "after_retry_all": "You're up to date", "runs": 1,
        "build_before": "26300.9457", "build_after": "26300.10251",
        "note": "Seconds are Windows' own working time: the film is 73 min long, but about 8 min of it is Windows waiting for our clicks. One click on Restart now; the PC restarted itself twice in it. 'Updates failed' was two small updates that had to wait for the big one; Retry all finished them. "
        "One optional update (KB5143899) was offered and left out. 'Restart required' already showed while the downloads were at 0%. The lab's disk is slow, so compare with Mint, not with a home PC."},
}
import statistics
for os_, name in (("win", "Windows 11"), ("mint", "Linux Mint 27")):
    d = json.loads((V / "lab" / "raw" / f"d-{os_}.json").read_text())["runs"]; u = [r["usable_s"] for r in d]
    R[f"d_{os_}_restart"] = {"cmd": f"{name}, all updates in: restart, from the click on Restart until a click on the menu button opens the menu", "out": f"{statistics.median(u):.1f} seconds (middle of {len(u)} runs)",
        "seconds": round(statistics.median(u), 1), "off_seconds": round(statistics.median(r["off_s"] for r in d), 1), "runs_seconds": u, "runs": len(u),
        "note": "Timed from outside by watching the screen; both sign in by themselves; same rule on both; 90 s of rest between runs, nothing else running on the lab." + (" The first run was the slowest." if os_ == "win" else "")}
for os_, name in (("win", "Windows 11"), ("mint", "Linux Mint 27")):
    d = [json.loads(p.read_text()) for p in sorted((V / "lab" / "raw").glob(f"c-{os_}-8gb-*.json"))]
    if len(d) < 3: continue
    mid = lambda k: statistics.median(r[k] for r in d)
    R[f"c_{os_}_idle"] = {"cmd": f"{name}, all updates in, switched on and left alone for 10 minutes: memory in use, running programs, disk space used", "out": f"{mid('ram_used_bytes') / 1e9:.1f} GB of memory in use, {mid('processes'):.0f} processes, {mid('disk_used_bytes') / 1e9:.1f} GB of disk used",
        "ram_used_gb": round(mid("ram_used_bytes") / 1e9, 2), "ram_used_in_1024s": round(mid("ram_used_bytes") / 2**30, 2), "disk_used_in_1024s": round(mid("disk_used_bytes") / 2**30, 1),
        "stills": {"win": ["c-win-taskmanager.png", "c-win-memory.png"], "mint": ["c-mint-monitor.png"]}[os_],
        "on_the_still": {"win": "Task Manager counts in 1024s: 2.2 GB about 11 minutes after start, once a Defender scan had ended (36% a minute earlier)", "mint": "System Monitor counts in 1000s: 14% (1.1 GB / 8.3 GB)"}[os_], "ram_total_gb": round(mid("ram_total_bytes") / 1e9, 2), "ram_runs_gb": [round(r["ram_used_bytes"] / 1e9, 2) for r in d], "processes": mid("processes"), "processes_runs": [r["processes"] for r in d],
        "disk_used_gb": round(mid("disk_used_bytes") / 1e9, 1), "biggest": d[1]["top"][:6], "runs": len(d),
        "note": "In use = total minus available, the same formula on both (1 GB = 1,000,000,000 bytes; Task Manager counts in 1024s and shows a smaller number). A terminal with the measuring script is open on both. Real start from a full shutdown."
        + (f" Mint's {mid('kernel_threads'):.0f} kernel threads are left out, as Windows shows none." if os_ == "mint" else "")}
# What each system's own monitor shows on film (the two stills). They count differently from the measurement above, so the video names them as the monitors' figures.
R["c_mint_monitor"] = {"cmd": "Linux Mint 27, the same ten minutes: System Monitor as filmed", "still": "clips/c-mint-monitor.png",
    "out": "Memory 14% (1.1 GB / 8.3 GB). The monitor's own figure, counted in 1000s; our script's figure for the same PC is 1.2 GB."}
R["c_win_monitor"] = {"cmd": "Windows 11, about 11 minutes after start: Task Manager > Memory as filmed", "still": "clips/c-win-memory.png",
    "out": "In use (Compressed) 2.2 GB (4.4 MB). Task Manager's own figure, counted in 1024s (2.2 there is about 2.4 in 1000s); our script's figure for the same PC is 2.5 GB, with a terminal open."}
from sources import SOURCES
R.update(SOURCES)
(V / "demo_output.json").write_text(json.dumps(R, indent=1, ensure_ascii=False) + "\n")
for k, v in R.items(): print(k, {a: b for a, b in v.items() if a.endswith("seconds")} or "")
