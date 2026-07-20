module "cors" {
  for_each = {
    "events" = {
      resource_id     = module.apigateway.events_resource_id
      allowed_methods = ["GET", "POST", "OPTIONS"]
    },
    "health" = {
      resource_id     = module.apigateway.health_resource_id
      allowed_methods = ["GET", "OPTIONS"]
    },
    "docs" = {
      resource_id     = module.apigateway.docs_resource_id
      allowed_methods = ["GET", "OPTIONS"]
    },
    "openapi" = {
      resource_id     = module.apigateway.openapi_resource_id
      allowed_methods = ["GET", "OPTIONS"]
    }
  }

  source          = "./modules/cors"
  rest_api_id     = module.apigateway.api_gateway_id
  resource_id     = each.value.resource_id
  allowed_methods = each.value.allowed_methods
  allowed_origins = "*"
}
