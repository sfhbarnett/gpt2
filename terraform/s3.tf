data "aws_caller_identity" "current" {}

resource "aws_s3_bucket" "fineweb" {
  bucket = "fineweb-training-data-${data.aws_caller_identity.current.account_id}"
}

resource "aws_s3_bucket_versioning" "fineweb" {
  bucket = aws_s3_bucket.fineweb.id
  versioning_configuration {
    status = "Disabled"
  }
}

resource "aws_s3_bucket_server_side_encryption_configuration" "fineweb" {
  bucket = aws_s3_bucket.fineweb.id
  rule {
    apply_server_side_encryption_by_default {
      sse_algorithm = "AES256"
    }
  }
}

resource "aws_s3_bucket_public_access_block" "fineweb" {
  bucket                  = aws_s3_bucket.fineweb.id
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}
