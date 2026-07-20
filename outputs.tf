output "lambda_function_name" {
  description = "Name of the Lambda function"
  value       = module.lambda.function_name
}

output "api_gateway_id" {
  description = "ID of the analytics service API Gateway"
  value       = module.apigateway.api_gateway_id
}

output "api_gateway_invoke_url" {
  description = "Invoke URL for the analytics service API Gateway"
  value       = module.apigateway.api_gateway_invoke_url
}

output "api_routes" {
  description = "API routes configuration"
  value = {
    lambda_invoke_arn = module.lambda.invoke_arn
    routes = {
      "POST /events" = {
        authorization = "NONE"
      }
      "GET /health" = {
        authorization = "NONE"
      }
    }
  }
}
