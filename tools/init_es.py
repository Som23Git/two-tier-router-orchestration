"""Set the kibana_system password so Kibana can connect. Runs once before Kibana starts."""

from common import env, es, wait_for

client = es()
wait_for("Elasticsearch", lambda: client.info())
client.security.change_password(username="kibana_system", password=env("KIBANA_PASSWORD", required=True))
print("kibana_system password set")
