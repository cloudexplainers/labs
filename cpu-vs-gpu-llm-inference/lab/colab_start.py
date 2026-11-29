# Starts colab_lab.py on the Colab VM in the background (a long `colab exec` gets cut off), then returns.
# A run already going is left alone, so a retried start never starts a second copy.
import os, subprocess
if subprocess.run(["pgrep", "-f", "colab_lab.py"], capture_output=True).returncode == 0:
    print("already running")
else:
    if os.path.exists("/content/lab.log"):
        os.rename("/content/lab.log", "/content/lab.prev.log")
    subprocess.Popen(["python3", "-u", "/content/lab/colab_lab.py"], stdout=open("/content/lab.log", "w"),
                     stderr=subprocess.STDOUT, start_new_session=True)
    print("started")
