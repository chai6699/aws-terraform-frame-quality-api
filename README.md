# Driver Camera Frame Quality API — AWS + Terraform

A one-day project that connects your ML work to cloud engineering: before a
driver-alert detection model runs, this API checks whether a camera frame is
usable — flagging low light and blur, the same low-light problem you fixed in
your Accurate Info Solution role.

**Stack:** Python/FastAPI in Docker, Amazon ECR, ECS Fargate behind an
Application Load Balancer, VPC with two public subnets, S3 artefact bucket,
IAM least-privilege roles, CloudWatch logs/alarm — all provisioned with
Terraform in `eu-west-2` (London).

```mermaid
flowchart LR
  Client -->|HTTP :80| ALB[Application Load Balancer]
  ALB -->|health check /health| ECS[ECS Fargate task<br/>FastAPI container :8000]
  ECR[Amazon ECR] -->|image pull| ECS
  ECS --> CW[CloudWatch Logs + CPU alarm]
  ECS -.->|task role: read-only| S3[S3 artefact bucket]
```

## Why this project (interview story)

- Relevant: frame quality gating for a driver-alert system; low light was a
  real failure mode in your ML Engineer role.
- Cloud evidence: VPC, security groups, ALB, ECS Fargate, ECR, IAM, S3,
  CloudWatch — core Solutions Architect topics, built not just studied.
- Monitoring/load testing: reuse your Kubernetes project skills — load test
  the ALB endpoint and watch CloudWatch.

## Cost warning — read first

ALB + Fargate are **not** free tier. Expect roughly a few pence per hour
while running; deploy, test, screenshot, then `terraform destroy` the same
day. Set an AWS Budgets alert (e.g. £5) before you start. Never commit AWS
keys; use `aws configure` / SSO locally and GitHub OIDC in CI.

## Prerequisites check (15 min)

```sh
aws --version && aws sts get-caller-identity   # your account, eu-west-2
terraform -version                             # >= 1.5
docker --version && docker ps                  # daemon running
python3 --version                              # >= 3.11
```

If you do not have an AWS account yet, create one, enable MFA on root,
create an IAM user/role for CLI use, and set the budget alert first.

## Build steps

### 1. Run it locally (30 min)

```sh
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt pytest httpx
pytest -q
uvicorn app.main:app --reload --port 8000
# in another terminal:
curl localhost:8000/health
curl -F "file=@your-test-frame.jpg" localhost:8000/analyse
```

Checkpoint: you can explain every threshold in `app/analysis.py`
(brightness = mean grayscale value; blur = variance of image gradients —
low variance means few sharp edges).

### 2. Containerise (20 min)

```sh
docker build -t frame-quality-api .
docker run --rm -p 8000:8000 frame-quality-api
curl localhost:8000/health
```

### 3. Provision AWS with Terraform (60–90 min)

Read `terraform/main.tf` top to bottom first — be able to say what each
resource does and why the ECS security group only accepts traffic from the
ALB security group.

```sh
cd terraform
terraform init
terraform fmt -check && terraform validate
terraform plan    # read every line; expect VPC, ALB, ECS, ECR, S3, IAM, CW
terraform apply   # type yes only after reading the plan
terraform output  # note alb_dns_name and ecr_repository_url
```

The ECS service will initially fail to pull an image — that is expected,
because ECR is still empty. Continue to step 4.

### 4. Push the image and deploy (30 min)

```sh
aws ecr get-login-password --region eu-west-2 | \
  docker login --username AWS --password-stdin <account-id>.dkr.ecr.eu-west-2.amazonaws.com
docker tag frame-quality-api:latest <ecr_repository_url>:latest
docker push <ecr_repository_url>:latest
aws ecs update-service --cluster frame-quality --service frame-quality \
  --force-new-deployment --region eu-west-2
curl http://<alb_dns_name>/health
curl -F "file=@your-test-frame.jpg" http://<alb_dns_name>/analyse
```

Checkpoint: test with a dark photo and a blurred photo; confirm
`low_light` / `blurry` flags flip as expected.

### 5. Evidence + load test (30 min)

- Screenshot: ALB target healthy, ECS service running, CloudWatch logs,
  CPU alarm, `terraform plan` showing no changes after apply.
- Load test: send ~200 requests with a small Python/`hey`/`ab` run, record
  p50/p95 latency and error rate in this README. Do not invent numbers.
- Write 5 bullet points: one design choice, one thing that broke, how you
  debugged it, one cost decision, one improvement (HTTPS/ACM, private
  subnets + NAT, autoscaling, remote state).

### 6. Destroy (5 min)

```sh
cd terraform && terraform destroy
```

Confirm in the console that the ALB and ECS service are gone.

## Stretch goals (after today, in order)

1. Remote Terraform state: S3 backend + DynamoDB lock table.
2. GitHub Actions deploy via OIDC (no stored AWS keys): build, push to ECR,
   update ECS service. CI test workflow is already in `.github/workflows/`.
3. HTTPS with ACM + Route 53; private subnets for ECS tasks.
4. Store analysed frames/results in S3/DynamoDB via the task role.
5. Swap the rule-based checks for your real detection model behind the
   same API.


## Deployment results (1 January 2027)

Deployed to `eu-west-2` (London) with Terraform: 26 resources created
(VPC, 2 public subnets, IGW, security groups, ECR, S3 artefact bucket,
IAM execution/task roles, ECS Fargate service behind an ALB, CloudWatch
logs and CPU alarm). Image built with Docker and pushed to ECR; ECS
service reached steady state with a healthy ALB target.

Verified live responses:

| Test frame | Brightness | Blur score | low_light | blurry |
|---|---:|---:|---|---|
| Dark solid | 10.0 | 0.0 | true | true |
| Checkerboard | 210.0 | 3600.0 | false | false |
| Smooth gradient | 185.0 | 1.2 | false | true |

`GET /health` returned `{"status":"ok"}`.

Load test (Python stdlib, 10 workers, 200 `GET /health` requests):
200 succeeded, 0 errors, p50 latency 18 ms, p95 latency 104 ms.

Cost control: a $5/month AWS Budget with email alerts was created before
deployment. All 26 resources were destroyed with `terraform destroy` in
the same session (~17 minutes total runtime) and verified gone
(no ALB, ECS cluster or ECR repository remaining), so running cost was
a few cents.

Design notes: public subnets with a public IP on the task avoid NAT
Gateway cost for a short-lived project; the ECS security group only
accepts traffic from the ALB security group; the task role can only read
the S3 artefact bucket. Production improvements: HTTPS with ACM,
private subnets, remote Terraform state, GitHub Actions deploy via OIDC.
