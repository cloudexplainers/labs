# pip and uv, three times each in turn: a fresh environment, an empty cache, the same four packages
cd "$W"; PK="pandas matplotlib django jupyter"
[ -x tools/bin/uv ] || { python3 -m venv tools && ./tools/bin/pip install -q uv 2>/dev/null; }
./tools/bin/uv --version; 
for i in 1 2 3; do
 rm -rf ep && python3 -m venv ep
 s=$(date +%s.%N); ./ep/bin/pip install -q --no-cache-dir --disable-pip-version-check $PK; e=$(date +%s.%N); echo "pip: $(echo "scale=1;($e-$s)/1" | bc) s, $(ls -d ep/lib/python*/site-packages/*.dist-info | wc -l) packages"
 rm -rf eu cache && python3 -m venv --without-pip eu
 s=$(date +%s.%N); ./tools/bin/uv pip install -q --python eu/bin/python --cache-dir cache $PK; e=$(date +%s.%N); echo "uv: $(echo "scale=1;($e-$s)/1" | bc) s, $(ls -d eu/lib/python*/site-packages/*.dist-info | wc -l) packages"
 rm -rf eu cache && python3 -m venv --without-pip eu
 s=$(date +%s.%N); ./tools/bin/uv pip install -q --compile-bytecode --python eu/bin/python --cache-dir cache $PK; e=$(date +%s.%N); echo "uv, also preparing every file as pip does: $(echo "scale=1;($e-$s)/1" | bc) s"
done
