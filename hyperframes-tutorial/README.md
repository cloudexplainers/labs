# HyperFrames: Full Tutorial for Beginners

Video: https://youtu.be/_FHTc2yTsX0  
Written version: https://cloudexplainers.com/hyperframes-full-tutorial-for-beginners/

Everything below ran for real in the video. Run it in a throwaway machine or container, never on a computer you care about.

## Lab files

The machine the video used, as files you can build it from:

- [`lab/card_v1.html`](lab/card_v1.html)
- [`lab/card_v2.html`](lab/card_v2.html)
- [`lab/card_v3.html`](lab/card_v3.html)
- [`lab/csv-to-rows.mjs`](lab/csv-to-rows.mjs)
- [`lab/raw/batch_bad.txt`](lab/raw/batch_bad.txt)
- [`lab/raw/batch_ok.txt`](lab/raw/batch_ok.txt)
- [`lab/raw/cat_csv.txt`](lab/raw/cat_csv.txt)
- [`lab/raw/cd.txt`](lab/raw/cd.txt)
- [`lab/raw/convert_bad.txt`](lab/raw/convert_bad.txt)
- [`lab/raw/convert_ok.txt`](lab/raw/convert_ok.txt)
- [`lab/raw/doctor.txt`](lab/raw/doctor.txt)
- [`lab/raw/ffmpeg.txt`](lab/raw/ffmpeg.txt)
- [`lab/raw/frames_first.txt`](lab/raw/frames_first.txt)
- [`lab/raw/init.txt`](lab/raw/init.txt)
- [`lab/raw/lint_again.txt`](lab/raw/lint_again.txt)
- [`lab/raw/lint_bad.txt`](lab/raw/lint_bad.txt)
- [`lab/raw/lint_noreg.txt`](lab/raw/lint_noreg.txt)
- [`lab/raw/lint_ok.txt`](lab/raw/lint_ok.txt)
- [`lab/raw/lint_random.txt`](lab/raw/lint_random.txt)
- [`lab/raw/lint_vars.txt`](lab/raw/lint_vars.txt)
- [`lab/raw/ls.txt`](lab/raw/ls.txt)
- [`lab/raw/ls_bad.txt`](lab/raw/ls_bad.txt)
- [`lab/raw/ls_ok.txt`](lab/raw/ls_ok.txt)
- [`lab/raw/node.txt`](lab/raw/node.txt)
- [`lab/raw/render_first.txt`](lab/raw/render_first.txt)
- [`lab/raw/render_search.txt`](lab/raw/render_search.txt)
- [`lab/raw/render_status.txt`](lab/raw/render_status.txt)
- [`lab/raw/rows_bad.txt`](lab/raw/rows_bad.txt)
- [`lab/services.csv`](lab/services.csv)
- [`lab/services_fixed.csv`](lab/services_fixed.csv)

## Commands, in the order the video runs them

### One web page, four videos

```sh
# you@laptop:~/status-card$
npx hyperframes render --batch rows.json --strict-variables -o "renders/{service}.mp4"
ls renders
```

### Step 1: install and init

```sh
# you@laptop:~$
node --version
ffmpeg -version | head -1
npx hyperframes doctor | grep -E 'Node.js|FFmpeg|FFprobe|Chrome|Required'
npx hyperframes init status-card --non-interactive --skip-skills
cd status-card
# you@laptop:~/status-card$
ls
```

### Step 2: your first render

```sh
# you@laptop:~/status-card$
npx hyperframes render -o first.mp4
ffprobe -v error -show_entries stream=nb_frames -of csv=p=0 first.mp4
```

### Step 3: animate a status card

```sh
# you@laptop:~/status-card$
npx hyperframes lint
npx hyperframes lint
npx hyperframes render -o status.mp4
```

### Step 4: variables

```sh
# you@laptop:~/status-card$
npx hyperframes lint
npx hyperframes render --variables '{"service":"search-api","uptime":99.91,"ms":340}' -o search.mp4
```

### Step 5: one video per CSV row

```sh
# you@laptop:~/status-card$
cat services.csv
node csv-to-rows.mjs
cat rows.json
npx hyperframes render --batch rows.json --strict-variables -o "renders/{service}.mp4"
ls renders 2>&1
node csv-to-rows.mjs
```

### Two more mistakes lint stops

```sh
# you@laptop:~/status-card$
npx hyperframes lint
npx hyperframes lint
npx hyperframes lint
```

---
From [Cloud Explainers](https://www.youtube.com/@cloudexplainers). Lab files are MIT licensed (see the repository's LICENSE).
