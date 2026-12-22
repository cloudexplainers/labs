# The Linux half of the lab: Debian with the same Node and Git versions as the Mac it runs on.
FROM node:26.14.0-trixie
RUN apt-get update -qq && apt-get install -y -qq --no-install-recommends \
      libcurl4-openssl-dev libexpat1-dev libssl-dev zlib1g-dev gettext >/dev/null \
 && curl -fsSL https://mirrors.edge.kernel.org/pub/software/scm/git/git-2.54.0.tar.xz | tar xJ -C /tmp \
 && cd /tmp/git-2.54.0 && make -s -j8 prefix=/usr/local NO_TCLTK=1 NO_PERL=1 NO_RUST=1 install >/dev/null \
 && rm -rf /tmp/git-2.54.0
RUN useradd -m -s /bin/bash dev && mkdir -p /lab && chown dev /lab
USER dev
WORKDIR /lab
