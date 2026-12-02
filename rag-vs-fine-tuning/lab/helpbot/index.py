"""RAG, step 1: cut the documents into paragraphs and store one embedding for each."""
import glob, time
import numpy as np
from common import INDEX, embed

start = time.time()
files, chunks = [], []
for path in sorted(glob.glob("docs/*.md")):
    for para in open(path).read().split("\n\n"):
        para = para.strip()
        if para and not para.startswith("#"):
            files.append(path)
            chunks.append(para)
vectors = embed(chunks)
np.savez(INDEX, vectors=vectors, files=np.array(files), chunks=np.array(chunks))
print(f"{len(chunks)} chunks from {len(set(files))} files, {vectors.shape[1]} numbers each")
print(f"indexed in {time.time() - start:.1f} s")
