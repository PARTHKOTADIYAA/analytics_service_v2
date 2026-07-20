variable "region" {
  description = "AWS Region"
  type        = string
  default     = "ap-south-1"
}

variable "account_id" {
  description = "AWS Account ID"
  type        = string
}

variable "stage" {
  description = "Deployment Stage (dev/prod)"
  type        = string
}

variable "db_username" {
  description = "IAM DB username for the analytics Lambda"
  type        = string
}

variable "db_name" {
  description = "Database/schema name where user_behavior_events lives"
  type        = string
}
