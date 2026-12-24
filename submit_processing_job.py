import os
import json
import subprocess
import boto3
from sagemaker.core.helper.session_helper import Session
from sagemaker.core.processing import ScriptProcessor, ProcessingOutput
from sagemaker.core.shapes.shapes import ProcessingS3Output

# pull outputs from terraform
tf = subprocess.check_output(["terraform", "output", "-json"], cwd="terraform")
tf_outputs = json.loads(tf)
role_arn = tf_outputs["sagemaker_role_arn"]["value"]
bucket = tf_outputs["s3_bucket_name"]["value"]
image_uri = tf_outputs["ecr_repository_url"]["value"] + ":latest"

sess = Session(boto_session=boto3.Session(region_name="eu-west-2"))

processor = ScriptProcessor(
    image_uri=image_uri,
    command=["python3"],
    role=role_arn,
    instance_type="ml.c5.9xlarge",  # 36 vCPUs
    instance_count=1,
    volume_size_in_gb=100,
    base_job_name="fineweb-tokenize",
    sagemaker_session=sess,
    env={"HF_TOKEN": os.environ["HF_TOKEN"]},
)

processor.run(
    code="fineweb.py",
    outputs=[
        ProcessingOutput(
            output_name="shards",
            s3_output=ProcessingS3Output(
                s3_uri=f"s3://{bucket}/edu_fineweb10B/",
                local_path="/opt/ml/processing/output",
                s3_upload_mode="EndOfJob",
            ),
        )
    ],
    arguments=["--output-dir", "/opt/ml/processing/output"],
    wait=True,
    logs=True,
)
