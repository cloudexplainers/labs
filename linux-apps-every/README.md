# The Linux Apps You Actually Need

Video: https://youtu.be/x2mIeLHFYr8  
Written version: https://cloudexplainers.com/the-linux-apps-you-actually-need/

Everything below ran for real in the video. Run it in a throwaway machine or container, never on a computer you care about.

## Lab files

The machine the video used, as files you can build it from:

- [`lab/all.sh`](lab/all.sh)
- [`lab/collect.py`](lab/collect.py)
- [`lab/cut_waits.py`](lab/cut_waits.py)
- [`lab/desk.sh`](lab/desk.sh)
- [`lab/f_box.py`](lab/f_box.py)
- [`lab/f_dup.py`](lab/f_dup.py)
- [`lab/f_gimp.py`](lab/f_gimp.py)
- [`lab/f_lost.py`](lab/f_lost.py)
- [`lab/f_open.py`](lab/f_open.py)
- [`lab/f_pass.py`](lab/f_pass.py)
- [`lab/f_pika.py`](lab/f_pika.py)
- [`lab/f_pika2.py`](lab/f_pika2.py)
- [`lab/f_send.py`](lab/f_send.py)
- [`lab/f_shot.py`](lab/f_shot.py)
- [`lab/f_sign.py`](lab/f_sign.py)
- [`lab/f_store.py`](lab/f_store.py)
- [`lab/f_trim.py`](lab/f_trim.py)
- [`lab/f_wine.py`](lab/f_wine.py)
- [`lab/f_word.py`](lab/f_word.py)
- [`lab/film.py`](lab/film.py)
- [`lab/fp.sh`](lab/fp.sh)
- [`lab/full.py`](lab/full.py)
- [`lab/getdocx.py`](lab/getdocx.py)
- [`lab/govpairs.py`](lab/govpairs.py)
- [`lab/inst.sh`](lab/inst.sh)
- [`lab/mkfiles.py`](lab/mkfiles.py)
- [`lab/pages.sh`](lab/pages.sh)
- [`lab/pages2.sh`](lab/pages2.sh)
- [`lab/phone.sh`](lab/phone.sh)
- [`lab/prep.sh`](lab/prep.sh)
- [`lab/restart.sh`](lab/restart.sh)
- [`lab/scale.py`](lab/scale.py)
- [`lab/stat.py`](lab/stat.py)
- [`lab/t_trim.py`](lab/t_trim.py)
- [`lab/t_txt.py`](lab/t_txt.py)
- [`lab/two.sh`](lab/two.sh)
- [`lab/x.sh`](lab/x.sh)

## Commands, in the order the video runs them

### All of it

```sh
sudo apt install gimp xournalpp keepassxc \
  flameshot deja-dup wine-installer \
  fonts-crosextra-carlito fonts-crosextra-caladea
flatpak install flathub \
  org.localsend.localsend_app \
  org.gnome.gitlab.YaLTeR.VideoTrimmer
```

---
From [Cloud Explainers](https://www.youtube.com/@cloudexplainers). Lab files are MIT licensed (see the repository's LICENSE).
