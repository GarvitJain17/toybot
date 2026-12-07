#!/bin/bash
set -e

# JobBot AWS Deployment Script
# Usage: ./deploy.sh [create|update|delete]

ACTION=${1:-create}
FUNCTION_NAME="jobbot"
TABLE_NAME="jobbot"
ROLE_NAME="jobbot-lambda-role"
REGION=${AWS_REGION:-us-east-1}
ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text 2>/dev/null || echo "")

if [ -z "$ACCOUNT_ID" ]; then
    echo "❌ AWS credentials not configured. Run 'aws configure' first."
    exit 1
fi

echo "🚀 JobBot Deployment"
echo "===================="
echo "Action: $ACTION"
echo "Region: $REGION"
echo "Account: $ACCOUNT_ID"
echo ""

# Check required environment variables
if [ "$ACTION" = "create" ] || [ "$ACTION" = "update" ]; then
    if [ -z "$TG_TOKEN" ] || [ -z "$TG_CHAT" ]; then
        echo "❌ Required environment variables not set:"
        echo "   TG_TOKEN - Telegram bot token"
        echo "   TG_CHAT - Telegram chat ID"
        echo ""
        echo "Set them with:"
        echo "   export TG_TOKEN='your_token'"
        echo "   export TG_CHAT='your_chat_id'"
        exit 1
    fi
fi

WEBHOOK_SECRET=${WEBHOOK_SECRET:-$(openssl rand -hex 32)}

# Function to create DynamoDB table
create_dynamodb() {
    echo "📊 Creating DynamoDB table: $TABLE_NAME"
    
    if aws dynamodb describe-table --table-name $TABLE_NAME --region $REGION &>/dev/null; then
        echo "   ✅ Table already exists"
        return
    fi
    
    aws dynamodb create-table \
        --table-name $TABLE_NAME \
        --region $REGION \
        --attribute-definitions \
            AttributeName=pk,AttributeType=S \
            AttributeName=company,AttributeType=S \
            AttributeName=posted,AttributeType=N \
            AttributeName=gsi,AttributeType=S \
        --key-schema AttributeName=pk,KeyType=HASH \
        --billing-mode PAY_PER_REQUEST \
        --tags Key=Project,Value=JobBot \
        --global-secondary-indexes \
            '[{
                "IndexName": "company-posted",
                "KeySchema": [
                    {"AttributeName": "company", "KeyType": "HASH"},
                    {"AttributeName": "posted", "KeyType": "RANGE"}
                ],
                "Projection": {"ProjectionType": "ALL"}
            },
            {
                "IndexName": "all-posted",
                "KeySchema": [
                    {"AttributeName": "gsi", "KeyType": "HASH"},
                    {"AttributeName": "posted", "KeyType": "RANGE"}
                ],
                "Projection": {"ProjectionType": "ALL"}
            }]'
    
    echo "   ⏳ Waiting for table to be active..."
    aws dynamodb wait table-exists --table-name $TABLE_NAME --region $REGION
    
    echo "   🕐 Enabling TTL..."
    aws dynamodb update-time-to-live \
        --table-name $TABLE_NAME \
        --region $REGION \
        --time-to-live-specification "Enabled=true,AttributeName=ttl"
    
    echo "   ✅ DynamoDB table created"
}

# Function to create IAM role
create_iam_role() {
    echo "🔐 Creating IAM role: $ROLE_NAME"
    
    # Create trust policy
    cat > /tmp/trust-policy.json <<EOF
{
  "Version": "2012-10-17",
  "Statement": [{
    "Effect": "Allow",
    "Principal": {"Service": "lambda.amazonaws.com"},
    "Action": "sts:AssumeRole"
  }]
}
EOF
    
    # Create role
    if aws iam get-role --role-name $ROLE_NAME &>/dev/null; then
        echo "   ✅ Role already exists"
    else
        aws iam create-role \
            --role-name $ROLE_NAME \
            --assume-role-policy-document file:///tmp/trust-policy.json \
            --tags Key=Project,Value=JobBot
        
        echo "   ⏳ Waiting for role to be available..."
        sleep 10
    fi
    
    # Attach policies
    echo "   📋 Attaching policies..."
    aws iam attach-role-policy \
        --role-name $ROLE_NAME \
        --policy-arn arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole
    
    aws iam attach-role-policy \
        --role-name $ROLE_NAME \
        --policy-arn arn:aws:iam::aws:policy/AmazonDynamoDBFullAccess
    
    rm /tmp/trust-policy.json
    echo "   ✅ IAM role created"
}

