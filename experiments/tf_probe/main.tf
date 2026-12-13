terraform {
  required_providers {
    null = { source = "hashicorp/null" }
  }
}

variable "max_nodes" {
  default = 5
}

resource "null_resource" "nodes" {
  triggers = {
    max_nodes = var.max_nodes
  }
}