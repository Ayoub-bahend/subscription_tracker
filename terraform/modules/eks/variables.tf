variable "cluster_name" {
  description = "Nom du cluster EKS"
  type        = string
}

variable "vpc_id" {
  description = "ID du VPC"
  type        = string
}

variable "subnet_ids" {
  description = "IDs des subnets privés"
  type        = list(string)
}

variable "environment" {
  description = "Environnement (dev, staging, prod)"
  type        = string
}

variable "node_group_size" {
  description = "Taille du node group"
  type        = number
  default     = 2
}

