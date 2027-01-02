#!/usr/bin/env python3
"""The other 53 papers go into the consume folder; what the folder holds before, during and after."""
import time
from shell import Shell, save
from api import wait_docs
s = Shell(); s.run("cd ~/paperless-ngx"); save("scans", "ls ~/scans | wc -l", s.run("ls ~/scans | wc -l"))
t = time.time(); save("copy", "cp ~/scans/* consume/", s.run("cp ~/scans/* consume/")); save("eating", "ls consume | wc -l", s.run("ls consume | wc -l"))
time.sleep(15); save("half", "ls consume | wc -l", s.run("ls consume | wc -l"), after_s=round(time.time() - t))
wait_docs(54); secs = round(time.time() - t); save("eaten", "ls consume | wc -l", s.run("ls consume | wc -l"), secs=secs, note="53 papers, 4 workers on the lab machine")
