# HyperFrames vs Remotion: Which One Should You Use?

Video: https://youtu.be/o8-vVO5Cg5A  
Written version: https://cloudexplainers.com/hyperframes-vs-remotion-which-one-should-you-use/

Everything below ran for real in the video. Run it in a throwaway machine or container, never on a computer you care about.

## Lab files

The machine the video used, as files you can build it from:

- [`lab/Chart.tsx`](lab/Chart.tsx)
- [`lab/Root.tsx`](lab/Root.tsx)
- [`lab/index.html`](lab/index.html)
- [`lab/raw/add_rc.txt`](lab/raw/add_rc.txt)
- [`lab/raw/batch_hf.txt`](lab/raw/batch_hf.txt)
- [`lab/raw/batch_rc.txt`](lab/raw/batch_rc.txt)
- [`lab/raw/cat_rows.txt`](lab/raw/cat_rows.txt)
- [`lab/raw/cd_hf.txt`](lab/raw/cd_hf.txt)
- [`lab/raw/cd_rc.txt`](lab/raw/cd_rc.txt)
- [`lab/raw/cd_rc2.txt`](lab/raw/cd_rc2.txt)
- [`lab/raw/create.txt`](lab/raw/create.txt)
- [`lab/raw/du.txt`](lab/raw/du.txt)
- [`lab/raw/ffmpeg.txt`](lab/raw/ffmpeg.txt)
- [`lab/raw/init.txt`](lab/raw/init.txt)
- [`lab/raw/lic_hf.txt`](lab/raw/lic_hf.txt)
- [`lab/raw/lic_rc.txt`](lab/raw/lic_rc.txt)
- [`lab/raw/lic_rc_file.txt`](lab/raw/lic_rc_file.txt)
- [`lab/raw/lint_hf.txt`](lab/raw/lint_hf.txt)
- [`lab/raw/ls_hf.txt`](lab/raw/ls_hf.txt)
- [`lab/raw/ls_hf_batch.txt`](lab/raw/ls_hf_batch.txt)
- [`lab/raw/ls_rc.txt`](lab/raw/ls_rc.txt)
- [`lab/raw/ls_rc_batch.txt`](lab/raw/ls_rc_batch.txt)
- [`lab/raw/node.txt`](lab/raw/node.txt)
- [`lab/raw/probe_hf.txt`](lab/raw/probe_hf.txt)
- [`lab/raw/probe_rc.txt`](lab/raw/probe_rc.txt)
- [`lab/raw/render_hf.txt`](lab/raw/render_hf.txt)
- [`lab/raw/render_rc.txt`](lab/raw/render_rc.txt)
- [`lab/raw/ver_hf.txt`](lab/raw/ver_hf.txt)
- [`lab/raw/ver_rc.txt`](lab/raw/ver_rc.txt)
- [`lab/raw/wc_hf.txt`](lab/raw/wc_hf.txt)
- [`lab/raw/wc_rc.txt`](lab/raw/wc_rc.txt)
- [`lab/raw/wc_render.txt`](lab/raw/wc_render.txt)
- [`lab/render.mjs`](lab/render.mjs)
- [`lab/rows.json`](lab/rows.json)

## Commands, in the order the video runs them

### What you write

```sh
# you@laptop:~$
npx create-video@latest --yes --blank remotion-chart
npx hyperframes init hf-chart --non-interactive --skip-skills
du -sh remotion-chart hf-chart
```

### Render speed

```sh
# you@laptop:~/remotion-chart$
time npx remotion render Chart out/chart.mp4
```

### One video per row

```sh
# you@laptop:~/hf-chart$
cat rows.json
time npx hyperframes render --batch rows.json -o "renders/{suite}.mp4"
# you@laptop:~/remotion-chart$
npx remotion add @remotion/bundler @remotion/renderer
time node render.mjs
```

### License, age and extras

```sh
# you@laptop:~/remotion-chart$
npm view remotion license
sed -n '/### Eligibility/,/### Allowed use cases/p' node_modules/remotion/LICENSE.md
npm view hyperframes license
```

---
From [Cloud Explainers](https://www.youtube.com/@cloudexplainers). Lab files are MIT licensed (see the repository's LICENSE).
