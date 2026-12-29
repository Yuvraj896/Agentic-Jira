# Security Rules

- **Jira token (PAT):** keep it as `SecretStr` and only in `SessionStore`. Never log it, return it, write it to disk or put it in `.env`.
- **Permissions:** every Jira call uses the connected user's own token, so Jira decides what they may see. Do not add a shared token or cache one user's tickets for another.
- **Read-only:** `JiraClient` has no method that changes Jira, and the `jira-is-read-only` code rule rejects one. Changing that is a product decision.
- **OpenAI:** send only the question and `INSTRUCTIONS`. Keep `store=False`.
- **Generated JQL is untrusted.** It can only read with the user's own permissions. Always return it, so the user can see what ran.
- **Logs:** never log ticket text or a response body. Log validation errors with `include_input=False`.
- **Links from Jira:** pass on only `http` and `https` addresses.
- **Free text:** do not request `description` or `comment` without a clear need. Tickets have contained plaintext passwords.
- **Cookies:** the session cookie stays `HttpOnly` and `SameSite=Lax`.
