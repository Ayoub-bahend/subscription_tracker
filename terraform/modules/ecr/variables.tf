variable "repositories" {
  description = "Liste des noms de repositories ECR à créer"
  type        = list(string)
}

variable "environment" {
  description = "Environnement (dev, staging, prod)"
  type        = string
}

