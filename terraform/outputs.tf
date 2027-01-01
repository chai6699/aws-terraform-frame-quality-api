output "alb_dns_name" {
  description = "Public DNS name of the load balancer"
  value       = aws_lb.main.dns_name
}

output "ecr_repository_url" {
  description = "ECR repository URL to tag/push the Docker image to"
  value       = aws_ecr_repository.app.repository_url
}

output "artefacts_bucket" {
  description = "S3 bucket for model artefacts / sample frames"
  value       = aws_s3_bucket.artefacts.bucket
}
