# Hermes - Security and Testing Knowledge Base

This knowledge pack is a curated index of engineering references and defensive review topics.
It is not model fine-tuning and does not claim that the local LLM has been trained on these sources.

## Security references
- OWASP Top 10: https://owasp.org/www-project-top-ten/
- OWASP API Security: https://owasp.org/www-project-api-security/
- CWE: https://cwe.mitre.org/
- NIST SSDF: https://csrc.nist.gov/Projects/ssdf
- CISA Known Exploited Vulnerabilities: https://www.cisa.gov/known-exploited-vulnerabilities-catalog
- OSV: https://osv.dev/

Review areas:
- Authentication and authorization boundaries.
- Input validation and output encoding.
- Parameterized database queries.
- Secret management and credential rotation.
- Secure transport and certificate validation.
- CORS, security headers and production configuration.
- Safe process execution and dependency risk.

## Testing references
- JUnit 5: https://junit.org/junit5/docs/current/user-guide/
- Mockito: https://site.mockito.org/
- Spring Boot testing: https://docs.spring.io/spring-boot/reference/testing/
- pytest: https://docs.pytest.org/
- Python unittest: https://docs.python.org/3/library/unittest.html
- Vitest: https://vitest.dev/guide/
- Jest: https://jestjs.io/docs/getting-started

Review areas:
- Arrange, Act, Assert structure.
- Behavior-focused assertions.
- Positive, negative and boundary scenarios.
- Exception and validation behavior.
- Isolation of units and controlled dependencies.
- Integration tests for persistence and external boundaries.
- Regression tests for fixed defects.
- Coverage reports as a signal, not a quality guarantee.

## Evaluation policy
Every rule must have positive and negative fixtures.
A rule is not considered reliable merely because it detects its own demonstration example.
Measure false positives and false negatives against projects not used to create the rule.
