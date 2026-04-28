terraform {
  required_version = ">= 1.7.0"

  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "~> 4.0"
    }
    kubernetes = {
      source  = "hashicorp/kubernetes"
      version = "~> 2.29"
    }
  }
}

provider "azurerm" {
  subscription_id = var.subscription_id

  features {
    resource_group {
      prevent_deletion_if_contains_resources = false
    }
  }
}

provider "kubernetes" {
  host = azurerm_kubernetes_cluster.warden.kube_config[0].host

  client_certificate     = base64decode(azurerm_kubernetes_cluster.warden.kube_config[0].client_certificate)
  client_key             = base64decode(azurerm_kubernetes_cluster.warden.kube_config[0].client_key)
  cluster_ca_certificate = base64decode(azurerm_kubernetes_cluster.warden.kube_config[0].cluster_ca_certificate)
}
