terraform {
  required_version = ">= 1.5.0"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }

  # Backend S3 pour le state (optionnel pour dev, recommandé pour prod)
  # backend "s3" {
  #   bucket = "subtracker-terraform-state"
  #   key    = "terraform.tfstate"
  #   region = "eu-west-1"
  # }
}

provider "aws" {
  region = var.aws_region

  default_tags {
    tags = {
      Project     = "SubTracker"
      ManagedBy   = "Terraform"
      Environment = var.environment
    }
  }
}

# Data source pour récupérer les AZs disponibles
data "aws_availability_zones" "available" {
  state = "available"
}

# Module VPC
module "vpc" {
  source = "./modules/vpc"

  vpc_cidr            = var.vpc_cidr
  availability_zones  = slice(data.aws_availability_zones.available.names, 0, 2)
  environment         = var.environment
  project_name        = var.project_name
}

# Module EKS
module "eks" {
  source = "./modules/eks"

  cluster_name    = var.project_name
  vpc_id          = module.vpc.vpc_id
  subnet_ids      = concat(module.vpc.private_subnet_ids, module.vpc.public_subnet_ids)
  environment     = var.environment
  node_group_size = var.eks_node_group_size

  depends_on = [module.vpc]
}

# Module ECR
module "ecr" {
  source = "./modules/ecr"

  repositories = [
    "${var.project_name}-backend",
    "${var.project_name}-frontend"
  ]
  environment = var.environment
}

# Outputs
output "vpc_id" {
  description = "ID du VPC créé"
  value       = module.vpc.vpc_id
}

output "eks_cluster_endpoint" {
  description = "Endpoint du cluster EKS"
  value       = module.eks.cluster_endpoint
}

output "eks_cluster_name" {
  description = "Nom du cluster EKS"
  value       = module.eks.cluster_name
}

output "ecr_repository_urls" {
  description = "URLs des repositories ECR"
  value       = module.ecr.repository_urls
}

