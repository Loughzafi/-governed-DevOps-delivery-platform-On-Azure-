# Decision 0001: Keep the first slice focused on delivery

- **Status:** Accepted for the reference slice
- **Decision:** Use Azure Pipelines for reusable build/package/deploy stages and a small standard-library Python API as the consumer. Deploy to existing Linux App Services without provisioning infrastructure.
- **Alternatives considered:** A framework-heavy application, a complete application landing zone, and a slot-based canary/blue-green rollout.
- **Reasoning:** The project is intended to demonstrate delivery standards rather than a particular hosting architecture. A dependency-free service makes local validation cheap, while an Azure App Service task demonstrates a concrete deployment boundary. Existing targets avoid accidental cloud spend.
- **Trade-offs:** Azure deployments require operator-provisioned resources and approvals. No live cloud result, automated rollback, or canary is demonstrated. Direct deployment has less release isolation than a slot-based design.
- **Revisit when:** A configured Azure subscription and target environments are available, or when availability requirements justify slots, automated health thresholds, and an infrastructure lifecycle.
