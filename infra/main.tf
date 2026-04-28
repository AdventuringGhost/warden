# Always run `terraform plan` and get explicit approval before applying any changes.

data "azurerm_client_config" "current" {}

resource "azurerm_resource_group" "warden" {
  name     = "${var.project_name}-rg"
  location = var.location
}

resource "azurerm_kubernetes_cluster" "warden" {
  name                = "${var.project_name}-aks"
  location            = azurerm_resource_group.warden.location
  resource_group_name = azurerm_resource_group.warden.name
  dns_prefix          = var.project_name

  default_node_pool {
    name       = "system"
    node_count = 1
    vm_size    = var.aks_node_vm_size
  }

  identity {
    type = "SystemAssigned"
  }
}

resource "azurerm_key_vault" "warden" {
  name                = "${var.project_name}-kv"
  location            = azurerm_resource_group.warden.location
  resource_group_name = azurerm_resource_group.warden.name
  tenant_id           = data.azurerm_client_config.current.tenant_id
  sku_name            = "standard"

  enable_rbac_authorization  = true
  soft_delete_retention_days = 7
  purge_protection_enabled   = false
}

# Grant the AKS kubelet identity read access to Key Vault secrets.
resource "azurerm_role_assignment" "aks_kv_secrets_user" {
  scope                = azurerm_key_vault.warden.id
  role_definition_name = "Key Vault Secrets User"
  principal_id         = azurerm_kubernetes_cluster.warden.kubelet_identity[0].object_id
}
