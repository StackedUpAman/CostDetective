variable "max_nodes" {
  default = 5
}

resource "null_resource" "cluster_scaler" {
  triggers = {
    max_nodes = var.max_nodes
  }
}