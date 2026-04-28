# AKS cluster, Azure Key Vault, and supporting resources — always run `terraform plan` and get approval before apply

data "azurerm_client_config" "current" {}

resource "azurerm_resource_group" "warden" {
  name     = var.resource_group_name
  location = var.location
}

resource "azurerm_kubernetes_cluster" "warden" {
  name                = var.cluster_name
  location            = azurerm_resource_group.warden.location
  resource_group_name = azurerm_resource_group.warden.name
  dns_prefix          = var.cluster_name

  default_node_pool {
    name       = "system"
    node_count = var.node_count
    vm_size    = "Standard_D2s_v3"
  }

  identity {
    type = "SystemAssigned"
  }
}

resource "azurerm_key_vault" "warden" {
  name                = "${var.cluster_name}-kv"
  location            = azurerm_resource_group.warden.location
  resource_group_name = azurerm_resource_group.warden.name
  tenant_id           = data.azurerm_client_config.current.tenant_id
  sku_name            = "standard"

  access_policy {
    tenant_id = data.azurerm_client_config.current.tenant_id
    object_id = data.azurerm_client_config.current.object_id
    secret_permissions = ["Get", "List", "Set", "Delete"]
  }
}
