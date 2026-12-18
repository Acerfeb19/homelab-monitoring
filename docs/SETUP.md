# Deployment guide

Run these commands in an SSH session on your Ubuntu monitoring computer. This repository does not change an existing deployment automatically.

## 1. Prepare and customize

Install prerequisites and clone:
```bash
sudo apt update
sudo apt install python3 curl git
git clone https://github.com/Acerfeb19/homelab-monitoring.git
cd homelab-monitoring
```

A private repository requires GitHub authentication for cloning.

Edit scripts/ark-check.py: replace 192.0.2.163 with your ARK VM address and confirm UDP query port 27015.
Edit systemd/proxmox-check.service: replace 192.0.2.200 with your Proxmox address.
Edit User=antonio in both services if your monitoring account differs.
The 192.0.2.0/24 addresses are documentation examples.

The double percent in the curl format is required because systemd interprets percent specifiers.

## 2. Store the webhook

Create a Discord webhook for your desired channel, then run:
```bash
umask 077
mkdir -p "$HOME/.config/homelab-monitor"
python3 -c 'import getpass,pathlib; p=pathlib.Path.home()/".config/homelab-monitor/discord-webhook"; p.write_text(getpass.getpass("Paste webhook URL: ").strip()+"\n"); p.chmod(0o600)'
```

Paste the URL only at the hidden prompt, then press Enter. Do not commit the URL, paste it into chat, or include it in screenshots. Use the canonical webhook URL without query parameters. If exposed, replace the webhook in Discord.

## 3. Install files

```bash
sudo install -m 755 scripts/ark-check.py /usr/local/bin/ark-check.py
sudo install -m 755 scripts/homelab-alert.py /usr/local/bin/homelab-alert.py
sudo install -m 644 systemd/*.service systemd/*.timer /etc/systemd/system/
sudo mkdir -p /etc/systemd/system/ark-check.service.d /etc/systemd/system/proxmox-check.service.d
sudo install -m 644 systemd/ark-check.service.d/alerts.conf /etc/systemd/system/ark-check.service.d/alerts.conf
sudo install -m 644 systemd/proxmox-check.service.d/alerts.conf /etc/systemd/system/proxmox-check.service.d/alerts.conf
sudo systemctl daemon-reload
sudo systemctl enable --now ark-check.timer proxmox-check.timer
sudo systemctl start ark-check.service proxmox-check.service
```

## 4. Check results

```bash
systemctl list-timers ark-check.timer proxmox-check.timer --no-pager --full
sudo journalctl -u ark-check.service -u proxmox-check.service -n 30 --no-pager
systemctl show ark-check.service proxmox-check.service -p Id -p Result -p ExecStopPost --no-pager
```

Expect HTTP 200 for the management page and "ARK query OK: received server info" for ARK. A oneshot service being inactive after a successful run is normal. The timers schedule subsequent runs.

For live logs:
```bash
sudo journalctl -u ark-check.service -u proxmox-check.service -f
```

Press Ctrl+C to leave live logs and regain the shell prompt. This does not stop monitoring.

## 5. Test Discord transitions

This deliberately sends two test messages. Use a unique label so live state is untouched. Run as the monitoring account:
```bash
label="TEST-ARK-$(date +%s)"
for result in exit-code exit-code exit-code success success; do
    SERVICE_RESULT="$result" python3 /usr/local/bin/homelab-alert.py "$label"
done
```

Expect one DOWN and one RECOVERED message. This tests the state tracker and delivery, not a live server outage. Do not delete live state files to simulate recovery.

## Troubleshooting

- UDP failure: confirm the VM address, query port, game process, and firewalls. TCP connectivity does not prove UDP service health.
- No alerts: inspect the journal for Discord delivery errors and check that the webhook belongs to the service account's home directory.
- NEXT missing immediately after enabling: wait for the first oneshot run to finish, then list timers again.
- ExitStopPost uses a leading minus so delivery failure does not replace the probe result; delivery errors still appear in the journal.
- Stop scheduling with sudo systemctl disable --now ark-check.timer proxmox-check.timer.
