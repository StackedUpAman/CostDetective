terraform {
  required_providers {
    null = {
      source  = "hashicorp/null"
      version = "~> 3.2"
    }
  }
}

variable "max_nodes" {
  type    = number
  default = 5
}

resource "null_resource" "cluster_autoscaler" {
  triggers = {
    max_nodes = var.max_nodes
  }
}