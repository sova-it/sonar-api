import secrets
import logging

from datetime import datetime, timedelta
from typing import Optional
import os

from bson import ObjectId

from config.database import database

#Configuration 
SESSION_EXPIRATION_MINUTES = int(os.getenv("SESSION_EXPIRATION_MINUTES", "60"))

#Collections
users_collection = database["users"]
sessions_collection = database["sessions"]

class SessionManager: 
    """Async session manager for CosmoDB"""

    @staticmethod
    def generate_token() -> str:
        """Generate cruptographically secure random token"""
        return secrets.token_urlsafe(32)
    
    @staticmethod
    async def create_session(
        user_id: str,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None,
        expiration_minutes: int = SESSION_EXPIRATION_MINUTES
    ) -> tuple[str, datetime]:

        """
        Create a new session in Cosmo DB
        returns a tuple (session_token, expires_at)
        """

        session_token = SessionManager.generate_token()
        now = datetime.utcnow()
        expires_at = now + timedelta(minutes=expiration_minutes)

        #Prepare session doc
        session_doc = {
            "user_id": user_id, #Partition key
            "session_token": session_token,
            "created_at": now.isoformat(),
            "expires_at": expires_at.isoformat(),
            "ttl": int(timedelta(minutes=expiration_minutes).total_seconds()),
            "ip_address": ip_address,
            "user_agent": user_agent,
        }

        #Insert into Cosmos DB 
        await sessions_collection.insert_one(session_doc)
        print(f"Session created for user {user_id}")

        return session_token, expires_at
    
    @staticmethod
    async def validate_session(session_token: str) -> Optional[dict]:
        """Validate sessions token then return user data as dict
        dict: User data if valid, None if not
        """
        #Find session by token (async)
        session = await sessions_collection.find_one({"session_token": session_token})

        if not session:
            return None
        
        #Check if session expired
        expires_at = datetime.fromisoformat(session["expires_at"])
        if datetime.utcnow() > expires_at:
            await SessionManager.delete_session(session_token)
            return None
        
        #Get user data (no password hash)
        user = await users_collection.find_one(
            {"_id": ObjectId(session["user_id"])},
            {"password_hash": 0}
        )
        if user:
            user["_id"] = str(user["_id"])

        if not user:
            logging.warning(f"User not found for session: {session['user_id']}")
            return None
        
        logging.debug(f"Session validated for user {user.get('email', 'unknown')}")
        return user
    
    @staticmethod
    async def delete_session(session_token: str) -> bool:
        """
        Delete a session (log out)

        return true if deleted and false if not
        """

        result = await sessions_collection.delete_one({"session_token": session_token})
        return result.deleted_count > 0
        
    @staticmethod
    async def delete_all_user_sessions(user_id: str) -> int:
        """
        Delete all sessions for a user - or log out of all devices

        Return int: number of session deleted
        """
        result = await sessions_collection.delete_many({"user_id": user_id})
        return result.deleted_count
    
    @staticmethod
    async def extend_session(
        session_token: str,
        additional_minutes: int = SESSION_EXPIRATION_MINUTES
    ) -> bool:
        """
        Extend session expiration time
        return true for extended false for not
        """

        new_expires = datetime.utcnow() + timedelta(minutes=additional_minutes)

        result = await sessions_collection.update_one(
            {"session_token": session_token},
            {
                "$set": {
                    "expires_at": new_expires.isoformat(),
                    "ttl": int(timedelta)(minutes=additional_minutes).total_seconds(),
                    "last_activity": datetime.utcnow().isoformat
                }
            }
        )

        if result.modified_count > 0:
            print(f"Session extended: {session_token[:10]}")
            return True
        else:
            print(f"Session not found for extension: {session_token[:10]}")
            return False

# Create indexes on startup
async def create_session_indexes():
    """Create indexes for better performance - call on startup"""
    try:
        await sessions_collection.create_index("session_token", unique=True)
        await sessions_collection.create_index("user_id")
        await sessions_collection.create_index("expires_at")
        print("Created session indexes")
    except Exception as e:
        print(f"Index creation: {e}")