#!/bin/zsh
# Runs one colab CLI command line from ~/p189-lab/cmd.txt inside the GUI login, output to cmd.log.
export PATH=$HOME/.local/bin:/opt/homebrew/bin:$PATH
cd ~/p189-lab
( eval "$(cat cmd.txt)" ) > cmd.log 2>&1
echo "__DONE__ $?" >> cmd.log
