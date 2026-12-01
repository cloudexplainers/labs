# P196's lab image: two laptops, stock Ubuntu 24.04 (no systemd needed), one per person in the story.
#   ben  Ben's laptop: HashiCorp's apt list is added (the two lines from HashiCorp's install page); Terraform itself
#        is installed on camera with `sudo apt install terraform`.
#   ana  Ana's laptop: Terraform already installed from the same list.
# Both have the AWS CLI v2 from AWS's own installer (pinned). AWS keys are never baked in: demo_driver.py writes
# short-lived keys (sts assume-role, one hour) into each user's ~/.aws off camera.
FROM ubuntu:24.04
ARG TARGETARCH
ARG ROLE=ben
ARG AWSCLI=2.43.0
ARG TERRAFORM=1.17.2-1
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends sudo curl wget gnupg ca-certificates unzip less \
      nano git lsb-release procps \
 && userdel -r ubuntu \
 && useradd -m -s /bin/bash $ROLE \
 && echo "$ROLE ALL=(ALL) NOPASSWD:ALL" > /etc/sudoers.d/lab && chmod 440 /etc/sudoers.d/lab \
 && touch /home/$ROLE/.hushlogin
RUN arch=$([ "$TARGETARCH" = arm64 ] && echo aarch64 || echo x86_64) \
 && curl -fsSLo /tmp/awscliv2.zip "https://awscli.amazonaws.com/awscli-exe-linux-${arch}-${AWSCLI}.zip" \
 && cd /tmp && unzip -q awscliv2.zip && ./aws/install && rm -rf /tmp/aws /tmp/awscliv2.zip
# HashiCorp's install page for Ubuntu, word for word (developer.hashicorp.com/terraform/install)
RUN wget -O - https://apt.releases.hashicorp.com/gpg | gpg --dearmor -o /usr/share/keyrings/hashicorp-archive-keyring.gpg \
 && echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/hashicorp-archive-keyring.gpg] https://apt.releases.hashicorp.com $(grep -oP '(?<=UBUNTU_CODENAME=).*' /etc/os-release || lsb_release -cs) main" > /etc/apt/sources.list.d/hashicorp.list \
 && apt-get update \
 && if [ "$ROLE" = ana ]; then apt-get install -y terraform=$TERRAFORM; fi
CMD ["sleep", "infinity"]
