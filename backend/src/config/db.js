// Configuration PostgreSQL/Neo4j
import neo4j from 'neo4j-driver';
import { Pool } from 'pg';
import dotenv from 'dotenv';

dotenv.config();

const neo4jDriver = neo4j.driver(
    process.env.NEO4J_URI,
    neo4j.auth.basic(process.env.NEO4J_USER, process.env.NEO4J_PASSWORD)
);

const pgPool = new Pool({
    user: process.env.PG_USER,
    host: process.env.PG_HOST,
    database: process.env.PG_DATABASE,
    password: process.env.PG_PASSWORD,
    port: process.env.PG_PORT,
});

export { neo4jDriver, pgPool };