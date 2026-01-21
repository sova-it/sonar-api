import asyncio
import os
import sys
from datetime import datetime

import pandas as pd
from bson import ObjectId

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if BASE_DIR not in sys.path:
    sys.path.append(BASE_DIR)

from config.database import database

db = database

# Collections
events_col = db["events"]
subevents_col = db["subevents"]
users_col = db["users"]
tasks_col = db["volunteer_tasks"]
assignments_col = db["volunteer_task_assignment"]


def generate_member_id(index):
    return f"3{3000 + index}"


async def process_excel(file_path: str):
    df = pd.read_excel(file_path, header=9)
    df = df.fillna(method="ffill")

    for i, row in df.iterrows():
        try:
            campaign_full = row.get("Volunteer Campaign Name  ↑", "").strip()
            job_title = row.get("Volunteer Job: Volunteer Job Name  ↑", "").strip()
            shift_id = str(row.get("Volunteer Shift  ↑", "")).strip()
            shift_time_raw = row.get("Shift Start Date & Time")
            shift_time = (
                pd.to_datetime(shift_time_raw) if pd.notna(shift_time_raw) else None
            )

            first_name = row.get("First Name", "").strip()
            last_name = row.get("Last Name", "").strip()
            email = row.get("Email", "").strip().lower()
            phone = str(row.get("Mobile", "")).strip()
            notes = row.get("Volunteer Notes", "").strip()
            organization = row.get("Volunteer Organization", "").strip()
            mailing_city = row.get("Mailing City", "").strip()

            if (
                not first_name
                or "subtotal" in first_name.lower()
                or "dummy" in first_name.lower()
            ):
                continue

            # Skip confidential or invalid rows
            if (
                "do not distribute" in campaign_full.lower()
                or "confidential" in campaign_full.lower()
            ):
                print(f"⚠️  Skipping row {i}: confidential row → {campaign_full}")
                continue

            if " - " not in campaign_full:
                print(f"⚠️  Skipping row {i}: bad campaign format → {campaign_full}")
                continue

            event_title, subevent_title = map(str.strip, campaign_full.split(" - ", 1))

            # Insert or fetch event
            event_doc = await events_col.find_one({"title": event_title})
            if not event_doc:
                event_result = await events_col.insert_one(
                    {
                        "title": event_title,
                        "description": f"Imported from Excel on {datetime.utcnow()}",
                        "subevents": [],
                        "created_at": datetime.utcnow(),
                    }
                )
                event_id = event_result.inserted_id
            else:
                event_id = event_doc["_id"]

            # Insert or fetch subevent
            subevent_doc = await subevents_col.find_one(
                {"title": subevent_title, "event_id": str(event_id)}
            )
            if not subevent_doc:
                subevent_result = await subevents_col.insert_one(
                    {
                        "title": subevent_title,
                        "event_id": str(event_id),
                        "start_time": shift_time,
                        "end_time": shift_time,
                        "shift_ids": [],
                        "volunteer_task_ids": [],
                        "volunteer_ids": [],
                        "created_at": datetime.utcnow(),
                    }
                )
                subevent_id = subevent_result.inserted_id

                # update event to include this subevent
                await events_col.update_one(
                    {"_id": event_id}, {"$addToSet": {"subevents": str(subevent_id)}}
                )
            else:
                subevent_id = subevent_doc["_id"]

            # Skip garbage shift_id (like subtotal)
            if (
                not shift_id
                or "subtotal" in shift_id.lower()
                or not shift_id.lower().startswith("shift-")
            ):
                print(f"⚠️  Skipping invalid shift ID at row {i} → {shift_id}")
                continue

            # Add valid shift ID to subevent
            await subevents_col.update_one(
                {"_id": subevent_id}, {"$addToSet": {"shift_ids": shift_id}}
            )

            # Handle user
            existing_user = await users_col.find_one({"email": email})
            if existing_user:
                user_id = existing_user["_id"]

                # Add new subevent and event if not already present
                await users_col.update_one(
                    {"_id": user_id},
                    {
                        "$addToSet": {
                            "subevents": str(subevent_id),
                            "events": event_title,
                            "volunteer_task_ids": str(task_id),
                        },
                        "$set": {
                            "phone": phone,
                            "volunteer_notes": notes or None,
                            "volunteer_organization": organization or None,
                            "mailing_city": mailing_city or None,
                        },
                    },
                )
            else:
                user_doc = {
                    "role": "volunteer",
                    "first_name": first_name,
                    "last_name": last_name,
                    "email": email,
                    "phone": phone,
                    "password_hash": last_name + "123",  # You can hash if needed
                    "pronouns": "they/them",
                    "auth_type": "local",
                    "created_at": datetime.utcnow(),
                    "events": [event_title],
                    "subevents": [str(subevent_id)],
                    "mailing_city": mailing_city or None,
                    "volunteer_notes": notes or None,
                    "volunteer_organization": organization or None,
                    "member_id": generate_member_id(i),
                }
                result = await users_col.insert_one(user_doc)
                user_id = result.inserted_id

            # Handle task
            task = await tasks_col.find_one({"title": job_title})
            if not task:
                task_doc = {
                    "title": job_title,
                    "description": "Imported from Excel",
                    "assigned_to": [str(user_id)],
                    "created_at": datetime.utcnow(),
                }
                task_result = await tasks_col.insert_one(task_doc)
                task_id = task_result.inserted_id
            else:
                task_id = task["_id"]
                await tasks_col.update_one(
                    {"_id": task_id}, {"$addToSet": {"assigned_to": str(user_id)}}
                )

            # Update subevent with volunteer and task
            await subevents_col.update_one(
                {"_id": subevent_id},
                {
                    "$addToSet": {
                        "volunteer_ids": str(user_id),
                        "volunteer_task_ids": str(task_id),
                    }
                },
            )

            # Insert volunteer_task_assignment if not exists
            existing_assignment = await assignments_col.find_one(
                {
                    "volunteer_id": str(user_id),
                    "task_id": str(task_id),
                    "Volunteer_Shift": shift_id,
                }
            )

            if not existing_assignment:
                await assignments_col.insert_one(
                    {
                        "volunteer_id": str(user_id),
                        "task_id": str(task_id),
                        "Volunteer_Shift": shift_id,
                        "Shift_Start_Date_Time": shift_time,
                        "assigned_by": "import-script",
                        "assigned_at": datetime.utcnow(),
                        "is_confirmed": False,
                    }
                )

            print(
                f"✅ Inserted: {first_name} {last_name} → {event_title} / {subevent_title} / {job_title}"
            )

        except Exception as e:
            print(f"❌ Error on row {i}: {e}")

    print("🎉 Volunteer import complete!")


if __name__ == "__main__":
    asyncio.run(process_excel("All SG25 Vols-2025-07-08-10-16-45.xlsx"))


# cd .\Backend\App
# .\venv\Scripts\activate
# cd scripts/
# python upload_volunteers.py
