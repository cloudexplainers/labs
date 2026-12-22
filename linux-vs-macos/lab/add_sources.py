#!/usr/bin/env python3
"""Adds the facts the script takes from someone else's page to demo_output.json, each as a labelled {cmd, out} entry with the
page it came from, so the reviews can check them next to the lab's own numbers. Safe to run again after a new demo run.

Run: python3 remotion_shorts/videos/linux-vs-macos/lab/add_sources.py
"""
import json
from pathlib import Path

P = Path(__file__).resolve().parents[1] / "demo_output.json"
READ = "2026-12-22"
SRC = {
    "src_steam": ("Steam Hardware & Software Survey, November 2026 (combined): share of the people surveyed",
                  "Windows 93.57%\nLinux 4.18%\nmacOS (OSX) 2.25%\n\"Participation in the survey is optional, and anonymous.\"\n"
                  "Out of every 10,000 people surveyed that is 418 on Linux and 225 on macOS.",
                  "https://store.steampowered.com/hwsurvey"),
    "src_web": ("W3Techs, 22 December 2026: which operating systems websites run on",
                "Unix-like systems: 92.5% of websites whose operating system is known. Linux: 70.4% of those Unix sites.\n"
                "So Linux alone is about 65% of them: most websites.",
                "https://w3techs.com/technologies/details/os-unix"),
    "src_license": ("Apple, software license agreement for macOS 27, section 2J",
                    "The grants set forth in this License do not permit you to, and you agree not to, install, use or run the Apple "
                    "Software on any non-Apple-branded computer, or to enable others to do so.",
                    "https://www.apple.com/legal/sla/docs/macOSGoldenGate.pdf"),
    "src_photoshop": ("Adobe, Photoshop desktop technical requirements: the systems listed",
                      "Windows and macOS. Linux is not listed.",
                      "https://helpx.adobe.com/photoshop/desktop/get-started/technical-requirements-installation/adobe-photoshop-on-desktop-technical-requirements.html"),
    "src_finalcut": ("Apple, Final Cut Pro tech specs: system requirements", "Requires macOS 26.6 or later. No other system is listed.",
                     "https://www.apple.com/final-cut-pro/specs/"),
    "src_xcode": ("Apple, Xcode system requirements (Xcode is Apple's own tool for building iPhone, iPad and Mac apps)",
                  "Xcode 27.x requires macOS Tahoe 26.6 or later. It runs on macOS only.",
                  "https://developer.apple.com/xcode/system-requirements"),
    "src_apps_linux": ("Everyday apps with their own Linux version, from each maker's requirements or download page",
                       "Chrome: 64-bit Ubuntu 18.04+, Debian 10+, openSUSE 15.5+ or Fedora 39+.\n"
                       "Visual Studio Code: Ubuntu Desktop 20.04, Debian 10 and others.\nBlender: its manual has an \"Installing on Linux\" page.",
                       "https://support.google.com/chrome/a/answer/7100626 , https://code.visualstudio.com/docs/supporting/requirements , "
                       "https://docs.blender.org/manual/en/latest/getting_started/installing/linux.html"),
    "src_bash": ("GNU project file server: release dates of bash, and the bash NEWS file",
                 "bash-3.2.tar.gz: 2006-10-11\nbash-4.0.tar.gz: 2009-02-20\nNEWS, new in bash 4.0: associative arrays (declare -A).",
                 "https://ftp.gnu.org/gnu/bash/"),
    "src_brew": ("Homebrew, a free package manager for the Mac: the bash it installs (brew install bash)", "bash 5.3.20",
                 "https://formulae.brew.sh/formula/bash"),
    "src_brew_path": ("Homebrew's manual: what its shellenv command, part of the setup, does (so `env bash` finds Homebrew's bash first)",
                      "When run in a shell, this installation of Homebrew will be added to your $PATH, $MANPATH, and $INFOPATH.",
                      "https://docs.brew.sh/Manpage"),
    "src_iphone": ("Apple press release, 28 June 2007", "iPhone goes on sale in the US on June 29, 2007.",
                   "https://www.apple.com/newsroom/2007/06/28iPhone-Premieres-This-Friday-Night-at-Apple-Retail-Stores/"),
    "src_apfs": ("Apple, Disk Utility User Guide: APFS (Case-sensitive)",
                 "Uses the APFS format and is case-sensitive to file and folder names. For example, folders named “Homework” and "
                 "“HOMEWORK” are two different folders.",
                 "https://support.apple.com/guide/disk-utility/file-system-formats-dsku19ed921c/mac"),
    "src_usb": ("Ubuntu, a popular Linux: Try Ubuntu before you install it",
                "Running Ubuntu directly from either a USB stick or a DVD is a quick and easy way to experience how Ubuntu works for you, and how "
                "it works with your hardware. Most importantly, it doesn’t alter your computer’s configuration in any way.",
                "https://ubuntu.com/tutorials/try-ubuntu-before-you-install"),
    "src_mint": ("Linux Mint, home page: a Linux for people new to it",
                 "It's very easy to use. It features an intuitive desktop and adopts KISS principles. Anyone can rapidly feel at home and use "
                 "Linux Mint. ... Yes, Linux Mint works on most computers. It can also be run from a live USB stick to make sure everything "
                 "works fine without having to install anything.",
                 "https://linuxmint.com/"),
    "src_docker": ("Docker docs: how Docker Desktop runs Linux containers on a Mac",
                   "Docker Desktop for Mac runs a Linux virtual machine; \"Current versions of Docker Desktop use the Apple "
                   "Virtualization framework by default\".",
                   "https://docs.docker.com/desktop/features/vmm/"),
}
d = json.loads(P.read_text())
for k, (what, said, url) in SRC.items():
    d[k] = {"cmd": what, "out": said, "source": url, "where": "a public page", "read": READ}
P.write_text(json.dumps(d, indent=1, ensure_ascii=False) + "\n")
print(f"{len(SRC)} sourced facts in {P.name}")
