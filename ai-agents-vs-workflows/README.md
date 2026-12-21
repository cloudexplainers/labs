# AI Agents vs Workflows: Which One Should You Use?

Video: https://youtu.be/du5_7mpFIjg  
Written version: https://cloudexplainers.com/ai-agents-vs-workflows-which-one-should-you-use/

Everything below ran for real in the video. Run it in a throwaway machine or container, never on a computer you care about.

## Lab files

The machine the video used, as files you can build it from:

- [`lab/app/agent.py`](lab/app/agent.py)
- [`lab/app/hybrid.py`](lab/app/hybrid.py)
- [`lab/app/llm.py`](lab/app/llm.py)
- [`lab/app/store.py`](lab/app/store.py)
- [`lab/app/support.py`](lab/app/support.py)
- [`lab/app/tickets.json`](lab/app/tickets.json)
- [`lab/app/workflow.py`](lab/app/workflow.py)

## Commands, in the order the video runs them

### Who picks the next step

```sh
# dev@helpdesk:~/app$
support workflow 4817
support agent 4817
```

### The same easy job

```sh
# dev@helpdesk:~/app$
support bench workflow routine --runs 3
support bench agent routine --runs 3
```

### A messy ticket

```sh
# dev@helpdesk:~/app$
support workflow 4821
support agent 4821
support bench workflow messy --runs 3
support bench agent messy --runs 3
```

### When a tool breaks

```sh
# dev@helpdesk:~/app$
CARRIER_DOWN=1 support agent 4825
CARRIER_DOWN=1 support agent --max-steps 4 4825
```

### The middle path

```sh
# dev@helpdesk:~/app$
CARRIER_DOWN=1 support hybrid 4825
```

---
From [Cloud Explainers](https://www.youtube.com/@cloudexplainers). Lab files are MIT licensed (see the repository's LICENSE).
