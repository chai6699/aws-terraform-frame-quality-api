variable "region" {
  description = "AWS region"
  type        = string
  default     = "eu-west-2"
}

variable "project" {
  description = "Project name used for resource naming/tagging"
  type        = string
  default     = "frame-quality"
}

variable "image_tag" {
  description = "Container image tag in ECR"
  type        = string
  default     = "latest"
}

variable "alert_email" {
  description = "Optional email for CloudWatch alarm notifications (leave empty for none)"
  type        = string
  default     = ""
}
