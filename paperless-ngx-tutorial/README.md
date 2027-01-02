# Paperless-ngx: Full Tutorial for Beginners

Video: https://youtu.be/hluAMOX58rQ  
Written version: https://cloudexplainers.com/paperless-ngx-full-tutorial-for-beginners/

Everything below ran for real in the video. Run it in a throwaway machine or container, never on a computer you care about.

## Lab files

The machine the video used, as files you can build it from:

- [`lab/README.md`](lab/README.md)
- [`lab/answers.json`](lab/answers.json)
- [`lab/api.py`](lab/api.py)
- [`lab/arrivals.py`](lab/arrivals.py)
- [`lab/eaten.py`](lab/eaten.py)
- [`lab/finish_filing.py`](lab/finish_filing.py)
- [`lab/habits.py`](lab/habits.py)
- [`lab/install.py`](lab/install.py)
- [`lab/mail.py`](lab/mail.py)
- [`lab/new_papers.py`](lab/new_papers.py)
- [`lab/papers.py`](lab/papers.py)
- [`lab/pile.py`](lab/pile.py)
- [`lab/receipt.tsv`](lab/receipt.tsv)
- [`lab/retag.py`](lab/retag.py)
- [`lab/shell.py`](lab/shell.py)
- [`lab/teach.py`](lab/teach.py)
- [`lab/teach_both.sh`](lab/teach_both.sh)
- [`lab/unfile.py`](lab/unfile.py)
- [`lab/wipe.py`](lab/wipe.py)

## Commands, in the order the video runs them

You need Docker. Everything runs on your own computer, and the papers are made up by `lab/papers.py`. `docker compose down -v` deletes all of the data: only run it here, or after a tested backup. `lab/README.md` says what each file is.

### A cabinet that reads

```sh
bash -c "$(curl --location --silent --show-error https://raw.githubusercontent.com/paperless-ngx/paperless-ngx/main/install-paperless-ngx.sh)"
docker compose ps
cat docker-compose.yml
```

### The whole drawer

```sh
ls ~/scans | wc -l
cp ~/scans/* consume/
ls consume | wc -l
```

### The dentist in the car

```sh
docker compose exec webserver document_retagger --tags
docker compose exec webserver document_retagger --tags --overwrite
```

### Delete everything

```sh
docker compose exec webserver document_exporter ../export
ls export | head -6
cp -r export ~/usb/
docker compose down -v
docker compose up -d
docker compose exec webserver document_importer ../export
0 3 * * 0 cd ~/paperless-ngx && docker compose exec -T webserver document_exporter ../export
docker compose pull
docker compose up -d
```

---
From [Cloud Explainers](https://www.youtube.com/@cloudexplainers). Lab files are MIT licensed (see the repository's LICENSE).
