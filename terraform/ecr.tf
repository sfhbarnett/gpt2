resource "aws_ecr_repository" "fineweb" {
  name                 = "fineweb-processing"
  image_tag_mutability = "MUTABLE"

  image_scanning_configuration {
    scan_on_push = true
  }
}
