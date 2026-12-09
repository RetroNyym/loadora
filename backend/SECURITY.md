# LOADORA security baseline

- Public registration can create only `user` or `company` accounts. Admin promotion must occur through a separately authenticated, audited administrator workflow.
- JWT signing requires a strong, explicit `SECRET_KEY`. Generate it with `python -c "import secrets; print(secrets.token_urlsafe(48))"`.
- CORS origins are configured in `CORS_ORIGINS`; never use `*` in production.
- Never execute `seed.py` against public/production databases: it creates predictable demonstration accounts and sample data.
- Change any existing default/demo credentials immediately and revoke old sessions by rotating the JWT signing key.
- Before production: implement rate limiting, database migrations, durable audit log, proper company verification and authorization tests, secrets management, and secure HTTP transport.
