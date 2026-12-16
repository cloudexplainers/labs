# MacBook Setup for Developers: Full Tutorial for Beginners

Video: https://youtu.be/nFcexE0AW3k  
Written version: https://cloudexplainers.com/macbook-setup-for-developers-full-tutorial-for-beginners/

Everything below ran for real in the video. Run it in a throwaway machine or container, never on a computer you care about.

## Lab files

The machine the video used, as files you can build it from:

- [`lab/Brewfile`](lab/Brewfile)
- [`lab/README.md`](lab/README.md)
- [`lab/ssh_config`](lab/ssh_config)
- [`lab/verify.sh`](lab/verify.sh)

## Commands, in the order the video runs them

### Why Stock Macs Break Dev Tools

```sh
echo $PATH && which brew; python3 --version; node --version
```

### Foundation: Xcode CLT & Homebrew

```sh
sw_vers -productVersion && uname -m && sysctl -n machdep.cpu.brand_string
xcode-select -p && git --version
```

### One-File Reproducible Installs

```sh
brew --version | head -n 1
brew bundle check --no-upgrade --file=Brewfile
/opt/homebrew/bin/brew shellenv
brew --prefix && which python3 && python3 --version && which node && node --version
```

### Fast Zsh & How PATH Works

```sh
cat ~/.zshrc
./bench_zsh.sh  # median of 7 runs (login tab & subshell)
```

### Clean Python & Node Runtimes

```sh
pip3 install --dry-run requests
uv venv .venv && source .venv/bin/activate && which python3 && python3 --version
source .venv/bin/activate && uv pip install requests && python3 -c "import requests; print(requests.__file__)"
median of 3 runs: python3 -m venv vs uv venv
```

### Git Identity & Ed25519 SSH Keys

```sh
git config --global --list
git init && touch .DS_Store && git check-ignore -v .DS_Store && git status -sb
ssh-keygen -t ed25519 -C "dev@example.com" -f ~/.ssh/id_ed25519 -N "" && ssh-keygen -lf ~/.ssh/id_ed25519.pub
pbcopy < ~/.ssh/id_ed25519.pub
ssh -T git@github.com
chmod 644 ~/.ssh/id_ed25519 && ls -l ~/.ssh/id_ed25519
ssh-add ~/.ssh/id_ed25519
chmod 600 ~/.ssh/id_ed25519 && ssh-add ~/.ssh/id_ed25519 && ssh-add -l
```

### VS Code & Final Check

```sh
which code && code --version
./verify.sh Brewfile
```

---
From [Cloud Explainers](https://www.youtube.com/@cloudexplainers). Lab files are MIT licensed (see the repository's LICENSE).
