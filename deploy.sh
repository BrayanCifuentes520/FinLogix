set -euo pipefail
: "${CLIENT:?Configurar CLIENT_CIDR}"
aws sts get-caller-identity --query Account
aws cloudformation deploy --template-file storage.yaml --stack-name finlogix-storage --no-fail-on-empty-changeset
output(){
  aws cloudformation describe-stacks --stack-name "$1" --query "Stacks[0].Outputs[?OutputKey=='$2'].OutputValue | [0]" --output text
}
bucket=$(output finlogix-storage Bucket)
digest=$(sha256sum images.gz | cut -d' ' -f1)
aws s3 cp images.gz "s3://$bucket/releases/$GITHUB_SHA/images.gz" --no-progress
aws cloudformation deploy --stack-name finlogix --template-file template.yaml --capabilities CAPABILITY_IAM --no-fail-on-empty-changeset --parameter-overrides "Bucket=$bucket" "Release=$GITHUB_SHA" "Digest=$digest" "Client=$CLIENT" "ExistingProfile=${PROFILE:-}"
for name in WebGroup ApiGroup; do
  group=$(output finlogix "$name")
  for attempt in {1..60}; do
    count=$(aws elbv2 describe-target-health --target-group-arn "$group" --query "length(TargetHealthDescriptions[?TargetHealth.State=='healthy'])")
    if [ "$count" = 2 ]; then break; fi
    sleep 10
  done
  test "$count" = 2
done
echo "http://$(output finlogix DNS)"
