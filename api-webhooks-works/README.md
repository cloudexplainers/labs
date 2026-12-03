# How API Webhooks Work

Video: https://youtu.be/i1NO61EMgX8  
Written version: https://cloudexplainers.com/how-api-webhooks-work/

Everything below ran for real in the video. Run it in a throwaway machine or container, never on a computer you care about.

## Lab files

The machine the video used, as files you can build it from:

- [`lab/Dockerfile`](lab/Dockerfile)
- [`lab/app/deliveries`](lab/app/deliveries)
- [`lab/app/fake.json`](lab/app/fake.json)
- [`lab/app/hook1.py`](lab/app/hook1.py)
- [`lab/app/hook2.py`](lab/app/hook2.py)
- [`lab/app/hook2_json.py`](lab/app/hook2_json.py)
- [`lab/app/hook3.py`](lab/app/hook3.py)
- [`lab/app/hook4.py`](lab/app/hook4.py)
- [`lab/app/poll.sh`](lab/app/poll.sh)

Build and open it (Docker):

```sh
docker build -t lab lab
docker run -it --rm lab bash
```

## Commands, in the order the video runs them

### Polling vs a webhook

```sh
# dev@laptop:~/work$
poll.sh
```

### Your first webhook

```sh
# dev@laptop:~/work$
cloudflared tunnel --url localhost:5000 > ~/tunnel.log 2>&1 &
URL=$(grep -o 'https://[a-z0-9-]*\.trycloudflare\.com' ~/tunnel.log); echo $URL
# dev@laptop:~/app$
python3 hook.py
# dev@laptop:~/work$
export HOOK=$(gh api repos/$REPO/hooks --jq .id \
  -f config[url]=$URL/webhook -f config[content_type]=json \
  -f config[secret]=$(cat ~/.hook-secret) -f events[]=push); echo $HOOK
jq '.body | {zen, hook_id}' ~/app/last.json
echo '<p>New: gift cards</p>' >> index.html
git commit -qam "Add gift cards" && git push -q
jq '.headers | with_entries(select(.key | test("^X-(Github|Hub)"; "i")))' ~/app/last.json
jq '.body | {ref, after, message: .head_commit.message}' ~/app/last.json
deliveries 2
```

### Anyone can call your URL

```sh
# dev@laptop:~/work$
cat fake.json
curl -X POST $URL/webhook -H 'X-GitHub-Event: push' --json @fake.json -w ' %{http_code}\n'
curl -X POST $URL/webhook -H 'X-GitHub-Event: push' --json @fake.json -w ' %{http_code}\n'
git commit -qam "Holiday hours" && git push -q
deliveries 1
```

### Answer within 10 seconds

```sh
# dev@laptop:~/work$
deliveries 1
gh api repos/$REPO/hooks/$HOOK/deliveries --jq '.[0].status'
deliveries 1
```

### Missed and repeated deliveries

```sh
# dev@laptop:~/work$
git commit -qam "Phone number" && git push -q
deliveries 1
deliveries 3
ID=$(gh api repos/$REPO/hooks/$HOOK/deliveries --jq '.[0].id'); echo $ID
gh api -X POST repos/$REPO/hooks/$HOOK/deliveries/$ID/attempts
gh api -X POST repos/$REPO/hooks/$HOOK/deliveries/$ID/attempts
deliveries 3
```

---
From [Cloud Explainers](https://www.youtube.com/@cloudexplainers). Lab files are MIT licensed (see the repository's LICENSE).