# Function to package Lambda
package_lambda() {
    echo "📦 Packaging Lambda function..."
    
    # Clean up old package
    rm -rf package lambda.zip
    
    # Create package directory
    mkdir -p package
    
    # Install dependencies
    echo "   📥 Installing dependencies..."
    pip install --target ./package --quiet boto3 requests
    
    # Create ZIP
    echo "   🗜️  Creating deployment package..."
    cd package
    zip -r -q ../lambda.zip .
    cd ..
    
    # Add Lambda code
    zip -g -q lambda.zip handler.py bot.py
    
    echo "   ✅ Package created: $(du -h lambda.zip | cut -f1)"
}

# Function to create Lambda function
create_lambda() {
    echo "⚡ Creating Lambda function: $FUNCTION_NAME"
    
    ROLE_ARN="arn:aws:iam::${ACCOUNT_ID}:role/${ROLE_NAME}"
    
    if aws lambda get-function --function-name $FUNCTION_NAME --region $REGION &>/dev/null; then
        echo "   ⚠️  Function already exists, use 'update' to update it"
        return
    fi
    
    aws lambda create-function \
        --function-name $FUNCTION_NAME \
        --region $REGION \
        --runtime python3.11 \
        --handler handler.handler \
        --role $ROLE_ARN \
        --zip-file fileb://lambda.zip \
        --timeout 300 \
        --memory-size 512 \
        --tags Project=JobBot \
        --environment "Variables={
            TG_TOKEN=${TG_TOKEN},
            TG_CHAT=${TG_CHAT},
            GEMINI_KEY=${GEMINI_KEY:-},
            TABLE=${TABLE_NAME},
            WEBHOOK_SECRET=${WEBHOOK_SECRET}
        }"
    
    echo "   ✅ Lambda function created"
}

# Function to update Lambda function
update_lambda() {
    echo "🔄 Updating Lambda function: $FUNCTION_NAME"
    
    # Update code
    aws lambda update-function-code \
        --function-name $FUNCTION_NAME \
        --region $REGION \
        --zip-file fileb://lambda.zip
    
    echo "   ⏳ Waiting for update to complete..."
    aws lambda wait function-updated --function-name $FUNCTION_NAME --region $REGION
    
    # Update environment variables
    aws lambda update-function-configuration \
        --function-name $FUNCTION_NAME \
        --region $REGION \
        --environment "Variables={
            TG_TOKEN=${TG_TOKEN},
            TG_CHAT=${TG_CHAT},
            GEMINI_KEY=${GEMINI_KEY:-},
            TABLE=${TABLE_NAME},
            WEBHOOK_SECRET=${WEBHOOK_SECRET}
        }"
    
    echo "   ✅ Lambda function updated"
}

# Function to create EventBridge schedule
create_schedule() {
    echo "⏰ Creating EventBridge schedule (every 15 minutes)..."
    
    LAMBDA_ARN="arn:aws:lambda:${REGION}:${ACCOUNT_ID}:function:${FUNCTION_NAME}"
    
    # Create rule
    aws events put-rule \
        --name jobbot-scrape \
        --region $REGION \
        --schedule-expression "rate(15 minutes)" \
        --description "Run job scraper every 15 minutes" \
        --tags Key=Project,Value=JobBot
    
    # Add Lambda as target
    aws events put-targets \
        --rule jobbot-scrape \
        --region $REGION \
        --targets "Id=1,Arn=${LAMBDA_ARN}"
    
    # Grant permission
    aws lambda add-permission \
        --function-name $FUNCTION_NAME \
        --region $REGION \
        --statement-id jobbot-scrape \
        --action lambda:InvokeFunction \
        --principal events.amazonaws.com \
        --source-arn "arn:aws:events:${REGION}:${ACCOUNT_ID}:rule/jobbot-scrape" \
        2>/dev/null || echo "   ⚠️  Permission already exists"
    
    echo "   ✅ Schedule created"
}

