output "vpc_id" {
  description = "ID du VPC"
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

output "cluster_security_group_id" {
  description = "ID du security group du cluster EKS"
  value       = module.eks.cluster_security_group_id
}

