# LOADORA security baseline

- Public registration can create only `user` or `company` accounts. Create the first administrator with the server operator CLI.
- JWT signing requires a strong, explicit `SECRET_KEY`. Generate it with `python -c "import secrets; print(secrets.token_urlsafe(48))"`.
- CORS origins are configured in `CORS_ORIGINS`; never use `*` in production.
- Never execute `seed.py` against public/production databases: it creates predictable demonstration accounts and sample data.
- Change any existing default/demo credentials immediately and revoke old sessions by rotating the JWT signing key.
- PostgreSQL enforces short-window limits on registration and login, and records administrative changes in an audit table.
- Configure TLS at the public reverse proxy and trust forwarded client IPs only from that proxy. Company verification requires the operator to review the company's documents.
