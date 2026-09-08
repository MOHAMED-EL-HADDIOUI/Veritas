terraform { required_version = ">= 1.6" }
variable "env" { default = "dev" }
resource "null_resource" "veritas" { triggers = { env = var.env } }
# Extend: AWS/Azure/GCP modules for pg, neo4j, opensearch, kafka, s3. Domain layer stays cloud-agnostic.
