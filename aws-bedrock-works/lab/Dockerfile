# Ana's laptop for P193 "How AWS Bedrock Works": a stock Ubuntu 24.04 with the AWS CLI v2 copied in from
# the official amazon/aws-cli image, plus curl and jq from Ubuntu. Ana keeps her studio assistant's
# requests in ~/assistant (the JSON files in lab/home).
FROM amazon/aws-cli AS aws
FROM ubuntu:24.04
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates curl jq less bc \
 && rm -rf /var/lib/apt/lists/* \
 && userdel -r ubuntu \
 && useradd -m -s /bin/bash ana \
 && touch /home/ana/.hushlogin
COPY --from=aws /usr/local/aws-cli /usr/local/aws-cli
RUN ln -s /usr/local/aws-cli/v2/current/bin/aws /usr/local/bin/aws
COPY --chown=ana:ana home /home/ana/assistant
CMD ["sleep", "infinity"]
