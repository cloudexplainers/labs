terraform {
  backend "s3" {
    bucket       = "piano-tfstate-20261130"
    key          = "piano-site/terraform.tfstate"
    region       = "us-east-1"
    use_lockfile = true
  }
}
