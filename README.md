# Homelab Monitoring

A lightweight monitoring project running on a Dell OptiPlex with Ubuntu Server. It checks the Proxmox web interface and an ARK game server every minute, then sends Discord notifications after two consecutive failures and when service recovers.

## Technologies

Python 3 standard library, Linux/Ubuntu, systemd services and timers, curl, HTTP/HTTPS, UDP sockets, Steam A2S_INFO, Discord webhooks, SSH, and journalctl.

## How it works

- Proxmox: curl requests the HTTPS management page with a five-second timeout.
- ARK: Python sends an A2S_INFO UDP query, handles a challenge response, and checks for a server-info response header.
- Scheduling: independent systemd oneshot services run approximately every minute.
- Notifications: ExecStopPost passes systemd's SERVICE_RESULT to a Python state tracker. Two failures trigger one DOWN alert; the next success triggers RECOVERED.
- State persists in the monitoring user's home directory. Webhook credentials stay outside the repository.

## Repository provenance

These files reconstruct the configuration developed and demonstrated in the project session. They were not exported from the running OptiPlex. Documentation uses example addresses and the account name antonio; review these before installation.

## Setup

See [the deployment guide](docs/SETUP.md) for installation, webhook configuration, validation, and troubleshooting. See [validation and limitations](docs/VALIDATION.md) for what was demonstrated.

## Scope

This is service availability monitoring. A successful Proxmox page response does not verify VM health. An ARK query reply does not verify gameplay. Discord delivery requires a working internet connection. The monitor cannot report its own power or network failure without an external heartbeat.

Proxmox's example uses curl --insecure for a self-signed certificate. This disables certificate identity verification; configure a trusted CA and remove the option when possible.

Built with AI assistance; the project owner deployed the configuration, ran checks, and verified notification delivery.
