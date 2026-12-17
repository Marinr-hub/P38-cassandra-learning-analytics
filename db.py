from cassandra.cluster import Cluster
from cassandra.io.asyncioreactor import AsyncioConnection

# Modules enseignés : liste unique utilisée par le générateur et l'API.
MODULES = ["NOSQL", "LATEX", "PYTHON", "RESEAUX", "MACHINE LEARNING", "DEVOPS ET UML"]


def get_session(keyspace="learning"):
    cluster = Cluster(
        ['127.0.0.1'], port=9042,
        connection_class=AsyncioConnection,
        connect_timeout=60, control_connection_timeout=60,
        protocol_version=4,
    )
    return cluster, cluster.connect(keyspace)