# CineVerse Security Model

## Identity

Amazon Cognito provides the hosted sign-in experience and JWTs. The web client is public and uses Authorization Code + PKCE, so no client secret is embedded in the browser.

## API authorization

- Public: catalog reads.
- Authenticated: create movies, update owned movies, read/write personal watchlist.
- Admin: delete movies and update other users' movies.

Authorization is enforced at both API Gateway and Lambda. Lambda does not trust a frontend-only “logged in” flag.

## Data protection

S3 blocks public access and is readable through CloudFront OAC. DynamoDB is encrypted at rest and uses point-in-time recovery. Application logs use a bounded retention period.

## Secrets

No AWS credentials or movie API keys are required by the current architecture. Runtime frontend configuration contains only public endpoints and a Cognito public client ID.

## Threats considered

- Direct public S3 access: blocked.
- Unauthorized writes: Cognito authorizer + Lambda identity checks.
- Cross-user watchlist access: partitioned by Cognito `sub`.
- Catalog deletion by normal users: admin group required.
- Client-side HTML injection: movie metadata is escaped before DOM insertion.
- Token leakage through persistent storage: tokens are held in session storage for the browser session.

For a larger public deployment, add AWS WAF, stricter API throttling, centralized alerting, a custom domain/ACM certificate and formal penetration testing.

## Cost-conscious scanner exceptions

The Checkov workflow keeps fail-on-findings behavior for the controls it evaluates. It excludes only checks that do not match this portfolio application's current architecture:

- **Public catalog GET methods:** movie browsing and individual movie details are intentionally public. Watchlist and catalog write operations remain protected by the Cognito authorizer, and delete operations are restricted to the administrators group.
- **S3 access logging and CloudFront WAF/access logging:** the frontend bucket contains static assets only. The project is a low-traffic demo; additional log storage and WAF introduce recurring costs. Enable these controls before a public production launch.
- **DynamoDB and CloudWatch Logs customer-managed KMS keys:** DynamoDB and log groups use AWS-managed encryption. No customer-managed key policy or separation-of-duties requirement is part of this demo.
- **Lambda VPC attachment:** the API function calls DynamoDB and other public AWS service endpoints and has no private VPC dependency. Attaching a VPC would require additional network design and potentially NAT or interface-endpoint costs.
- **Lambda DLQ:** API Gateway invokes the Lambda synchronously, so errors are returned to the caller rather than delivered through an asynchronous event queue.
- **Lambda environment-variable CMK:** environment variables contain table names and the CloudFront origin, not credentials or secrets.
- **API Gateway cache and X-Ray tracing:** these are optional cost/observability enhancements. The project has access logging and CloudWatch log retention; caching and trace ingestion can be added if measured traffic justifies them.
- **CloudFront default-certificate TLS scanner false positive:** the distribution explicitly sets MinimumProtocolVersion to TLSv1.2_2021. Checkov 3.4.17 does not recognize that property alongside the CloudFront-managed default certificate, so only that check is excluded.

These exceptions are not production security claims. The template retains private S3 origin access through OAC, HTTPS redirection, DynamoDB point-in-time recovery and encryption, least-privilege IAM, API access logs, Cognito authorization for protected operations, and bounded Lambda concurrency.
