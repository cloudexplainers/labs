# Starts the whole shop on this machine. SIGNED=1 bash up.sh makes the shop check webhook signatures.
cd "$(dirname "$0")"; PY=${PY:-python3}; W=/tmp/api-lab; mkdir -p /tmp/api-lab
$PY -m grpc_tools.protoc -I. --python_out=$W --grpc_python_out=$W kitchen.proto
export PYTHONPATH=$W PYTHONDONTWRITEBYTECODE=1
start() { n=$1; shift; setsid $PY "$@" >$W/$n.log 2>&1 & echo $! >$W/$n.pid; }
start shop -m uvicorn shop:app --port 8000 --log-level warning
start stream -m uvicorn stream:app --port 8001 --log-level warning
start kitchen kitchen.py
start tap tap.py
sleep 3; curl -s -o /dev/null -w 'shop %{http_code}\n' localhost:8000/pizzas/3
