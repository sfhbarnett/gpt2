import os
import json
import subprocess
import boto3
from sagemaker.core.helper.session_helper import Session
from sagemaker.core.training.configs import InputData, OutputDataConfig, SourceCode, Compute
from sagemaker.train.model_trainer import ModelTrainer
from sagemaker.train.distributed import Torchrun

os.environ["SAGEMAKER_VALIDATE_ROLE"] = "false"

# pull outputs from terraform
tf = subprocess.check_output(["terraform", "output", "-json"], cwd="terraform")
tf_outputs = json.loads(tf)
role_arn = tf_outputs["sagemaker_role_arn"]["value"]
bucket = tf_outputs["s3_bucket_name"]["value"]

sess = Session(boto_session=boto3.Session(profile_name="sandbox", region_name="eu-west-2"))

# PyTorch 2.5.1, CUDA 12.4, Python 3.11 — AWS DLC for eu-west-2
image_uri = "763104351884.dkr.ecr.eu-west-2.amazonaws.com/pytorch-training:2.5.1-gpu-py311-cu124-ubuntu22.04-sagemaker"

trainer = ModelTrainer(
    sagemaker_session=sess,
    role=role_arn,
    training_image=image_uri,
    source_code=SourceCode(
        source_dir="training_src",
        entry_script="train_gpt2.py",
        requirements="requirements.txt",
    ),
    distributed=Torchrun(process_count_per_node=4),
    compute=Compute(
        instance_type="ml.g5.12xlarge",
        instance_count=1,
        volume_size_in_gb=500,
    ),
    output_data_config=OutputDataConfig(
        s3_output_path=f"s3://{bucket}/checkpoints/",
    ),
    base_job_name="gpt2-ddp",
)

trainer.train(
    input_data_config=[
        InputData(
            channel_name="training",
            data_source=f"s3://{bucket}/edu_fineweb10B/",
        )
    ],
    wait=True,
    logs=True,
)
