# Contributing

Thanks for helping improve the Governed Delivery Platform reference project.

## Before opening a pull request

1. Keep changes scoped and do not commit credentials, tenant-specific identifiers, customer data, or raw operational logs.
2. Run the tests and promotion simulation from the repository root in PowerShell:

   ```powershell
   $env:PYTHONPATH = "src"
   python -m unittest discover -s tests -v
   python -m unittest discover -s samples\second_service\tests -v
   python scripts\simulate_promotion.py
   python scripts\simulate_promotion.py --service second_service
   ```

3. If you change pipeline YAML, parse all YAML files and verify Azure Pipelines task/schema behavior in a test project.
4. If you change Bicep, run `az bicep build`, inspect `az deployment group what-if`, and record what was not tested. Do not deploy billable resources without approval.
5. Update the README and evidence log when supported behavior or measured results change. Clearly distinguish local checks from Azure runs.

## Pull requests

Describe the user need, implementation, alternatives/trade-offs, test commands and results, Azure resources or costs involved, and any unverified behavior. Include only sanitized evidence.
