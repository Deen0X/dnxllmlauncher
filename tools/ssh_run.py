#!/usr/bin/env python3
"""Ejecuta un comando remoto por SSH usando SSH_* de agent-shared.env.

La contraseña nunca va en argv: se lee de SSH_PASS (o SSHPASS) en el entorno.
Uso: python tools/ssh_run.py <comando remoto...>
"""
import os, sys
import paramiko

host = os.environ.get("SSH_HOST", "")
port = int(os.environ.get("SSH_PORT", "22") or 22)
user = os.environ.get("SSH_USER", "")
password = os.environ.get("SSH_PASS") or os.environ.get("SSHPASS") or ""

if not host or not user:
    print("ERROR: faltan SSH_HOST / SSH_USER en agent-shared.env", file=sys.stderr)
    raise SystemExit(2)

cmd = " ".join(sys.argv[1:]) or "echo SSH_OK"
client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
try:
    client.connect(
        host,
        port=port,
        username=user,
        password=password or None,
        timeout=15,
        allow_agent=not password,
        look_for_keys=not password,
    )
    _, out, err = client.exec_command(cmd, timeout=60)
    code = out.channel.recv_exit_status()
    sys.stdout.write(out.read().decode(errors="replace"))
    sys.stderr.write(err.read().decode(errors="replace"))
finally:
    client.close()

raise SystemExit(code)
