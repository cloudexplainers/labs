# How the Amazon Ergo AI Model Works

Video: https://youtu.be/7QWb2Rwu2Ek  
Written version: https://cloudexplainers.com/how-the-amazon-ergo-ai-model-works/

Everything below ran for real in the video. Run it in a throwaway machine or container, never on a computer you care about.

## Lab files

The machine the video used, as files you can build it from:

- [`lab/Dockerfile`](lab/Dockerfile)
- [`lab/home/ask.json`](lab/home/ask.json)
- [`lab/home/ask.txt`](lab/home/ask.txt)
- [`lab/home/chat`](lab/home/chat)
- [`lab/home/guide.json`](lab/home/guide.json)
- [`lab/home/guide.txt`](lab/home/guide.txt)
- [`lab/home/price.sh`](lab/home/price.sh)
- [`lab/session-policy.json`](lab/session-policy.json)

Build and open it (Docker):

```sh
docker build -t lab lab
docker run -it --rm lab bash
```

## Commands, in the order the video runs them

### A trillion parameters, one second

```sh
# dev@laptop:~/ergo$
cat ask.json
aws bedrock-runtime converse --model-id amazon.ergo-1.0 --messages file://ask.json
```

### Your first call

```sh
# dev@laptop:~/ergo$
aws bedrock list-inference-profiles --query "inferenceProfileSummaries[?contains(inferenceProfileId,'ergo')].inferenceProfileId" --output text | tr '\t' '\n'
M=global.amazon.ergo-1.0
aws bedrock-runtime converse --model-id $M --messages file://ask.json > reply.json
jq -r '.output.message.content[].text // empty' reply.json
jq -r '.output.message.content[].text // empty' reply.json | wc -w
jq -c '{in: .usage.inputTokens, out: .usage.outputTokens, ms: .metrics.latencyMs}' reply.json
```

### How Ergo is built

```sh
# dev@laptop:~/ergo$
curl -sL https://huggingface.co/Amazon-FMR/Ergo/resolve/main/config.json | jq -c '{num_experts, num_experts_per_tok, num_hidden_layers, max_position_embeddings}'
```

### Open weights

```sh
# dev@laptop:~/ergo$
curl -s https://huggingface.co/api/models/Amazon-FMR/Ergo | jq '{id, license: .cardData.license_name, parameters: .safetensors.total, bytes: .usedStorage}'
curl -s https://huggingface.co/api/models/Amazon-FMR/Ergo | jq .usedStorage | numfmt --to=si --round=nearest
curl -s https://huggingface.co/api/models/Amazon-FMR/Ergo | jq '[.siblings[].rfilename | select(endswith(".safetensors"))] | length'
curl -sL https://huggingface.co/Amazon-FMR/Ergo/resolve/main/LICENSE.md | grep -o 'free of charge' | head -1
curl -sL https://huggingface.co/Amazon-FMR/Ergo/resolve/main/LICENSE.md | grep -o 'exceeds US$[0-9,]*'
```

### It always reasons first

```sh
# dev@laptop:~/ergo$
jq -c '[.output.message.content[] | keys[0]]' reply.json
./chat none ask.txt
./chat low guide.txt
./chat max guide.txt
```

### Speed and the bill

```sh
# dev@laptop:~/ergo$
aws bedrock-runtime converse --model-id $M --messages file://guide.json > guide-reply.json
jq -c '{in: .usage.inputTokens, out: .usage.outputTokens, ms: .metrics.latencyMs}' guide-reply.json
jq '.usage.outputTokens * 1000 / .metrics.latencyMs | floor' guide-reply.json
./price.sh amazon.ergo-1.0-mantle-input-tokens-global-standard
./price.sh amazon.ergo-1.0-mantle-output-tokens-global-standard
jq '(.usage.inputTokens * 0.001 + .usage.outputTokens * 0.003) / 1000' guide-reply.json
```

---
From [Cloud Explainers](https://www.youtube.com/@cloudexplainers). Lab files are MIT licensed (see the repository's LICENSE).
