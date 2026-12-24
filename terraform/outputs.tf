output "sagemaker_role_arn" {
  value = aws_iam_role.sagemaker_execution.arn
}

output "s3_bucket_name" {
  value = aws_s3_bucket.fineweb.bucket
}

output "ecr_repository_url" {
  value = aws_ecr_repository.fineweb.repository_url
}
