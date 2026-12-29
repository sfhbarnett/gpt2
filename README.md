

Hand written follow along of GPT2 implementation, just for fun!

## Setup

Use Terraform to create infrastucture in AWS. This creates an ECR, bucket for the data, and a role to use Sagemaker. 

```bash
cd terraform
terraform init
terraform plan
terraform apply -auto-aprove
```

## Download and prep data

Download the dataset and preprocess to produce tokenized .npy shards. This can been done locally before uploading to S3 with

```bash
uv run fineweb.py
aws s3 sync edu_fineweb10B s3://fineweb-training-data-{ACCOUNT_ID}/edu_fineweb10B
```

or via sagemaker with the following:

first build the image:
```bash
./build_and_push.sh
```
Then kick off the job with

```bash
HF_TOKEN=REPLACE_WITH_TOKEN uv run python submit_processing_job.py
```

## Smoke tests
set `ISLOCAL = 1` as an environment variable before running the script