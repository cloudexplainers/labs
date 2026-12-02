# Sent with `colab exec`: unpack the lab, install peft, start run_lab.py in the background (a long exec gets cut off).
import os, subprocess, sys
ARGS = os.environ.get("LAB_ARGS", "__ARGS__").split()
if subprocess.run(["pgrep", "-f", "run_lab.py"], capture_output=True).returncode == 0:
    print("already running")
else:
    if "--resume" not in ARGS:
        subprocess.run("rm -rf /content/helpbot && mkdir -p /content/helpbot && tar xzf /content/helpbot.tgz -C /content/helpbot", shell=True, check=True)
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "peft"], check=False)
    # Colab ships an old torchao that the current peft refuses to load next to; the lab doesn't use it.
    subprocess.run([sys.executable, "-m", "pip", "uninstall", "-y", "-q", "torchao"], check=False)
    subprocess.Popen(["python3", "-u", "run_lab.py", *ARGS], cwd="/content/helpbot", stdout=open("/content/lab.log", "w"),
                     stderr=subprocess.STDOUT, start_new_session=True)
    print("started", ARGS)
