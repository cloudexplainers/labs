# Your laptop for P197 "How the Amazon Ergo AI Model Works": a stock Ubuntu 24.04 with the AWS CLI v2 copied in
# from the official amazon/aws-cli image, plus curl, jq and bc from Ubuntu. The request files are in ~/ergo
# (lab/home). No key is baked in: demo.sh passes a one-hour session at run time.
FROM amazon/aws-cli AS aws
FROM ubuntu:24.04
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates curl jq less bc \
 && rm -rf /var/lib/apt/lists/* \
 && userdel -r ubuntu \
 && useradd -m -s /bin/bash dev \
 && touch /home/dev/.hushlogin
COPY --from=aws /usr/local/aws-cli /usr/local/aws-cli
RUN ln -s /usr/local/aws-cli/v2/current/bin/aws /usr/local/bin/aws
COPY --chown=dev:dev home /home/dev/ergo
CMD ["sleep", "infinity"]