# Function to create API Gateway
create_api_gateway() {
    echo "🌐 Creating API Gateway for /jobs command..."
    
    LAMBDA_ARN="arn:aws:lambda:${REGION}:${ACCOUNT_ID}:function:${FUNCTION_NAME}"
    
    # Create HTTP API
    API_ID=$(aws apigatewayv2 get-apis --region $REGION --query "Items[?Name=='jobbot-api'].ApiId" --output text)
    
    if [ -z "$API_ID" ]; then
        API_ID=$(aws apigatewayv2 create-api \
            --name jobbot-api \
            --region $REGION \
            --protocol-type HTTP \
            --target $LAMBDA_ARN \
            --tags Project=JobBot \
            --query ApiId --output text)
    fi
    
    API_ENDPOINT="https://${API_ID}.execute-api.${REGION}.amazonaws.com"
    
    # Grant API Gateway permission
    aws lambda add-permission \
        --function-name $FUNCTION_NAME \
        --region $REGION \
        --statement-id apigateway-invoke \
        --action lambda:InvokeFunction \
        --principal apigateway.amazonaws.com \
        --source-arn "arn:aws:execute-api:${REGION}:${ACCOUNT_ID}:${API_ID}/*/*" \
        2>/dev/null || echo "   ⚠️  Permission already exists"
    
    echo "   ✅ API Gateway created"
    echo "   📍 Endpoint: $API_ENDPOINT"
    echo ""
    echo "   🔧 Set Telegram webhook:"
    echo "   curl -X POST \"https://api.telegram.org/bot\${TG_TOKEN}/setWebhook\" \\"
    echo "     -H \"Content-Type: application/json\" \\"
    echo "     -d '{\"url\":\"${API_ENDPOINT}\",\"secret_token\":\"${WEBHOOK_SECRET}\"}'"
}

# Function to delete all resources
delete_resources() {
    echo "🗑️  Deleting JobBot resources..."
    
    # Delete EventBridge rule
    echo "   Deleting EventBridge rule..."
    aws events remove-targets --rule jobbot-scrape --region $REGION --ids 1 2>/dev/null || true
    aws events delete-rule --name jobbot-scrape --region $REGION 2>/dev/null || true
    
    # Delete API Gateway
    echo "   Deleting API Gateway..."
    API_ID=$(aws apigatewayv2 get-apis --region $REGION --query "Items[?Name=='jobbot-api'].ApiId" --output text)
    if [ -n "$API_ID" ]; then
        aws apigatewayv2 delete-api --api-id $API_ID --region $REGION
    fi
    
    # Delete Lambda function
    echo "   Deleting Lambda function..."
    aws lambda delete-function --function-name $FUNCTION_NAME --region $REGION 2>/dev/null || true
    
    # Delete IAM role
    echo "   Deleting IAM role..."
    aws iam detach-role-policy --role-name $ROLE_NAME --policy-arn arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole 2>/dev/null || true
    aws iam detach-role-policy --role-name $ROLE_NAME --policy-arn arn:aws:iam::aws:policy/AmazonDynamoDBFullAccess 2>/dev/null || true
    aws iam delete-role --role-name $ROLE_NAME 2>/dev/null || true
    
    # Don't delete DynamoDB (contains data)
    echo "   ⚠️  DynamoDB table NOT deleted (contains your job data)"
    echo "   💡 To delete manually: aws dynamodb delete-table --table-name $TABLE_NAME --region $REGION"
    
    # Clean up
    rm -rf package lambda.zip
    
    echo "   ✅ Resources deleted"
}

# Main execution
case $ACTION in
    create)
        create_dynamodb
        create_iam_role
        package_lambda
        create_lambda
        create_schedule
        create_api_gateway
        
        echo ""
        echo "✅ Deployment complete!"
        echo ""
        echo "📋 Next steps:"
        echo "   1. Set Telegram webhook (command above)"
        echo "   2. Test: /jobs in Telegram"
        echo "   3. Monitor logs: aws logs tail /aws/lambda/$FUNCTION_NAME --follow"
        echo "   4. First run is 'seed mode' - won't send notifications"
        ;;
    
    update)
        package_lambda
        update_lambda
        
        echo ""
        echo "✅ Update complete!"
        ;;
    
    delete)
        delete_resources
        ;;
    
    *)
        echo "❌ Invalid action: $ACTION"
        echo "Usage: ./deploy.sh [create|update|delete]"
        exit 1
        ;;
esac
