# Installation
If you haven't already, install the latest dependencies from requirements.txt:

```
pip install -r requirements.txt
```

# Running Tests
In order to run unit tests, run pytest from backend root:

```
cd Backend
pytest tests
output:
tests\unit\package\test_file.py .....     [97%]   #Each dot represents a passed test
tests\unit\package\test_other_file.py F.  [100%]  #F indicates a failed test
================== 1 failed, X passed in X.XXs ==================
```

Add -q for concise output:

```
pytest -q tests #Or pytest tests -q
output:
.....F.
================== 1 failed, X passed in X.XXs ==================
```
For more detailed output, use -v. This will show you the names of the tests being run and if they passed or failed:

```
pytest -v tests
output:
tests\unit\package\test_file.py::test_function_one PASSED [ 98%]
tests\unit\package\test_file.py::test_function_two PASSED [ 99%]
tests\unit\package\test_other_file.py::test_function_three FAILED [ 100%]
================== 1 failed, X passed in X.XXs ==================
```
You can also run a specific test package by providing the path to that package:

```
pytest tests/unit/package/
output:
tests\unit\package\test_file.py .....     [97%]
tests\unit\package\test_other_file.py F.  [100%]
================== 1 failed, X passed in X.XXs ==================
```

Finally, you can even run a specific file or even a specific test function within a file by providing the path to that file or function:
```
pytest tests/unit/package/test_file.py::test_function_one
output:
tests\unit\package\test_file.py::test_function_one PASSED [100%]
================== 1 passed in X.XXs ==================
```

# Database Configuration

## Connecting to MongoDB Atlas (Original Setup)

The app was originally configured to use MongoDB Atlas. The connection string is stored in `Backend/app/.env`:

```
MONGO_URI="mongodb+srv://username:password@cluster.mongodb.net/..."
DB_NAME=sova_app_db
```

## Connecting to Azure Cosmos DB for MongoDB

The app now supports Azure Cosmos DB as an alternative to MongoDB Atlas.

### Prerequisites

1. **Azure Cosmos DB Account** - Create a Cosmos DB account with MongoDB API enabled
2. **Firewall Configuration** - Add your IP address to the allowed list:
   - Go to Azure Portal → Your Cosmos DB Account
   - Navigate to **Settings** → **Networking**
   - Add your current IP address (find it with: `curl https://api.ipify.org`)
   - Click **Save** and wait 1-2 minutes for changes to propagate

### Updating the .env File

1. **Get your Azure Cosmos DB connection string:**
   - Go to Azure Portal → Your Cosmos DB Account
   - Navigate to **Settings** → **Connection String**
   - Copy the **Primary Connection String** for MongoDB

2. **Update `Backend/app/.env`:**

The connection string format for Azure Cosmos DB is:
```
mongodb+srv://username:password@account-name.global.mongocluster.cosmos.azure.com/?tls=true&authMechanism=SCRAM-SHA-256&retrywrites=false&maxIdleTimeMS=120000
```

**Key differences from MongoDB Atlas:**
- Uses `.global.mongocluster.cosmos.azure.com` domain
- Requires `retrywrites=false` (Azure Cosmos DB doesn't support retryable writes)
- Uses `authMechanism=SCRAM-SHA-256`
- Includes `maxIdleTimeMS=120000` for connection stability

3. **Example .env configuration:**

```bash
# MongoDB connection string with username, password, and cluster info
# MongoDB Atlas (original)
# MONGO_URI="mongodb+srv://thumara:password@bofa-vcu-sova-app-db.dl1pr6a.mongodb.net/?retryWrites=true&w=majority&appName=BofA-VCU-SOVA-App-DB&tls=true"

# Azure Cosmos DB for MongoDB (current)
MONGO_URI="mongodb+srv://test:admin111!@migration-testing.global.mongocluster.cosmos.azure.com/?tls=true&authMechanism=SCRAM-SHA-256&retrywrites=false&maxIdleTimeMS=120000"

# Name of the database you want to use (you can change this anytime)
DB_NAME=sova_app_db
```

### Testing the Connection

Run the connection test script to verify Azure Cosmos DB is accessible:

```bash
cd Backend/tests/integration/connection
python test_azure_connection.py
```

**Expected output:**
```
Testing Azure Cosmos DB connection...
Database: sova_app_db
URI: mongodb+srv://test:admin111!@migration-testing.glo...

✓ Successfully connected to Azure Cosmos DB!
✓ Found 9 collections:
  - users: 986 documents
  - volunteer_task_assignment: 1102 documents
  ...
```

### Running the Application

Start the FastAPI server (it will automatically use the connection string from `.env`):

```bash
cd Backend/app/
uvicorn main:app --reload
```

The API will be available at:
- `http://localhost:8000` - Welcome message
- `http://localhost:8000/docs` - Interactive API documentation

### Switching Between MongoDB Atlas and Azure Cosmos DB

To switch databases, simply update the `MONGO_URI` in `Backend/app/.env`:

**For Azure Cosmos DB:**
- Uncomment the Azure connection string
- Comment out the MongoDB Atlas connection string

**For MongoDB Atlas:**
- Uncomment the MongoDB Atlas connection string
- Comment out the Azure connection string

### Troubleshooting

**Connection Timeout Error:**
```
NetworkTimeout: timed out
```
**Solution:** Check that your IP address is added to Azure Cosmos DB firewall settings.

**Authentication Failed:**
```
Authentication failed
```
**Solution:** Verify username and password in the connection string.

**CosmosDB Warnings:**
```
UserWarning: You appear to be connected to a CosmosDB cluster
```
**Note:** These warnings are informational and can be ignored. They indicate the driver detected Cosmos DB successfully.
