terraform {
  required_version = ">= 1.5.0"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }

  # DÉCOMMENTEZ ET CONFIGUREZ CECI MAINTENANT :
  backend "s3" {
    bucket = "subtracker-tf-state"  # <--- METTEZ LE NOM EXACT CRÉÉ À L'ÉTAPE 2
    key    = "subscription_tracker/terraform/terraform.tfstate"      # Le chemin du fichier dans le bucket
    region = "eu-west-3"                         # La région choisie à l'étape 2
    encrypt = true                               # Pour chiffrer le fichier
  }
}