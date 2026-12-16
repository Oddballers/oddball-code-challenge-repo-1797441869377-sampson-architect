terraform {
  required_version = ">= 1.5.0"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

provider "aws" {
  region = var.aws_region
}

variable "aws_region" {
  type        = string
  description = "AWS region for deployment"
  default     = "us-east-1"
}

variable "environment" {
  type        = string
  description = "Deployment environment"
  default     = "dev"
}

variable "data_classification" {
  type        = string
  description = "Compliance classification for the workload"
  default     = "confidential"
}

locals {
  common_tags = {
    Application        = "account-data-platform"
    Role               = "architect-challenge"
    Environment        = var.environment
    DataClassification = var.data_classification
    ManagedBy          = "terraform"
  }
}

resource "aws_s3_bucket" "etl_artifacts" {
  bucket = "account-data-platform-${var.environment}-artifacts"

  tags = local.common_tags
}

resource "aws_db_subnet_group" "accounts" {
  name       = "accounts-${var.environment}"
  subnet_ids = ["subnet-12345678", "subnet-87654321"]

  tags = local.common_tags
}

resource "aws_rds_cluster" "accounts" {
  cluster_identifier      = "accounts-${var.environment}"
  engine                  = "aurora-postgresql"
  master_username         = "platform_admin"
  master_password         = "replace-in-real-deployments"
  skip_final_snapshot     = true
  backup_retention_period = 7
  db_subnet_group_name    = aws_db_subnet_group.accounts.name
  storage_encrypted       = true

  tags = local.common_tags
}

resource "aws_msk_serverless_cluster" "events" {
  cluster_name = "accounts-events-${var.environment}"

  vpc_config {
    subnet_ids         = ["subnet-12345678", "subnet-87654321"]
    security_group_ids = ["sg-12345678"]
  }

  client_authentication {
    sasl {
      iam {
        enabled = true
      }
    }
  }

  tags = local.common_tags
}

resource "aws_lambda_function" "etl_processor" {
  function_name = "accounts-etl-${var.environment}"
  role          = "arn:aws:iam::123456789012:role/service-role/accounts-etl-role"
  handler       = "main.handler"
  runtime       = "python3.11"
  filename      = "build/etl.zip"
  timeout       = 60

  environment {
    variables = {
      ENVIRONMENT         = var.environment
      DATA_CLASSIFICATION = var.data_classification
      DB_CLUSTER_ID       = aws_rds_cluster.accounts.cluster_identifier
      EVENT_CLUSTER_ARN   = aws_msk_serverless_cluster.events.arn
    }
  }

  tags = local.common_tags
}
