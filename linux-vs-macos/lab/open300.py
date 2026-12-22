files = []
try:
    for i in range(300):
        files.append(open("notes.txt"))
    print("opened 300 files")
except OSError as e:
    print(f"stopped at {len(files)}: {e}")
