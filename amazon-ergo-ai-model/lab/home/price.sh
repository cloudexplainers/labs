#!/bin/sh
# Ask the AWS Price List API for one Bedrock price in us-east-1, e.g. ./price.sh amazon.ergo-1.0-mantle-input-tokens-global-standard
aws pricing get-products --region us-east-1 --service-code AmazonBedrock \
  --filters "Type=TERM_MATCH,Field=usagetype,Value=USE1-$1" \
  --query 'PriceList[0]' --output text \
  | jq -r '.terms.OnDemand[].priceDimensions[].description'
