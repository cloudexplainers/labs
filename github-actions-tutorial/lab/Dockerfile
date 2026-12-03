# P222's lab: your laptop. Stock Ubuntu 24.04 with Ubuntu's own git and Python 3.12 (plus pytest, to run the tests
# locally), and the GitHub CLI (gh) from GitHub's own apt repository, as its install page says.
# Signed in to GitHub off camera (GH_TOKEN passed to docker exec, never printed).
FROM ubuntu:24.04
RUN apt-get update -qq && DEBIAN_FRONTEND=noninteractive apt-get install -y -qq --no-install-recommends \
      git ca-certificates curl gpg python3 python3-pytest less zip >/dev/null \
 && curl -fsSL https://cli.github.com/packages/githubcli-archive-keyring.gpg -o /etc/apt/keyrings/githubcli-archive-keyring.gpg \
 && echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/githubcli-archive-keyring.gpg] https://cli.github.com/packages stable main" \
      > /etc/apt/sources.list.d/github-cli.list \
 && apt-get update -qq && DEBIAN_FRONTEND=noninteractive apt-get install -y -qq gh >/dev/null \
 && rm -rf /var/lib/apt/lists/* && userdel -r ubuntu 2>/dev/null; \
    useradd -m -s /bin/bash dev
