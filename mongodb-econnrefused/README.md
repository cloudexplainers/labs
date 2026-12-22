# How to Fix ECONNREFUSED 127.0.0.1:27017 (MongoDB Database)

Video: https://youtu.be/3vgnuPZ7l9E  
Written version: https://cloudexplainers.com/how-to-fix-econnrefused-127-0-0-1-27017-mongodb-database/

Everything below ran for real in the video. Run it in a throwaway machine or container, never on a computer you care about.

## Lab files

The machine the video used, as files you can build it from:

- [`lab/Dockerfile`](lab/Dockerfile)
- [`lab/app/app.js`](lab/app/app.js)
- [`lab/app/package.json`](lab/app/package.json)

Build and open it (Docker):

```sh
docker build -t lab lab
docker run -it --rm lab bash
```

## Commands, in the order the video runs them

---
From [Cloud Explainers](https://www.youtube.com/@cloudexplainers). Lab files are MIT licensed (see the repository's LICENSE).
