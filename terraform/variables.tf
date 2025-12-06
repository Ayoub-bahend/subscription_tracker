variable "aws_region" {
  description = "Région AWS où déployer les ressources"
  type        = string
  default     = "eu-west-1"
}

variable "environment" {
  description = "Environnement (dev, staging, prod)"
  type        = string
  default     = "dev"

  validation {
    condition     = contains(["dev", "staging", "prod"], var.environment)
    error_message = "L'environnement doit être dev, staging ou prod."
  }
}

variable "project_name" {
  description = "Nom du projet"
  type        = string
  default     = "subtracker"
}

variable "vpc_cidr" {
  description = "CIDR block pour le VPC"
  type        = string
  default     = "10.0.0.0/16"
}

variable "eks_node_group_size" {
  description = "Taille du node group EKS (nombre d'instances)"
  type        = number
  default     = 2
}

variable "eks_instance_type" {
  description = "Type d'instance EC2 pour les nodes EKS"
  type        = string
  default     = "t3.medium"
}

variable "allowed_cidr_blocks" {
  description = "CIDR blocks autorisés pour accéder aux ressources"
  type        = list(string)
  default     = ["0.0.0.0/0"]  # Pour dev uniquement, restreindre en prod
}

