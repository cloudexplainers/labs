# Terraform vs Ansible: Which One Should You Use?

Video: https://youtu.be/4PyNJUUxuGE  
Written version: https://cloudexplainers.com/terraform-vs-ansible-which-one-should-you-use/

Everything below ran for real in the video. Run it in a throwaway machine or container, never on a computer you care about.

## Lab files

The machine the video used, as files you can build it from:

- [`lab/Dockerfile`](lab/Dockerfile)

Build and open it (Docker):

```sh
docker build -t lab lab
docker run -it --rm lab bash
```

## Commands, in the order the video runs them

### Two tools, two jobs

```sh
# dev@laptop:~/infra$
terraform apply
curl 10.20.0.2
```

### Terraform builds

```sh
# dev@laptop:~/infra$
terraform state list
jq '.resources[].instances[].attributes | {name, id}' terraform.tfstate
docker ps --filter network=web --format '{{.Names}}  {{.ID}}'
```

### Ansible sets up

```sh
# dev@laptop:~/infra$
cd ~/config
# dev@laptop:~/config$
ls
cat inventory.ini
ansible-playbook site.yml
curl -s 10.20.0.2; curl -s 10.20.0.3
ansible-playbook site.yml
```

### Break a server

```sh
# dev@laptop:~/config$
docker rm -f web2
ansible-playbook site.yml
# dev@laptop:~/infra$
terraform plan
terraform apply
# dev@laptop:~/config$
ansible-playbook site.yml
curl -s 10.20.0.3
```

### The overlap trap

```sh
# dev@laptop:~/shortcut$
terraform apply
curl -s 10.20.0.4
grep tee main.tf
terraform plan
# dev@laptop:~/config$
grep content: site.yml
ansible-playbook site.yml
curl -s 10.20.0.2; curl -s 10.20.0.3
ansible-doc -l amazon.aws | grep -E '^amazon.aws.ec2_(instance|vpc_net) '
```

### Use both

```sh
# dev@laptop:~/infra$
terraform apply
terraform output -raw inventory > ../config/inventory.ini
# dev@laptop:~/config$
cat inventory.ini
ansible-playbook site.yml
curl -s 10.20.0.5
```

---
From [Cloud Explainers](https://www.youtube.com/@cloudexplainers). Lab files are MIT licensed (see the repository's LICENSE).
