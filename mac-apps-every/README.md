# Every Mac App You Actually Need

Video: https://youtu.be/CCGuP-JjnZQ  
Written version: https://cloudexplainers.com/every-mac-app-you-actually-need/

Everything below ran for real in the video. Run it in a throwaway machine or container, never on a computer you care about.

## Lab files

The machine the video used, as files you can build it from:

- [`lab/Brewfile`](lab/Brewfile)
- [`lab/audit-stack.sh`](lab/audit-stack.sh)

## Commands, in the order the video runs them

### 1 · Homebrew

```sh
sw_vers && sysctl -n machdep.cpu.brand_string && brew --version && brew search --casks '' | wc -l
brew bundle list --file=Brewfile --casks
```

### Real M5 Audit

```sh
./audit-stack.sh
```

---
From [Cloud Explainers](https://www.youtube.com/@cloudexplainers). Lab files are MIT licensed (see the repository's LICENSE).
