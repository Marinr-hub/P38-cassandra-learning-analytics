from cassandra.cluster import Cluster
from cassandra.io.asyncioreactor import AsyncioConnection

cluster = Cluster(
    ['127.0.0.1'],
    port=9042,
    connection_class=AsyncioConnection,
    connect_timeout=60,
    control_connection_timeout=60,
    protocol_version=4,
)
session = cluster.connect()
row = session.execute("SELECT release_version FROM system.local").one()
print("Connexion OK! Cassandra version:", row[0])
cluster.shutdown()