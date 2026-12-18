# Validation and operational limits

## Demonstrated during deployment

- SSH login to the Ubuntu OptiPlex from Windows.
- Proxmox web requests returned HTTP 200.
- Repeated systemd timer activations recorded successful Proxmox checks.
- ARK answered the Python UDP query with a server-info response.
- Repeated ARK timer activations completed successfully.
- An isolated transient failure probe returned connection refused and exit status 1 while live ARK checks remained successful.
- A separate test label produced DOWN after two failures and RECOVERED after success in Discord.
- Both live services showed successful results, notification hooks, and scheduled timers.

These observations came from project-session terminal output and screenshots. They are not a claim of continuous uptime or a fresh audit of the running machine. No live server shutdown was needed. Reboot persistence after timer installation was not demonstrated.

## Limits

- curl --fail accepts redirects; a passing result is not restricted to HTTP 200.
- --insecure skips TLS certificate validation.
- ARK checks the response header; it does not fully parse server details or prove players can join.
- Failed delivery leaves the prior state so another applicable check can retry. This is not guaranteed exactly-once delivery: a crash after sending can duplicate a notification.
- State replacement is atomic, but concurrent runs with the same label are not locked.
- A missed alert can remain missed if the condition changes before delivery succeeds.
- Notifications require internet access. External monitoring is needed to detect monitor power loss or total network loss.
- Failure detection takes roughly one to two check intervals plus probe timeouts.
