output "kube_config" {
  description = "Raw kubeconfig for the AKS cluster"
  value       = azurerm_kubernetes_cluster.warden.kube_config_raw
  sensitive   = true
}

output "key_vault_uri" {
  description = "URI of the Key Vault (set as AZURE_KEY_VAULT_URL in the agent)"
  value       = azurerm_key_vault.warden.vault_uri
}

output "resource_group_name" {
  description = "Name of the resource group containing all Warden resources"
  value       = azurerm_resource_group.warden.name
}

output "aks_cluster_name" {
  description = "Name of the AKS cluster"
  value       = azurerm_kubernetes_cluster.warden.name
}
