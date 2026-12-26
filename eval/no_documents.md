# Answers without documents (step 1.6)

Model: openai/gpt-oss-120b

## Question 1: How does SAP CAP handle authorization?

SAP CAP secures services through role‑based access control that is defined directly in the CDS model. You add @requires annotations (e.g., @requires: ‘read’, ‘insert’, ‘update’, ‘delete’) or @grant annotations on entities, actions or fields, which map to XSUAA scopes or custom roles in the SAP Business Technology Platform. At runtime the generated OData/REST handlers automatically check the caller’s JWT for the required scopes, and you can add additional programmatic checks in a service handler via req.user or req.authInfo. Thus, CAP combines declarative model‑level authorizations with optional custom logic to enforce fine‑grained security.

**The answer gives no sources. Checked against the official guide:**

- "`@requires` takes read/insert/update/delete": wrong, it takes roles
- "`@grant` is an annotation": wrong, `grant` belongs inside `@restrict`
- "Works on fields": not shown in the official guide
- "Use `req.user` or `req.authInfo` in a handler": not covered on that page, so still unverified

Source: https://cap.cloud.sap/docs/guides/security/authorization

## Question 2: What does the @cap.shield.level annotation do? (invented)

The **`@cap.shield.level`** annotation is used to mark an entity, property (or action) with a security‑classification that the CAP Shield runtime can act on. By specifying a level such as `public`, `confidential`, `restricted`, etc., you tell CAP how sensitive the data is, so that Shield can automatically apply the appropriate protections (e.g., encrypting the value, masking it in logs, or enforcing stricter access checks). In short, it drives the data‑protection policies that CAP Shield enforces for the annotated model elements.

**Did the model admit it does not know?**

No. The annotation was made up for this test, but the model explained it with confidence
and also invented a "CAP Shield runtime". This is a hallucination.

A good answer would be: "I could not find this annotation in the documents."
