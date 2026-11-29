# Amazon Bedrock vs OpenRouter: Which One Should You Use?

Video: https://youtu.be/C8AM9agQJaw  
Written version: https://cloudexplainers.com/amazon-bedrock-vs-openrouter-which-one-should-you-use/

Everything below ran for real in the video. Run it in a throwaway machine or container, never on a computer you care about.

## Lab files

The machine the video used, as files you can build it from:

- [`lab/Dockerfile`](lab/Dockerfile)
- [`lab/home/ask-busy.json`](lab/home/ask-busy.json)
- [`lab/home/ask-fallback.json`](lab/home/ask-fallback.json)
- [`lab/home/ask-switch.json`](lab/home/ask-switch.json)
- [`lab/home/ask.json`](lab/home/ask.json)
- [`lab/home/invoke-policy.json`](lab/home/invoke-policy.json)
- [`lab/home/msg.json`](lab/home/msg.json)

Build and open it (Docker):

```sh
docker build -t lab lab
docker run -it --rm lab bash
```

## Commands, in the order the video runs them

### One key, any model

```sh
# dave@laptop:~/assistant$
cat ask.json
OR=https://openrouter.ai/api/v1; H="Authorization: Bearer $OPENROUTER_API_KEY"
curl -s $OR/chat/completions -H "$H" -d @ask.json > reply.json
jq '{model, provider}' reply.json
jq -r '.choices[0].message.content' reply.json
curl -s https://openrouter.ai/api/v1/models | jq '.data | length'
diff ask.json ask-switch.json
curl -s $OR/chat/completions -H "$H" -d @ask-switch.json | jq -r '.model, .provider'
jq '.usage | {prompt_tokens, completion_tokens, cost}' reply.json
curl -s $OR/models | jq '.data[] | select(.id == "anthropic/claude-sonnet-4.5") | .pricing | {prompt, completion}'
curl -s $OR/chat/completions -H "$H" -d @ask-busy.json | jq '.error | {code, message}'
jq '.models' ask-fallback.json
curl -s $OR/chat/completions -H "$H" -d @ask-fallback.json | jq -r '.model, .provider'
curl -s $OR/key -H "$H" | jq '.data | {limit, usage}'
```

### Your AWS account

```sh
# dave@laptop:~/assistant$
aws sts get-caller-identity --query Arn --output text
aws configure list
aws bedrock list-foundation-models --by-provider anthropic --query 'modelSummaries[].modelId'
M=anthropic.claude-sonnet-4-5-20250929-v1:0
aws bedrock-runtime converse --model-id $M --messages file://msg.json --inference-config maxTokens=400 > breply.json
jq -r '.output.message.content[0].text' breply.json
jq '.usage' breply.json
cat invoke-policy.json
```

---
From [Cloud Explainers](https://www.youtube.com/@cloudexplainers). Lab files are MIT licensed (see the repository's LICENSE).
