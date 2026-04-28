variable "subscription_id" {
  type        = string
  description = "Azure subscription ID"
}

variable "location" {
  type        = string
  description = "Azure region for all resources"
  default     = "eastus"
}

variable "project_name" {
  type        = string
  description = "Short project name used as a prefix for all resource names"
  default     = "warden"
}

variable "aks_node_vm_size" {
  type        = string
  description = "VM SKU for the AKS system node pool"
  default     = "Standard_D2s_v3"
}
