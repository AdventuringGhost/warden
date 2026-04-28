# Input variable definitions for the Warden infrastructure

variable "resource_group_name" {
  type        = string
  description = "Azure resource group name"
}

variable "location" {
  type        = string
  description = "Azure region"
  default     = "eastus"
}

variable "cluster_name" {
  type        = string
  description = "AKS cluster name"
  default     = "warden-aks"
}

variable "node_count" {
  type        = number
  description = "Initial system node pool size"
  default     = 2
}
