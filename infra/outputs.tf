# Output values: cluster kubeconfig, Key Vault URI, and node resource group

output "kube_config" {
  value     = azurerm_kubernetes_cluster.warden.kube_config_raw
  sensitive = true
}

output "key_vault_uri" {
  value = azurerm_key_vault.warden.vault_uri
}

output "node_resource_group" {
  value = azurerm_kubernetes_cluster.warden.node_resource_group
}
