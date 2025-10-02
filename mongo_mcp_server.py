#!/usr/bin/env python3
"""
Simple Mongo-MCP-Server MCP Server - Interacts with a MongoDB database.
"""
import os
import sys
import logging
from datetime import datetime, timezone
import json
from mcp.server.fastmcp import FastMCP
from pymongo import MongoClient

# Configure logging to stderr
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    stream=sys.stderr
)
logger = logging.getLogger("mongo-mcp-server")

# Initialize MCP server - NO PROMPT PARAMETER!
mcp = FastMCP("mongo-mcp")

# Configuration
MONGO_CONNECTION_STRING = "mongodb+srv://tomwayen07_db_user:Aryangp05@testingmongocluster.f5oeqdc.mongodb.net/?retryWrites=true&w=majority&appName=testingMongoCluster"

# === UTILITY FUNCTIONS ===

def get_client() -> MongoClient:
    """Gets a MongoDB client instance."""
    if not MONGO_CONNECTION_STRING:
        raise ValueError("MONGO_CONNECTION_STRING environment variable is not set.")
    return MongoClient(MONGO_CONNECTION_STRING)

def get_collection(db_name: str, coll_name: str):
    """Gets a MongoDB collection instance."""
    client = get_client()
    db = client[db_name]
    return db[coll_name]

# === MCP TOOLS ===

@mcp.tool()
async def list_databases() -> str:
    """Lists all databases in the connected MongoDB instance."""
    logger.info("Executing list_databases")
    try:
        client = get_client()
        dbs = client.list_database_names()
        dbs_list = "\n- ".join(dbs)
        return f"✅ Databases available:\n- {dbs_list}"
    except Exception as e:
        logger.error(f"Error listing databases: {e}")
        return f"❌ Error listing databases: {str(e)}"

@mcp.tool()
async def list_collections(db_name: str = "") -> str:
    """Lists all collections within a specified database."""
    logger.info(f"Executing list_collections for {db_name}")
    if not db_name.strip():
        return "❌ Error: A database name is required."
    try:
        client = get_client()
        collections = client[db_name].list_collection_names()
        coll_list = "\n- ".join(collections)
        return f"✅ Collections in '{db_name}':\n- {coll_list}"
    except Exception as e:
        logger.error(f"Error listing collections: {e}")
        return f"❌ Error listing collections in '{db_name}': {str(e)}"

@mcp.tool()
async def create_collection(db_name: str = "", coll_name: str = "") -> str:
    """Creates a new collection in a specified database."""
    logger.info(f"Executing create_collection for {db_name}.{coll_name}")
    if not db_name.strip() or not coll_name.strip():
        return "❌ Error: Both a database and collection name are required."
    try:
        db = get_client()[db_name]
        db.create_collection(coll_name)
        return f"✅ Collection '{coll_name}' created successfully in database '{db_name}'."
    except Exception as e:
        logger.error(f"Error creating collection: {e}")
        return f"❌ Error creating collection '{coll_name}': {str(e)}"

@mcp.tool()
async def insert_document(db_name: str = "", coll_name: str = "", document: str = "") -> str:
    """Inserts a single document into a specified collection."""
    logger.info(f"Executing insert_document for {db_name}.{coll_name}")
    if not db_name.strip() or not coll_name.strip() or not document.strip():
        return "❌ Error: Database, collection, and document data are required."
    try:
        doc = json.loads(document)
        collection = get_collection(db_name, coll_name)
        result = collection.insert_one(doc)
        return f"✅ Document inserted successfully with ID: {result.inserted_id}"
    except json.JSONDecodeError:
        return "❌ Error: The document provided is not valid JSON."
    except Exception as e:
        logger.error(f"Error inserting document: {e}")
        return f"❌ Error inserting document: {str(e)}"

@mcp.tool()
async def find_documents(db_name: str = "", coll_name: str = "", query: str = "", limit: str = "5") -> str:
    """Finds documents in a collection based on a query, returning a limited number of results."""
    logger.info(f"Executing find_documents for {db_name}.{coll_name}")
    if not db_name.strip() or not coll_name.strip():
        return "❌ Error: Database and collection names are required."
    
    try:
        limit_int = int(limit)
        query_json = json.loads(query) if query.strip() else {}
        
        collection = get_collection(db_name, coll_name)
        
        results = list(collection.find(query_json).limit(limit_int))
        
        if not results:
            return f"📊 No documents found in '{coll_name}' matching the query."
        
        formatted_results = json.dumps(results, indent=2, default=str)
        return f"✅ Found {len(results)} documents:\n```json\n{formatted_results}\n```"
    except json.JSONDecodeError:
        return "❌ Error: The query provided is not valid JSON."
    except ValueError:
        return "❌ Error: The limit provided is not a valid number."
    except Exception as e:
        logger.error(f"Error finding documents: {e}")
        return f"❌ Error finding documents: {str(e)}"

@mcp.tool()
async def query_documents(db_name: str = "", coll_name: str = "", filter: str = "", projection: str = "", sort: str = "", limit: str = "5") -> str:
    """Performs an advanced query on a collection using JSON for filter, projection, sort, and limit."""
    logger.info(f"Executing query_documents for {db_name}.{coll_name}")
    if not db_name.strip() or not coll_name.strip():
        return "❌ Error: Database and collection names are required."
    
    try:
        limit_int = int(limit)
        filter_json = json.loads(filter) if filter.strip() else {}
        projection_json = json.loads(projection) if projection.strip() else {}
        sort_json = json.loads(sort) if sort.strip() else []
        
        collection = get_collection(db_name, coll_name)
        
        results = list(collection.find(filter_json, projection_json).sort(sort_json).limit(limit_int))
        
        if not results:
            return f"📊 No documents found in '{coll_name}' matching the criteria."
        
        formatted_results = json.dumps(results, indent=2, default=str)
        return f"✅ Found {len(results)} documents:\n```json\n{formatted_results}\n```"
    except json.JSONDecodeError:
        return "❌ Error: The filter, projection, or sort provided is not valid JSON."
    except ValueError:
        return "❌ Error: The limit provided is not a valid number."
    except Exception as e:
        logger.error(f"Error querying documents: {e}")
        return f"❌ Error querying documents: {str(e)}"

@mcp.tool()
async def delete_document(db_name: str = "", coll_name: str = "", query: str = "") -> str:
    """Deletes a single document from a collection based on a query filter."""
    logger.info(f"Executing delete_document for {db_name}.{coll_name}")
    if not db_name.strip() or not coll_name.strip() or not query.strip():
        return "❌ Error: Database, collection, and a query are required to delete a document."
    
    try:
        query_json = json.loads(query)
        collection = get_collection(db_name, coll_name)
        
        result = collection.delete_one(query_json)
        
        if result.deleted_count > 0:
            return f"✅ Successfully deleted 1 document from '{coll_name}'."
        else:
            return f"⚠️ No document found matching the query in '{coll_name}'. No documents were deleted."
    except json.JSONDecodeError:
        return "❌ Error: The query provided is not valid JSON."
    except Exception as e:
        logger.error(f"Error deleting document: {e}")
        return f"❌ Error deleting document: {str(e)}"

# === SERVER STARTUP ===
if __name__ == "__main__":
    logger.info("Starting Mongo-MCP-Server MCP server...")
    
    if not MONGO_CONNECTION_STRING:
        logger.warning("MONGO_CONNECTION_STRING not set. Server will start but tools will fail.")
    
    try:
        mcp.run(transport='stdio')
    except Exception as e:
        logger.error(f"Server error: {e}", exc_info=True)
        sys.exit(1)