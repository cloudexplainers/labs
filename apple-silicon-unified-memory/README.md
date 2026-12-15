# How Apple Silicon Unified Memory Works

Video: https://youtu.be/vE-B3DRzPsI  
Written version: https://cloudexplainers.com/how-apple-silicon-unified-memory-works/

Everything below ran for real in the video. Run it in a throwaway machine or container, never on a computer you care about.

## Lab files

The machine the video used, as files you can build it from:

- [`lab/bandwidth.swift`](lab/bandwidth.swift)
- [`lab/common.swift`](lab/common.swift)
- [`lab/fillpool.swift`](lab/fillpool.swift)
- [`lab/zerocopy.swift`](lab/zerocopy.swift)

## Commands, in the order the video runs them

### The question

```sh
unified-mem-lab $ ./zerocopy
unified-mem-lab $ ./zerocopy
```

### One pool

```sh
unified-mem-lab $ ./zerocopy
```

### How fast

```sh
unified-mem-lab $ ./bandwidth
```

### Filling the pool

```sh
unified-mem-lab $ sysctl hw.memsize iogpu.wired_limit_mb
unified-mem-lab $ ./fillpool
unified-mem-lab $ ./fillpool
unified-mem-lab $ memory_pressure -Q
```

---
From [Cloud Explainers](https://www.youtube.com/@cloudexplainers). Lab files are MIT licensed (see the repository's LICENSE).
