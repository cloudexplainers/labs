# How AWS Bedrock Works

Video: https://youtu.be/I4F-9b_i1yc  
Written version: https://cloudexplainers.com/how-aws-bedrock-works/

Everything below ran for real in the video. Run it in a throwaway machine or container, never on a computer you care about.

## Lab files

The machine the video used, as files you can build it from:

- [`lab/Dockerfile`](lab/Dockerfile)
- [`lab/first_call.txt`](lab/first_call.txt)
- [`lab/home/ask.json`](lab/home/ask.json)
- [`lab/home/ben-1.json`](lab/home/ben-1.json)
- [`lab/home/ben-chat.json`](lab/home/ben-chat.json)
- [`lab/home/cancel.json`](lab/home/cancel.json)
- [`lab/home/draft.json`](lab/home/draft.json)
- [`lab/home/guardrail.json`](lab/home/guardrail.json)
- [`lab/home/price.sh`](lab/home/price.sh)
- [`lab/home/refund.json`](lab/home/refund.json)
- [`lab/home/system.json`](lab/home/system.json)
- [`lab/session-policy.json`](lab/session-policy.json)

Build and open it (Docker):

```sh
docker build -t lab lab
docker run -it --rm lab bash
```

## Commands, in the order the video runs them

### What Bedrock is

```sh
# ana@laptop:~/assistant$
aws bedrock list-foundation-models --query 'length(modelSummaries)'
aws bedrock list-foundation-models --query 'modelSummaries[].providerName' --output text | tr '\t' '\n' | sort | uniq -c | sort -rn | head -6
```

### The model ID

```sh
mac:~$ aws bedrock-runtime converse --model-id amazon.nova-micro-v1:0 ...
# ana@laptop:~/assistant$
cat ask.json
M=amazon.nova-2-lite-v1:0
aws bedrock-runtime converse --model-id $M --messages file://ask.json
aws bedrock get-inference-profile --inference-profile-identifier us.$M --query 'models[].modelArn' --output text | tr '\t' '\n'
M=us.$M
aws bedrock-runtime converse --model-id $M --messages file://ask.json > reply.json
jq -r '.output.message.content[0].text' reply.json | head -5
jq '{usage, metrics, stopReason}' reply.json
```

### What the model knows

```sh
# ana@laptop:~/assistant$
cat system.json
aws bedrock-runtime converse --model-id $M --system file://system.json --messages file://ask.json | jq -r '.output.message.content[0].text'
cat ben-1.json
aws bedrock-runtime converse --model-id $M --system file://system.json --messages file://ben-1.json --inference-config temperature=0 | jq -r '.output.message.content[0].text, .usage.inputTokens'
cat ben-chat.json
aws bedrock-runtime converse --model-id $M --system file://system.json --messages file://ben-chat.json --inference-config temperature=0 | jq -r '.output.message.content[0].text, .usage.inputTokens'
```

### Tokens and the bill

```sh
# ana@laptop:~/assistant$
./price.sh Nova2.0Lite-input-tokens
./price.sh Nova2.0Lite-output-tokens
```

### Guardrails

```sh
# ana@laptop:~/assistant$
cat guardrail.json
G=$(aws bedrock create-guardrail --cli-input-json file://guardrail.json --tags key=video,value=aws-bedrock-works --query guardrailId --output text); echo $G
GR=guardrailIdentifier=$G,guardrailVersion=DRAFT
cat refund.json
aws bedrock-runtime converse --model-id $M --guardrail-config $GR --messages file://refund.json | jq '{text: .output.message.content[0].text, stopReason, usage}'
cat draft.json
aws bedrock-runtime apply-guardrail --guardrail-identifier $G --guardrail-version DRAFT --source OUTPUT --content file://draft.json | jq -r '.action, .outputs[0].text'
```

### Ben's answer

```sh
# ana@laptop:~/assistant$
cat cancel.json
aws bedrock-runtime converse --model-id $M --guardrail-config $GR --system file://system.json --messages file://cancel.json --inference-config temperature=0 | jq -r '.output.message.content[0].text, .usage.inputTokens, .usage.outputTokens, .stopReason'
```

---
From [Cloud Explainers](https://www.youtube.com/@cloudexplainers). Lab files are MIT licensed (see the repository's LICENSE).
