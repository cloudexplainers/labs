# Terraform: Full Tutorial for Beginners

Video: https://youtu.be/2EyAlkNteik  
Written version: https://cloudexplainers.com/terraform-full-tutorial-for-beginners/

Everything below ran for real in the video. Run it in a throwaway machine or container, never on a computer you care about.

## Lab files

The machine the video used, as files you can build it from:

- [`lab/Dockerfile`](lab/Dockerfile)
- [`lab/piano-site/backend.tf`](lab/piano-site/backend.tf)
- [`lab/piano-site/main.tf`](lab/piano-site/main.tf)
- [`lab/piano-site/outputs.tf`](lab/piano-site/outputs.tf)
- [`lab/piano-site/terraform.tfvars`](lab/piano-site/terraform.tfvars)
- [`lab/piano-site/variables.tf`](lab/piano-site/variables.tf)
- [`lab/piano-site/web.sh`](lab/piano-site/web.sh)
- [`lab/piano-site/web.tf`](lab/piano-site/web.tf)

Build and open it (Docker):

```sh
docker build -t lab lab
docker run -it --rm lab bash
```

## Commands, in the order the video runs them

### One line, one server

```sh
# ben@laptop:~/piano-site$
terraform plan
```

### Install Terraform

```sh
# ben@laptop:~$
sudo apt install -y terraform
```

### Your first resource

```sh
# ben@laptop:~$
mkdir piano-site && cd piano-site
# ben@laptop:~/piano-site$
cat main.tf
terraform plan
terraform init
ls -a
terraform plan
terraform apply
terraform apply
```

### The state file

```sh
# ben@laptop:~/piano-site$
terraform apply
ls
head -n 16 terraform.tfstate
terraform state list
```

### A real web server

```sh
# ben@laptop:~/piano-site$
cat variables.tf
cat outputs.tf
terraform validate
terraform validate
terraform fmt
terraform plan
terraform apply
terraform output
curl -s http://54.172.142.44 | head -n 12
terraform state list
```

### Variables and outputs

```sh
# ben@laptop:~/piano-site$
terraform plan -var instance_type=t3.small
```

### Update or replace

```sh
# ben@laptop:~/piano-site$
terraform plan
terraform apply
curl -s http://34.236.143.237 | grep served
```

### Changes outside Terraform

```sh
# ana@laptop:~$
aws ec2 authorize-security-group-ingress --group-name piano-web --protocol tcp --port 22 --cidr 0.0.0.0/0 --query Return
# ben@laptop:~/piano-site$
terraform plan
```

### Working as a team

```sh
# ben@laptop:~/piano-site$
aws s3 mb s3://piano-tfstate-20261130
cat backend.tf
terraform init -migrate-state
# ana@laptop:~/piano-site$
terraform init
# ben@laptop:~/piano-site$
cat terraform.tfvars
terraform apply
# ana@laptop:~/piano-site$
terraform plan
# ben@laptop:~/piano-site$
curl -s http://100.30.254.250 | grep served
```

### Clean up

```sh
# ben@laptop:~/piano-site$
terraform destroy
terraform state list
```

---
From [Cloud Explainers](https://www.youtube.com/@cloudexplainers). Lab files are MIT licensed (see the repository's LICENSE).
