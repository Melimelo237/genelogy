import os
import yaml
import psycopg2
from neo4j import GraphDatabase
from dotenv import load_dotenv

# Charger les variables d’environnement
load_dotenv()

def get_pg_connection():
    conn = psycopg2.connect(
        host=os.getenv("PG_HOST"),
        port=os.getenv("PG_PORT"),
        dbname=os.getenv("PG_DB"),
        user=os.getenv("PG_USER"),
        password=os.getenv("PG_PASSWORD")
    )
    return conn

def get_neo4j_driver():
    uri = os.getenv("NEO4J_URI")
    user = os.getenv("NEO4J_USER")
    password = os.getenv("NEO4J_PASSWORD")
    driver = GraphDatabase.driver(uri, auth=(user, password))
    return driver

def load_config():
    with open("config/config.yaml", "r") as f:
        return yaml.safe_load(f)