# Dave's laptop for P194 "Amazon Bedrock vs OpenRouter": a stock Ubuntu 24.04 with the AWS CLI v2 copied in from
# the official amazon/aws-cli image, plus curl and jq from Ubuntu. Dave keeps the maintenance assistant's test
# requests in ~/assistant (the JSON files in lab/home).
FROM amazon/aws-cli AS aws
FROM ubuntu:24.04
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates curl jq less \
 && rm -rf /var/lib/apt/lists/* \
 && userdel -r ubuntu \
 && useradd -m -s /bin/bash dave \
 && touch /home/dave/.hushlogin
COPY --from=aws /usr/local/aws-cli /usr/local/aws-cli
RUN ln -s /usr/local/aws-cli/v2/current/bin/aws /usr/local/bin/aws
COPY --chown=dave:dave home /home/dave/assistant
CMD ["sleep", "infinity"]
