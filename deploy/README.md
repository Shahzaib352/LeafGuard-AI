# Deploying LeafGuard AI on AWS

One EC2 server (Ubuntu 24.04, Mumbai ap-south-1) runs everything:
Nginx (website + HTTPS) → Gunicorn (Django API) → PostgreSQL, with photos on the server disk.

## First time
1. Launch the EC2 server, attach an Elastic IP, point the DuckDNS domain to it.
2. Connect to the server (EC2 Instance Connect), then:
   ```
   git clone https://github.com/Shahzaib352/LeafGuard-AI.git /tmp/lg && bash /tmp/lg/deploy/setup.sh
   ```
3. Create the admin account:
   ```
   cd /opt/leafguard/backend && .venv/bin/python manage.py createsuperuser
   ```

## After every push to main
```
bash /opt/leafguard/deploy/update.sh
```

## Useful commands
- App log: `sudo journalctl -u leafguard -n 50`
- Restart the app: `sudo systemctl restart leafguard`
- Nginx log: `sudo tail -n 50 /var/log/nginx/error.log`
